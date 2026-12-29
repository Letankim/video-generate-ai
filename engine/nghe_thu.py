# -*- coding: utf-8 -*-
"""Tạo đoạn nghe thử cho mọi giọng VieNeu (và giọng nhân bản trong assets/giong).
Chạy: python engine/nghe_thu.py out_dir   -> out_dir/g_XX.m4a + out_dir/giong.json"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lam_video import FF, clean_say  # noqa: E402

CAU = ('Xin chào, đây là giọng đọc mẫu của AI Video Studio Pro. '
       'Âm thanh sắc nét, tự nhiên như người thật, sẵn sàng đồng hành cùng mọi video chuyên nghiệp của bạn!')


def main(out):
    os.makedirs(out, exist_ok=True)
    import giong_tu_nhien as GTN
    vina_bin, vina_ok = GTN.vina_tts_ready()
    if vina_bin and vina_ok:
        ALL_VINA_VOICES = [
            'Hải Đăng', 'Xuân Vĩnh', 'Ngọc Huyền', 'Trúc Ly', 'Quỳnh Anh',
            'Thiện Minh', 'Mai Anh', 'Quốc Tuấn', 'Phạm Tuyên', 'Thanh Bình',
            'Minh Đức', 'Ngọc Linh', 'Đoan Trang', 'Thiền Tâm Đức', 'Adam bựa',
            'Quang Sơn', 'Thái Sơn', 'Minh Triết', 'Đức Trí', 'Adam',
            'Ngọc Trân', 'Thùy Dung', 'Thục Đoan', 'Mỹ Duyên', 'Kim Thanh',
        ]
        items_v = []
        labels_v = []
        for i, vname in enumerate(ALL_VINA_VOICES):
            wav = os.path.join(out, f'g_{i:02d}.wav')
            items_v.append({'text': CAU, 'out_wav': wav, 'voice': vname, 'emotion': 'excited', 'speed': 1.0})
            labels_v.append((vname, wav, os.path.join(out, f'g_{i:02d}.m4a')))
        gdir = os.path.join(HERE, 'assets', 'giong')
        for f in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
            if f.startswith('.'):
                continue
            i = len(items_v)
            ref = os.path.join(out, 'ref_' + os.path.splitext(f)[0] + '.wav')
            subprocess.run([FF, '-v', 'error', '-y', '-i', os.path.join(gdir, f), '-ac', '1', '-ar', '24000', '-t', '15', ref], check=True)
            wav = os.path.join(out, f'g_{i:02d}.wav')
            items_v.append({'text': CAU, 'out_wav': wav, 'ref_audio': ref, 'emotion': 'excited', 'speed': 1.0})
            labels_v.append(('clone:' + f, wav, os.path.join(out, f'g_{i:02d}.m4a')))
        try:
            print(f'Tạo {len(items_v)} giọng nghe thử siêu nhanh bằng Vina-TTS (Rust)...', flush=True)
            GTN.doc_vina_batch(items_v, ff=FF, sr=44100, max_workers=4)
            meta = []
            for label, wav, m4a in labels_v:
                subprocess.run([FF, '-v', 'error', '-y', '-i', wav, '-ac', '1', '-ar', '44100', '-c:a', 'aac', '-b:a', '96k', m4a], check=True)
                os.remove(wav)
                meta.append({'label': label, 'file': os.path.basename(m4a)})
                print('OK [Vina]', label, flush=True)
            json.dump(meta, open(os.path.join(out, 'giong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            return
        except Exception as e:
            print('Vina-TTS nghe thử lỗi, chuyển sang VieNeu Python:', e, flush=True)

    tts = GTN._load_vieneu_engine(threads=max(2, min(4, os.cpu_count() or 2)))
    src_sr = int(getattr(tts, 'sample_rate', 48000) or 48000)
    items = []
    for it in tts.list_preset_voices():
        label = str(it[0] if isinstance(it, (list, tuple)) else it)
        vid = str(it[1]) if isinstance(it, (list, tuple)) and len(it) > 1 else label
        items.append((label, {'voice': vid}))
    gdir = os.path.join(HERE, 'assets', 'giong')
    for f in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        if f.startswith('.'):
            continue
        ref = os.path.join(out, 'ref_' + os.path.splitext(f)[0] + '.wav')
        subprocess.run([FF, '-v', 'error', '-y', '-i', os.path.join(gdir, f), '-ac', '1', '-ar', '24000', '-t', '15', ref], check=True)
        items.append(('clone:' + f, {'ref_audio': ref}))
    text = GTN._clean_text_for_vieneu(clean_say(CAU))
    meta = []
    for i, (label, kw) in enumerate(items):
        wav = os.path.join(out, f'g_{i:02d}.wav')
        m4a = os.path.join(out, f'g_{i:02d}.m4a')
        try:
            audio = GTN._vieneu_infer_safe(tts, text, voice=kw.get('voice'), ref_audio=kw.get('ref_audio'))
            arr = GTN.compress_long_internal_pauses(audio, src_sr, max_pause_s=0.30, target_pause_s=0.14)
            GTN._write_pcm16_wav(wav, arr, src_sr)
            subprocess.run([FF, '-v', 'error', '-y', '-i', wav, '-af', GTN.FFMPEG_FILTER_STUDIO, '-ac', '1', '-ar', '44100', '-c:a', 'aac', '-b:a', '96k', m4a], check=True)
            os.remove(wav)
            meta.append({'label': label, 'file': os.path.basename(m4a)})
            print('OK', label, flush=True)
        except Exception as e:                      # một giọng lỗi thì bỏ qua, làm tiếp giọng khác
            print('LOI', label, e, flush=True)
    json.dump(meta, open(os.path.join(out, 'giong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'nghe_thu')
