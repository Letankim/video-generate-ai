# -*- coding: utf-8 -*-
"""Chạy VieNeu-TTS trong tiến trình riêng (nếu lỗi không làm tắt app)."""
import json, os, sys, traceback

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass


def say(*a):
    print(*a, flush=True)


def resolve_voice(tts, wanted):
    """Đổi tên hiển thị (vd '⭐ Hải Đăng — Nam · Bắc') thành tên giọng VieNeu nhận ('Hải Đăng')."""
    wanted = wanted.strip()
    try:
        items = list(tts.list_preset_voices())
    except Exception:
        return wanted
    pairs = []
    for it in items:
        if isinstance(it, (list, tuple)) and len(it) >= 2:
            pairs.append((str(it[0]), str(it[1])))
        else:
            pairs.append((str(it), str(it)))
    ids = [vid for _, vid in pairs]
    if wanted in ids:
        return wanted
    for label, vid in pairs:
        if wanted == label:
            return vid
    # tên ngắn nằm trong tên dài: chọn tên dài nhất khớp (tránh 'Adam' khớp nhầm 'Adam bựa')
    found = [vid for vid in ids if vid and vid in wanted]
    if found:
        return max(found, key=len)
    for label, vid in pairs:
        if label and (label in wanted or wanted in label):
            return vid
    return wanted


def pick_auto(tts, gender):
    """Chọn giọng có sẵn theo giới tính ('nam'/'nu'), ưu tiên giọng Bắc và giọng gắn sao."""
    try:
        items = list(tts.list_preset_voices())
    except Exception:
        return None
    prefer = {'nam': ['Hải Đăng', 'Quốc Tuấn', 'Thiện Minh'], 'nu': ['Ngọc Huyền', 'Trúc Ly', 'Đoan Trang']}.get(gender, [])
    labels = [str(it[0] if isinstance(it, (list, tuple)) else it) for it in items]
    for want in prefer:
        for label in labels:
            if want in label:
                return label
    best, score = None, -1
    for it in items:
        label = str(it[0] if isinstance(it, (list, tuple)) else it)
        tail = label.split('—')[-1].lower() if '—' in label else label.lower()
        words = tail.replace('·', ' ').replace('-', ' ').split()
        first = words[0] if words else ''   # sau dấu — là giới tính, rồi mới tới vùng miền
        is_nu = first in ('nữ', 'nu')
        is_nam = first == 'nam'
        if (gender == 'nu' and not is_nu) or (gender == 'nam' and not is_nam):
            continue
        sc = (2 if 'bắc' in words else 0) + (1 if '⭐' in label else 0) - (5 if 'bựa' in label.lower() else 0)
        if sc > score:
            best, score = label, sc
    return best


def main():
    with open(sys.argv[1], encoding='utf-8') as fh:
        job = json.load(fh)
    HERE = os.path.dirname(os.path.abspath(__file__))
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import giong_tu_nhien as GTN
    try:
        from vieneu import Vieneu
    except Exception as e:
        sys.stderr.write('ERR_IMPORT %r\n' % e)
        sys.exit(3)
    say('STAGE load')
    tts = GTN._load_vieneu_engine(threads=max(2, min(4, os.cpu_count() or 2)))
    if job.get('list'):
        for item in tts.list_preset_voices():
            label = item[0] if isinstance(item, (list, tuple)) else item
            say('VOICE\t%s' % label)
        say('DONE')
        return
    try:
        for item in tts.list_preset_voices():
            label = item[0] if isinstance(item, (list, tuple)) else item
            say('VOICE\t%s' % label)
    except Exception:
        pass
    v = job.get('voice') or ''
    if v.startswith('auto:'):
        job['voice'] = pick_auto(tts, v[5:]) or None
        say('PICKED\t%s' % (job['voice'] or ''))
    ref_audio = job.get('ref_audio') or None
    resolved_voice = None if ref_audio else (resolve_voice(tts, job['voice']) if job.get('voice') else None)
    speed = float(job.get('speed') or 1.0)
    emotions = list(job.get('emotions') or [])
    acting_style = str(job.get('acting_style') or 'storyteller_pro').strip() or 'storyteller_pro'
    lock_tone = bool(job.get('lock_tone', False))
    # Giải phóng instance đọc metadata trước khi chạy batch đa tiến trình nếu nhiều câu
    n = len(job['texts'])
    items = []
    for i, (text, out) in enumerate(zip(job['texts'], job['outs'])):
        raw_emo = str(emotions[i] if i < len(emotions) else '').strip()
        emo = 'neutral' if lock_tone else (raw_emo if raw_emo else GTN.infer_vietnamese_emotion(text, idx=i, total=n))
        items.append({
            'text': text,
            'out_wav': out,
            'voice': resolved_voice,
            'ref_audio': ref_audio,
            'emotion': emo,
            'speed': speed,
        })
    say('STAGE say 1 %d' % n)
    GTN.doc_vieneu_batch(
        items,
        sr=44100,
        acting_style=acting_style,
        lock_tone=lock_tone,
        progress_cb=lambda k, tot, _it: say('STAGE say %d %d' % (k, tot)),
    )
    say('MASTERED')
    say('DONE')


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except BaseException:
        traceback.print_exc()
        sys.exit(2)
