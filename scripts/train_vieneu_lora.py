# -*- coding: utf-8 -*-
"""Pipeline chuẩn bị dữ liệu & huấn luyện LoRA/SFT cho VieNeu-TTS v3-Turbo trên GPU (Colab / RunPod / Local CUDA).

Hai lệnh con:
1) prepare-dataset: tách âm thanh từ thư mục video/audio (MP4/WAV/M4A/MP3), cắt câu theo VAD 3-12s,
   phiên âm tiếng Việt (faster-whisper hoặc file .txt đi kèm), tự gắn nhãn cảm xúc
   ([vui], [buồn], [giận], [ngạc nhiên], [dịu dàng], [cười], [thở dài]) -> metadata.jsonl.
2) train-lora: nạp VieNeu-TTS backbone, gắn LoRA (peft.LoraConfig), fine-tune SFT trên GPU,
   gộp trọng số & xuất checkpoint (hoặc đẩy lên HuggingFace Hub) để dùng qua biến VIENEU_BACKBONE_REPO.

Ví dụ:
  python scripts/train_vieneu_lora.py prepare-dataset --input-dir ./my_voices --out-dir ./dataset_vn
  python scripts/train_vieneu_lora.py train-lora --dataset-dir ./dataset_vn --base-model pnnbao-ump/VieNeu-TTS-0.3B --output-dir ./vieneu-story-lora --epochs 5 --lora-r 16
"""
from __future__ import annotations

import argparse
import inspect
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'engine'))

AUDIO_EXTS = {'.mp4', '.mov', '.mkv', '.wav', '.mp3', '.m4a', '.flac', '.ogg'}

_MOOD_TAG_MAP = {
    'funny': '[vui]',
    'excited': '[vui]',
    'sad': '[buồn]',
    'khoc': '[buồn]',
    'dramatic': '[giận]',
    'gian': '[giận]',
    'surprised': '[ngạc nhiên]',
    'soc': '[ngạc nhiên]',
    'warm': '[dịu dàng]',
}


def find_ffmpeg() -> str:
    env_ff = os.environ.get('FFMPEG')
    if env_ff:
        return env_ff
    w = shutil.which('ffmpeg')
    if w:
        return w
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'


