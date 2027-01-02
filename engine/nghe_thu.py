# -*- coding: utf-8 -*-
"""Tạo bộ nghe thử đầy đủ cho AI Video Studio Pro:
- 6 mẫu demo sắc thái cảm xúc Vina-TTS (vui, buồn, giận, ngạc nhiên, dịu dàng, chuyển 3 cảm xúc trong 1 câu)
- 25 giọng Vina-TTS (15 miền Bắc + 10 miền Nam/Trung) + giọng nhân bản trong assets/giong
- 6 giọng VieNeu-TTS Python tiêu biểu để so sánh A/B trực tiếp
Chạy: python engine/nghe_thu.py out_dir -> out_dir/*.m4a + out_dir/giong.json"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lam_video import FF, clean_say  # noqa: E402
import io_standard as IO  # noqa: E402

CAU = (
    'Xin chào, đây là giọng đọc mẫu của AI Video Studio Pro. '
    'Âm thanh sắc nét, tự nhiên như người thật, sẵn sàng đồng hành cùng mọi video chuyên nghiệp của bạn!'
)

NORTH_VOICES = [
    ('Hải Đăng', 'Nam · Bắc'),
    ('Xuân Vĩnh', 'Nam · Bắc'),
    ('Ngọc Huyền', 'Nữ · Bắc'),
    ('Trúc Ly', 'Nữ · Bắc'),
    ('Quỳnh Anh', 'Nữ · Bắc'),
    ('Thiện Minh', 'Nam · Bắc'),
    ('Mai Anh', 'Nữ · Bắc'),
    ('Quốc Tuấn', 'Nam · Bắc'),
    ('Phạm Tuyên', 'Nam · Bắc'),
    ('Thanh Bình', 'Nam · Bắc'),
    ('Minh Đức', 'Nam · Bắc'),
    ('Ngọc Linh', 'Nữ · Bắc'),
    ('Đoan Trang', 'Nữ · Bắc'),
    ('Thiền Tâm Đức', 'Nam · Bắc'),
    ('Adam bựa', 'Nam · Bắc'),
]

SOUTH_VOICES = [
    ('Quang Sơn', 'Nam · Nam/Trung'),
    ('Thái Sơn', 'Nam · Nam/Trung'),
    ('Minh Triết', 'Nam · Nam/Trung'),
    ('Đức Trí', 'Nam · Nam/Trung'),
    ('Adam', 'Nam · Nam/Trung'),
    ('Ngọc Trân', 'Nữ · Nam/Trung'),
    ('Thùy Dung', 'Nữ · Nam/Trung'),
    ('Thục Đoan', 'Nữ · Nam/Trung'),
    ('Mỹ Duyên', 'Nữ · Nam/Trung'),
    ('Kim Thanh', 'Nữ · Nam/Trung'),
]

VINA_MOOD_DEMOS = [
    {
        'file': 'v_mood_00',
        'label': 'Vina-TTS · Vui vẻ [vui] (Ngọc Huyền)',
        'voice': 'Ngọc Huyền',
        'emotion': 'funny',
        'mood': 'vui',
        'text': 'Mẹ ơi, con đỗ thủ khoa rồi! Hôm nay cả nhà mình đi ăn mừng thật lớn nhé!',
    },
    {
        'file': 'v_mood_01',
        'label': 'Vina-TTS · Buồn xúc động [buồn] (Trúc Ly)',
        'voice': 'Trúc Ly',
        'emotion': 'sad',
        'mood': 'buồn',
        'text': 'Giá mà ngày ấy tôi giữ lời hứa... có lẽ mọi chuyện đã không thành ra thế này.',
    },
    {
        'file': 'v_mood_02',
        'label': 'Vina-TTS · Giận dữ kịch tính [giận] (Hải Đăng)',
        'voice': 'Hải Đăng',
        'emotion': 'dramatic',
        'mood': 'giận',
        'text': 'Đứng lại ngay! Ông dám lừa dối tất cả mọi người suốt năm năm qua sao?!',
    },
    {
        'file': 'v_mood_03',
        'label': 'Vina-TTS · Ngạc nhiên / Sốc [ngạc nhiên] (Quỳnh Anh)',
        'voice': 'Quỳnh Anh',
        'emotion': 'surprised',
        'mood': 'ngạc nhiên',
        'text': 'Cái gì?! Hóa ra người đứng sau toàn bộ kế hoạch này lại chính là anh ta ư?!',
    },
    {
        'file': 'v_mood_04',
        'label': 'Vina-TTS · Dịu dàng / Ấm áp [dịu dàng] (Ngọc Huyền)',
        'voice': 'Ngọc Huyền',
        'emotion': 'warm',
        'mood': 'dịu dàng',
        'text': 'Đừng lo lắng nữa nhé, có anh ở đây rồi, mọi chuyện khó khăn đều sẽ qua thôi.',
    },
    {
        'file': 'v_mood_05',
        'label': 'Vina-TTS · Chuyển 3 cảm xúc trong 1 câu (Hải Đăng)',
        'voice': 'Hải Đăng',
        'emotion': 'neutral',
        'mood': 'đa cảm xúc',
        'text': '[vui] Mẹ ơi, con đỗ thủ khoa rồi! [ngạc nhiên] Con nói thật không đấy? [dịu dàng] Mẹ ngồi xuống nghe con kể nhé.',
    },
    {
        'file': 'v_mood_06',
        'label': 'Vina-TTS · Kể chuyện Miền Nam Biểu Cảm Pro (Quang Sơn)',
        'voice': 'Quang Sơn',
        'emotion': 'funny',
        'mood': 'storyteller_pro',
        'text': 'Ở cái xóm nhỏ này [cười nhẹ] ai mắc cỡ là đỏ mặt liền. Thằng bạn hỏi: "Sao mày cười hoài vậy?" Thì ra, niềm vui đôi khi giản dị lắm!',
    },
]

VIENEU_COMPARE_VOICES = [
    ('Hải Đăng', 'Nam · Bắc'),
    ('Xuân Vĩnh', 'Nam · Bắc'),
    ('Ngọc Huyền', 'Nữ · Bắc'),
    ('Trúc Ly', 'Nữ · Bắc'),
    ('Quang Sơn', 'Nam · Nam/Trung'),
    ('Thùy Dung', 'Nữ · Nam/Trung'),
]


def _encode_m4a(wav_path: str, m4a_path: str, af: str = None) -> None:
    IO.master_audio_to_m4a(
        wav_path,
        m4a_path,
        ff=FF,
        target_lufs=-16.0,
        true_peak=-1.5,
        lra=7.0,
        extra_af=af or '',
        bitrate=IO.BROADCAST_PREVIEW_BITRATE,
        channels=IO.BROADCAST_AUDIO_CHANNELS,
        sr=IO.BROADCAST_SR,
    )
    os.remove(wav_path)


CLONE_FRIENDLY_LABELS = {
    'triet_ly_dem_khuya.wav': ('Giọng Triết Lý Đêm Khuya', 'Nam trầm ấm · Triết lý / Đêm khuya · Vina-TTS'),
    'nu_truyen_cam.wav': ('Giọng Nữ Truyền Cảm · Chữa Lành', 'Nữ dịu dàng tâm sự · Chữa lành / Kể chuyện · Vina-TTS'),
    'cam_xuc_tu_nhien.wav': ('Giọng Biểu Cảm Mẫu', 'Biểu cảm tự nhiên · Kể chuyện / Creator · Vina-TTS'),
}


def _gen_vieneu_fallback_or_compare(out: str, GTN, voices_only=None):
    tts = GTN._load_vieneu_engine(threads=max(2, min(4, os.cpu_count() or 2)))
    src_sr = int(getattr(tts, 'sample_rate', 48000) or 48000)
    text = GTN._clean_text_for_vieneu(clean_say(CAU))
    meta = []

    if voices_only is not None:
        # Chế độ tạo 6 giọng so sánh A/B với Vina-TTS
        for i, (vname, note) in enumerate(voices_only):
            wav = os.path.join(out, f'vn_{i:02d}.wav')
            m4a = os.path.join(out, f'vn_{i:02d}.m4a')
            try:
                audio = GTN._vieneu_infer_safe(tts, text, voice=vname)
                arr = GTN.compress_long_internal_pauses(audio, src_sr, max_pause_s=0.30, target_pause_s=0.14)
                GTN._write_pcm16_wav(wav, arr, src_sr)
                _encode_m4a(wav, m4a, af=GTN.FFMPEG_FILTER_STUDIO)
                meta.append({
                    'label': f'{vname} (VieNeu-TTS)',
                    'file': os.path.basename(m4a),
                    'engine': 'vieneu',
                    'group': 'vieneu',
                    'mood': '',
                    'note': f'{note} · so sánh A/B',
                })
                print('OK [VieNeu A/B]', vname, flush=True)
            except Exception as e:
                print('LOI [VieNeu A/B]', vname, e, flush=True)
        return meta

    # Fallback đầy đủ nếu chưa có vina-tts
    items = []
    for it in tts.list_preset_voices():
        label = str(it[0] if isinstance(it, (list, tuple)) else it)
        vid = str(it[1]) if isinstance(it, (list, tuple)) and len(it) > 1 else label
        items.append((label, {'voice': vid}, 'vieneu', ''))
    gdir = os.path.join(HERE, 'assets', 'giong')
    for f in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
        if f.startswith('.'):
            continue
        ref = os.path.join(out, 'ref_' + os.path.splitext(f)[0] + '.wav')
        subprocess.run([FF, '-v', 'error', '-y', '-i', os.path.join(gdir, f), '-ac', '1', '-ar', '24000', '-t', '15', ref], check=True)
        items.append(('clone:' + f, {'ref_audio': ref}, 'clone', 'Giọng nhân bản'))
    for i, (label, kw, grp, note) in enumerate(items):
        wav = os.path.join(out, f'g_{i:02d}.wav')
        m4a = os.path.join(out, f'g_{i:02d}.m4a')
        try:
            audio = GTN._vieneu_infer_safe(tts, text, voice=kw.get('voice'), ref_audio=kw.get('ref_audio'))
            arr = GTN.compress_long_internal_pauses(audio, src_sr, max_pause_s=0.30, target_pause_s=0.14)
            GTN._write_pcm16_wav(wav, arr, src_sr)
            _encode_m4a(wav, m4a, af=GTN.FFMPEG_FILTER_STUDIO)
            meta.append({
                'label': label,
                'file': os.path.basename(m4a),
                'engine': 'vieneu',
                'group': grp,
                'mood': '',
                'note': note,
            })
            print('OK [VieNeu]', label, flush=True)
        except Exception as e:
            print('LOI [VieNeu]', label, e, flush=True)
    return meta


def main(out):
    os.makedirs(out, exist_ok=True)
    import giong_tu_nhien as GTN
    vina_bin, vina_ok = GTN.vina_tts_ready()
    if vina_bin and vina_ok:
        items_v = []
        meta_specs = []

        # Nhóm 1: 6 mẫu demo sắc thái cảm xúc Vina-TTS
        for dm in VINA_MOOD_DEMOS:
            wav = os.path.join(out, f"{dm['file']}.wav")
            m4a = os.path.join(out, f"{dm['file']}.m4a")
            items_v.append({
                'text': dm['text'],
                'out_wav': wav,
                'voice': dm['voice'],
                'emotion': dm['emotion'],
                'speed': 1.0,
            })
            meta_specs.append({
                'label': dm['label'],
                'wav': wav,
                'm4a': m4a,
                'engine': 'vina',
                'group': 'vina_mood',
                'mood': dm['mood'],
                'note': GTN.strip_vina_tags(dm['text']),
            })

        # Nhóm 2: Đủ 25 giọng Vina-TTS (15 Bắc + 10 Nam/Trung)
        for i, (vname, note) in enumerate(NORTH_VOICES + SOUTH_VOICES):
            wav = os.path.join(out, f'g_{i:02d}.wav')
            m4a = os.path.join(out, f'g_{i:02d}.m4a')
            items_v.append({
                'text': CAU,
                'out_wav': wav,
                'voice': vname,
                'emotion': 'excited',
                'speed': 1.0,
            })
            meta_specs.append({
                'label': vname,
                'wav': wav,
                'm4a': m4a,
                'engine': 'vina',
                'group': 'vina',
                'mood': '',
                'note': note,
            })

        # Nhóm 3: Giọng nhân bản trong engine/assets/giong/
        gdir = os.path.join(HERE, 'assets', 'giong')
        c_idx = 0
        for f in sorted(os.listdir(gdir)) if os.path.isdir(gdir) else []:
            if f.startswith('.'):
                continue
            ref = os.path.join(out, 'ref_' + os.path.splitext(f)[0] + '.wav')
            subprocess.run([FF, '-v', 'error', '-y', '-i', os.path.join(gdir, f), '-ac', '1', '-ar', '24000', '-t', '15', ref], check=True)
            wav = os.path.join(out, f'c_{c_idx:02d}.wav')
            m4a = os.path.join(out, f'c_{c_idx:02d}.m4a')
            items_v.append({
                'text': CAU,
                'out_wav': wav,
                'ref_audio': ref,
                'emotion': 'excited',
                'speed': 1.0,
            })
            cl_lbl, cl_note = CLONE_FRIENDLY_LABELS.get(f, ('clone:' + f, 'Giọng nhân bản · Vina-TTS'))
            meta_specs.append({
                'label': cl_lbl,
                'wav': wav,
                'm4a': m4a,
                'engine': 'vina',
                'group': 'clone',
                'mood': '',
                'note': cl_note,
            })
            c_idx += 1

        try:
            n_mood = len(VINA_MOOD_DEMOS)
            print(f'Tạo {len(items_v)} mẫu Vina-TTS ({n_mood} demo sắc thái + 25 giọng + {c_idx} clone)...', flush=True)
            GTN.doc_vina_batch(items_v[:n_mood], ff=FF, sr=44100, max_workers=4, allow_mood_shift=True, acting_style='storyteller_pro')
            GTN.doc_vina_batch(items_v[n_mood:], ff=FF, sr=44100, max_workers=4, allow_mood_shift=False)
            meta = []
            for sp in meta_specs:
                _encode_m4a(sp['wav'], sp['m4a'])
                meta.append({
                    'label': sp['label'],
                    'file': os.path.basename(sp['m4a']),
                    'engine': sp['engine'],
                    'group': sp['group'],
                    'mood': sp['mood'],
                    'note': sp['note'],
                })
                print(f"OK [{sp['group']}]", sp['label'], flush=True)

            # Nhóm 4: 6 giọng VieNeu-TTS Python tiêu biểu để so sánh A/B trực tiếp
            try:
                print('Tạo thêm 6 giọng VieNeu-TTS Python để so sánh A/B...', flush=True)
                meta.extend(_gen_vieneu_fallback_or_compare(out, GTN, voices_only=VIENEU_COMPARE_VOICES))
            except Exception as e_vn:
                print('Bỏ qua nhóm so sánh VieNeu-TTS:', e_vn, flush=True)

            # Nhóm 5: 2 mẫu nghe thử ElevenLabs v3 nếu có ELEVENLABS_API_KEY
            if os.environ.get('ELEVENLABS_API_KEY', '').strip():
                try:
                    el_samples = [
                        ('el_00', 'storyteller', 'ElevenLabs v3 · Nam Kể Chuyện Biểu Cảm', 'funny',
                         '[chuckles] Ở cái xóm này, ai cũng tưởng ảnh lạnh lùng lắm... nhưng hóa ra ảnh thương cả nhà nhất đó!'),
                        ('el_01', 'narrator_f', 'ElevenLabs v3 · Nữ Kể Chuyện Ấm Áp', 'warm',
                         '[sighs] Có những ngày mệt nhoài, chỉ cần một câu hỏi thăm nhẹ nhàng thôi cũng đủ ấm lòng rồi.'),
                    ]
                    el_items = [
                        {'text': txt, 'out_wav': os.path.join(out, f'{fid}.wav'), 'voice': vp, 'emotion': em, 'speed': 1.0}
                        for fid, vp, _, em, txt in el_samples
                    ]
                    GTN.doc_elevenlabs_batch(el_items, ff=FF, sr=44100, acting_style='storyteller_pro')
                    for fid, vp, lbl, em, txt in el_samples:
                        wav_p = os.path.join(out, f'{fid}.wav')
                        m4a_p = os.path.join(out, f'{fid}.m4a')
                        _encode_m4a(wav_p, m4a_p)
                        meta.append({
                            'label': lbl,
                            'file': os.path.basename(m4a_p),
                            'engine': 'elevenlabs',
                            'group': 'elevenlabs',
                            'mood': em,
                            'note': GTN.strip_vina_tags(txt),
                        })
                        print('OK [ElevenLabs]', lbl, flush=True)
                except Exception as e_el:
                    print('Bỏ qua nghe thử ElevenLabs:', e_el, flush=True)

            json.dump(meta, open(os.path.join(out, 'giong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print(f'HOÀN TẤT: {len(meta)} mẫu nghe thử.', flush=True)
            return
        except Exception as e:
            print('Vina-TTS nghe thử lỗi, chuyển sang VieNeu Python:', e, flush=True)

    meta = _gen_vieneu_fallback_or_compare(out, GTN, voices_only=None)
    json.dump(meta, open(os.path.join(out, 'giong.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'nghe_thu')