def _write_wav(path: Path, samples: np.ndarray, sr: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(samples, -1.0, 1.0)
    pcm16 = (pcm * 32767.0).astype(np.int16)
    with wave.open(str(path), 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())


def _split_by_vad(samples: np.ndarray, sr: int = 24000, min_s: float = 3.0, max_s: float = 12.0) -> List[Tuple[int, int]]:
    win = int(0.03 * sr)
    n_f = samples.size // win
    if n_f < 10:
        return []
    frames = samples[: n_f * win].reshape(n_f, win)
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    rms_db = 20.0 * np.log10(np.maximum(rms, 1e-6))
    thr = float(np.percentile(rms_db, 95)) - 30.0
    speech = rms_db > thr

    # Tìm khoảng nghỉ >= 240ms để cắt câu sạch
    segments: List[Tuple[int, int]] = []
    start = None
    sil_run = 0
    for i, sp in enumerate(speech):
        if sp:
            if start is None:
                start = i
            sil_run = 0
        else:
            if start is not None:
                sil_run += 1
                dur_s = (i - start) * 0.03
                if (sil_run >= 8 and dur_s >= min_s) or dur_s >= max_s:
                    s0 = max(0, (start - 2) * win)
                    s1 = min(samples.size, (i - sil_run + 4) * win)
                    if (s1 - s0) / sr >= min_s:
                        segments.append((s0, s1))
                    start = None
                    sil_run = 0
    if start is not None:
        s0 = max(0, (start - 2) * win)
        s1 = samples.size
        if min_s <= (s1 - s0) / sr <= max_s + 2.0:
            segments.append((s0, s1))
    return segments


def _auto_emotion_tag(text: str) -> Tuple[str, str]:
    try:
        import giong_tu_nhien as GTN
        emo = GTN.infer_vietnamese_emotion(text)
    except Exception:
        emo = 'neutral'
    return emo, _MOOD_TAG_MAP.get(emo, '')


def build_sft_labels(input_ids: List[int], prompt_len: int, pad_token_id: int) -> List[int]:
    """Đặt -100 cho toàn bộ token prompt và padding để LoRA chỉ học loss trên token giọng nói."""
    plen = max(0, int(prompt_len))
    return [
        -100 if (i < plen or int(tok) == int(pad_token_id)) else int(tok)
        for i, tok in enumerate(input_ids)
    ]


def evaluate_training_clip(
    samples: np.ndarray,
    sr: int = 24000,
    min_snr_db: float = 20.0,
    max_peak: float = 0.99,
    min_active_ratio: float = 0.40,
) -> Tuple[bool, Dict[str, Any], str]:
    """Cổng lọc chất lượng âm học cho dataset LoRA: loại clip ồn, dính nhạc nền, câm hoặc vỡ đỉnh."""
    import giong_tu_nhien as GTN
    x = np.asarray(samples, dtype=np.float32).flatten()
    if x.size < max(1, int(sr * 0.5)):
        return False, {}, 'qua_ngan'
    peak = float(np.max(np.abs(x)))
    if peak < 0.015:
        return False, {'peak': round(peak, 4)}, 'im_lang'
    if peak >= float(max_peak):
        return False, {'peak': round(peak, 4)}, 'vo_dinh'
    _, act = GTN._speech_activity_mask_float(x, sr)
    active_ratio = float(np.mean(act)) if act.size else 0.0
    if active_ratio < float(min_active_ratio):
        return False, {'active_ratio': round(active_ratio, 3), 'peak': round(peak, 4)}, 'qua_nhieu_lang'
    sig = GTN.measure_voice_acoustic_signature(x, sr=sr)
    snr_db = float(sig.get('snr_db') or 0.0)
    f0_hz = float(sig.get('f0_hz') or 0.0)
    metrics = {
        'snr_db': round(snr_db, 1) if math.isfinite(snr_db) else 0.0,
        'f0_hz': round(f0_hz, 1) if math.isfinite(f0_hz) else 0.0,
        'active_ratio': round(active_ratio, 3),
        'peak': round(peak, 4),
    }
    if not math.isfinite(snr_db) or snr_db < float(min_snr_db):
        return False, metrics, 'snr_thap'
    return True, metrics, 'ok'


def cmd_prepare_dataset(args: argparse.Namespace) -> int:
    in_dir = Path(args.input_dir)
    out_dir = Path(args.out_dir)
    clips_dir = out_dir / 'clips'
    if not in_dir.is_dir():
        print(f'[LỖI] Không tìm thấy thư mục input: {in_dir}', file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    clips_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS)
    if not files:
        print(f'[LỖI] Không có file audio/video hợp lệ trong {in_dir}', file=sys.stderr)
        return 1

    whisper_model = None
    if not args.no_whisper:
        try:
            from faster_whisper import WhisperModel
            print(f'Đang nạp faster-whisper ({args.whisper_model})...', flush=True)
            whisper_model = WhisperModel(args.whisper_model, device='auto', compute_type='int8')
        except Exception as e:
            print(f'[LƯU Ý] Chưa cài faster-whisper ({e}). Sẽ chỉ đọc file .txt đi kèm nếu có.', flush=True)

    ff = find_ffmpeg()
    rows: List[Dict[str, object]] = []
    rejected_count = 0
    clip_idx = 0
    min_snr = float(getattr(args, 'min_snr', 20.0))
    max_f0_dev_st = float(getattr(args, 'max_f0_dev_st', 4.5))
    with tempfile.TemporaryDirectory() as td:
        for src in files:
            tmp_wav = Path(td) / (src.stem + '.wav')
            subprocess.run([
                ff, '-v', 'error', '-y', '-i', str(src),
                '-vn', '-ac', '1', '-ar', '24000',
                '-af', 'highpass=f=70,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11',
                str(tmp_wav),
            ], check=True)
            with wave.open(str(tmp_wav), 'rb') as wf:
                samples = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

            sidecar = src.with_suffix('.txt')
            sidecar_text = sidecar.read_text(encoding='utf-8').strip() if sidecar.is_file() else ''
            segs = _split_by_vad(samples, sr=24000, min_s=args.min_sec, max_s=args.max_sec)
            if not segs and samples.size >= 24000 * 2:
                segs = [(0, min(samples.size, int(args.max_sec * 24000)))]

            for s0, s1 in segs:
                clip = samples[s0:s1]
                ok_q, q_metrics, _ = evaluate_training_clip(clip, sr=24000, min_snr_db=min_snr)
                if not ok_q:
                    rejected_count += 1
                    continue
                clip_name = f'clip_{clip_idx:05d}.wav'
                clip_path = clips_dir / clip_name
                _write_wav(clip_path, clip, sr=24000)

                text = ''
                if whisper_model is not None:
                    tr_segs, _ = whisper_model.transcribe(str(clip_path), language='vi', beam_size=3, vad_filter=False)
                    text = ' '.join(seg.text.strip() for seg in tr_segs).strip()
                elif sidecar_text:
                    text = sidecar_text

                if not text:
                    clip_path.unlink(missing_ok=True)
                    rejected_count += 1
                    continue

                emo, tag = _auto_emotion_tag(text)
                tagged_text = f'{tag} {text}'.strip() if tag else text
                rows.append({
                    'audio': f'clips/{clip_name}',
                    'text': tagged_text,
                    'raw_text': text,
                    'emotion': emo,
                    'duration_s': round(clip.size / 24000.0, 3),
                    'snr_db': q_metrics.get('snr_db', 0.0),
                    'f0_hz': q_metrics.get('f0_hz', 0.0),
                    'active_ratio': q_metrics.get('active_ratio', 0.0),
                    'source': src.name,
                })
                clip_idx += 1

    valid_f0s = [float(r['f0_hz']) for r in rows if 75.0 <= float(r.get('f0_hz') or 0.0) <= 310.0]
    median_f0 = float(np.median(valid_f0s)) if valid_f0s else 0.0
    if len(valid_f0s) >= 5 and median_f0 > 0:
        kept_rows: List[Dict[str, object]] = []
        for r in rows:
            fv = float(r.get('f0_hz') or 0.0)
            if 75.0 <= fv <= 310.0 and abs(12.0 * math.log2(fv / median_f0)) > max_f0_dev_st:
                (out_dir / str(r['audio'])).unlink(missing_ok=True)
                rejected_count += 1
            else:
                kept_rows.append(r)
        rows = kept_rows

    meta_path = out_dir / 'metadata.jsonl'
    with meta_path.open('w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    valid_snrs = [float(r['snr_db']) for r in rows if float(r.get('snr_db') or 0.0) > 0]
    manifest = {
        'dataset_format': 'vieneu_tts_sft_v1',
        'sample_rate': 24000,
        'clip_count': len(rows),
        'rejected_count': rejected_count,
        'median_f0_hz': round(median_f0, 1),
        'median_snr_db': round(float(np.median(valid_snrs)), 1) if valid_snrs else 0.0,
        'total_duration_s': round(sum(float(r['duration_s']) for r in rows), 2),
        'metadata': 'metadata.jsonl',
    }
    (out_dir / 'dataset_manifest.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(f'[OK] Đã tạo {len(rows)} clip (loại {rejected_count} clip kém chuẩn, {manifest["total_duration_s"]}s) -> {meta_path}')
    return 0


def cmd_train_lora(args: argparse.Namespace) -> int:
    ds_dir = Path(args.dataset_dir)
    meta_path = ds_dir / 'metadata.jsonl'
    if not meta_path.is_file():
        print(f'[LỖI] Không tìm thấy metadata.jsonl tại: {meta_path}', file=sys.stderr)
        return 1

    try:
        import torch
    except Exception:
        print('[HƯỚNG DẪN] Chưa cài PyTorch CUDA. Chạy script này trên Google Colab (T4/A100) hoặc RunPod GPU:', flush=True)
        print('  pip install torch transformers datasets peft accelerate vieneu soundfile huggingface_hub', flush=True)
        print(f'  python scripts/train_vieneu_lora.py train-lora --dataset-dir {ds_dir} --base-model {args.base_model} --output-dir {args.output_dir} --epochs {args.epochs} --lora-r {args.lora_r}', flush=True)
        return 2

    if not torch.cuda.is_available():
        print('[LƯU Ý] Máy hiện tại không có GPU CUDA (CPU-only). Full LoRA/SFT cần GPU để huấn luyện.', flush=True)
        print('Trên Google Colab / RunPod có GPU, hãy chạy lệnh sau:', flush=True)
        print(f'  !python scripts/train_vieneu_lora.py train-lora --dataset-dir "{ds_dir}" --base-model "{args.base_model}" --output-dir "{args.output_dir}" --epochs {args.epochs} --lora-r {args.lora_r}', flush=True)
        print('Sau khi train xong và push lên HuggingFace Hub, đặt GitHub Secret:', flush=True)
        print('  VIENEU_BACKBONE_REPO = <ten_tai_khoan>/<ten_model_cua_ban>', flush=True)
        return 2

    from datasets import Dataset
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer

    rows = [json.loads(line) for line in meta_path.read_text(encoding='utf-8').splitlines() if line.strip()]
    if not rows:
        print('[LỖI] metadata.jsonl rỗng.', file=sys.stderr)
        return 1

    print(f'Nạp tokenizer & backbone: {args.base_model} ({len(rows)} mẫu)...', flush=True)
    tokenizer = AutoTokenizer.from_pretrained(args.base_model, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        torch_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        device_map='auto',
        trust_remote_code=True,
    )

    lora_cfg = LoraConfig(
        r=int(args.lora_r),
        lora_alpha=int(args.lora_r) * 2,
        lora_dropout=0.05,
        bias='none',
        target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'],
        task_type='CAUSAL_LM',
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    # Chuẩn bị codec tokens (bắt buộc trừ khi truyền --allow-text-only)
    codec = None
    try:
        from vieneu import VieNeuTTS
        vt = VieNeuTTS()
        codec = getattr(vt, 'codec', None)
    except Exception:
        codec = None

    if codec is None and not bool(getattr(args, 'allow_text_only', False)):
        print('[LỖI] Chưa cài codec VieNeu-TTS (vieneu) nên không thể mã hóa audio sang speech tokens.', file=sys.stderr)
        print('  Hãy cài: pip install vieneu   (hoặc thêm --allow-text-only nếu chỉ muốn dry-run text).', file=sys.stderr)
        return 2

    def _encode_example(row: Dict[str, object]) -> Dict[str, object]:
        txt = str(row['text'])
        prefix = f'<|TEXT_PROMPT_START|>{txt}<|TEXT_PROMPT_END|><|SPEECH_GENERATION_START|>'
        if codec is not None and hasattr(codec, 'encode_code'):
            toks = codec.encode_code(str(ds_dir / str(row['audio'])))
            speech_str = ''.join(f'<|speech_{int(t)}|>' for t in toks)
            prompt = f'{prefix}{speech_str}<|SPEECH_GENERATION_END|>'
            prompt_len = len(tokenizer(prefix, add_special_tokens=False)['input_ids'])
        else:
            prompt = prefix
            prompt_len = 0
        enc = tokenizer(prompt, truncation=True, max_length=1024, padding='max_length')
        enc['labels'] = build_sft_labels(enc['input_ids'], prompt_len, int(tokenizer.pad_token_id))
        return enc

    all_encoded = [_encode_example(r) for r in rows]
    eval_ds = None
    if len(all_encoded) >= 20:
        n_eval = max(2, int(round(len(all_encoded) * 0.1)))
        train_ds = Dataset.from_list(all_encoded[:-n_eval])
        eval_ds = Dataset.from_list(all_encoded[-n_eval:])
    else:
        train_ds = Dataset.from_list(all_encoded)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    ta_kwargs: Dict[str, Any] = {
        'output_dir': str(out_dir / 'checkpoints'),
        'num_train_epochs': float(args.epochs),
        'per_device_train_batch_size': int(args.batch_size),
        'gradient_accumulation_steps': 4,
        'learning_rate': float(args.lr),
        'lr_scheduler_type': 'cosine',
        'max_grad_norm': 1.0,
        'warmup_ratio': 0.05,
        'logging_steps': 10,
        'save_strategy': 'epoch',
        'bf16': torch.cuda.is_bf16_supported(),
        'fp16': not torch.cuda.is_bf16_supported(),
        'report_to': [],
    }
    if eval_ds is not None:
        sig_params = inspect.signature(TrainingArguments.__init__).parameters
        if 'eval_strategy' in sig_params:
            ta_kwargs['eval_strategy'] = 'epoch'
        elif 'evaluation_strategy' in sig_params:
            ta_kwargs['evaluation_strategy'] = 'epoch'

    train_args = TrainingArguments(**ta_kwargs)
    trainer = Trainer(model=model, args=train_args, train_dataset=train_ds, eval_dataset=eval_ds)
    trainer.train()

    merged_dir = out_dir / 'merged'
    merged_dir.mkdir(parents=True, exist_ok=True)
    merged = model.merge_and_unload()
    merged.save_pretrained(str(merged_dir))
    tokenizer.save_pretrained(str(merged_dir))
    print(f'[OK] Đã xuất model gộp LoRA tại: {merged_dir}')

    if args.push_to_hub:
        print(f'Đang đẩy lên HuggingFace Hub: {args.push_to_hub}...', flush=True)
        merged.push_to_hub(args.push_to_hub)
        tokenizer.push_to_hub(args.push_to_hub)
        print(f'[OK] Hoàn tất! Hãy đặt GitHub Secret VIENEU_BACKBONE_REPO={args.push_to_hub}')
    else:
        print('Đẩy thư mục merged lên HuggingFace Hub rồi đặt GitHub Secret VIENEU_BACKBONE_REPO để Studio dùng ngay.')
    return 0


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description='Dataset & LoRA fine-tuning pipeline cho VieNeu-TTS v3-Turbo')
    sub = ap.add_subparsers(dest='cmd', required=True)

    p_prep = sub.add_parser('prepare-dataset', help='Tách audio & gắn nhãn cảm xúc -> metadata.jsonl')
    p_prep.add_argument('--input-dir', required=True)
    p_prep.add_argument('--out-dir', required=True)
    p_prep.add_argument('--whisper-model', default='medium')
    p_prep.add_argument('--min-sec', type=float, default=3.0)
    p_prep.add_argument('--max-sec', type=float, default=12.0)
    p_prep.add_argument('--min-snr', type=float, default=20.0)
    p_prep.add_argument('--max-f0-dev-st', type=float, default=4.5)
    p_prep.add_argument('--no-whisper', action='store_true')
    p_prep.set_defaults(func=cmd_prepare_dataset)

    p_tr = sub.add_parser('train-lora', help='Fine-tune LoRA trên GPU CUDA (Colab/RunPod)')
    p_tr.add_argument('--dataset-dir', required=True)
    p_tr.add_argument('--base-model', default='pnnbao-ump/VieNeu-TTS-0.3B')
    p_tr.add_argument('--output-dir', required=True)
    p_tr.add_argument('--epochs', type=int, default=5)
    p_tr.add_argument('--lora-r', type=int, default=16)
    p_tr.add_argument('--batch-size', type=int, default=2)
    p_tr.add_argument('--lr', type=float, default=2e-4)
    p_tr.add_argument('--allow-text-only', action='store_true')
    p_tr.add_argument('--push-to-hub', default='')
    p_tr.set_defaults(func=cmd_train_lora)

    args = ap.parse_args(argv)
    return int(args.func(args))


if __name__ == '__main__':
    raise SystemExit(main())
