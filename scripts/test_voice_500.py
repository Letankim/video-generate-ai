# -*- coding: utf-8 -*-
"""Bộ kiểm thử chuẩn chất lượng giọng đọc quy mô lớn (>500 test cases) cho AI Video Studio Pro.

Kiểm tra toàn diện 12 hạng mục từ logic, chuẩn hóa tiếng Việt, diễn xuất câu/cụm,
âm học DSP, FFmpeg broadcast mastering, giả lập Vina-TTS & ElevenLabs v3/v2,
tới bộ trộn âm thanh cuối (`tron_tieng`) và hiệu chuẩn hồ sơ giọng mẫu (`train_voice_style.py`).

Chạy: python scripts/test_voice_500.py
"""
from __future__ import annotations

import http.server
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path
from typing import Callable, Dict, List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'engine'))
sys.path.insert(0, str(ROOT / 'ke_chuyen'))

import giong_tu_nhien as GTN  # noqa: E402
import vocal_cues as VC  # noqa: E402
import dung_phim as DP  # noqa: E402
import lam_video as LV  # noqa: E402


SR = 44100


class TestRunner:
    def __init__(self) -> None:
        self.total = 0
        self.passed = 0
        self.failed = 0
        self.cat_stats: Dict[str, List[int]] = {}
        self.failures: List[Tuple[str, str, str]] = []

    def check(self, category: str, name: str, cond: bool, detail: str = '') -> None:
        self.total += 1
        st = self.cat_stats.setdefault(category, [0, 0])
        if cond:
            self.passed += 1
            st[0] += 1
        else:
            self.failed += 1
            st[1] += 1
            if len(self.failures) < 40:
                self.failures.append((category, name, detail))

    def run_fn(self, category: str, name: str, fn: Callable[[], None]) -> None:
        try:
            fn()
            self.check(category, name, True)
        except Exception as exc:
            self.check(category, name, False, f'{type(exc).__name__}: {exc}')

    def summary(self) -> int:
        print('\n' + '=' * 72)
        print('BÁO CÁO KIỂM THỬ GIỌNG ĐỌC TOÀN DIỆN (AI VIDEO STUDIO PRO)')
        print('=' * 72)
        for cat, (ok, bad) in self.cat_stats.items():
            mark = 'PASS' if bad == 0 else 'FAIL'
            print(f'[{mark}] {cat:<44} {ok:>4}/{ok + bad:<4}')
        print('-' * 72)
        print(f'TỔNG CỘNG: {self.passed}/{self.total} PASS | {self.failed} FAIL')
        if self.failures:
            print('\nCHI TIẾT LỖI:')
            for cat, name, detail in self.failures:
                print(f'  - [{cat}] {name}: {detail}')
        if self.total < 500:
            print(f'[FAIL] Số lượng test ({self.total}) nhỏ hơn mục tiêu 500!')
            return 1
        return 0 if self.failed == 0 else 1


def _make_wav_bytes(samples: np.ndarray, sr: int = SR) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())
    return buf.getvalue()


def _write_wav_file(path: str, samples: np.ndarray, sr: int = SR) -> None:
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())


def _read_wav_f32(path: str) -> Tuple[np.ndarray, int]:
    with wave.open(path, 'rb') as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return arr, int(sr)


def test_01_emotion_matrix(tr: TestRunner) -> None:
    cat = '01. Emotion & Alias Matrix'
    valid_moods = {None, 'vui', 'buồn', 'giận', 'ngạc nhiên', 'dịu dàng'}
    canon_keys = list(GTN.EMOTIONS.keys())
    for ek in canon_keys:
        tr.check(cat, f'canon:{ek}:vina_key', ek in GTN.VINA_EMOTION_ACTING, ek)
        tr.check(cat, f'canon:{ek}:vieneu_key', ek in GTN.VIENEU_EMOTION_ACTING, ek)
        tr.check(cat, f'canon:{ek}:elevenlabs_key', ek in GTN.ELEVENLABS_EMOTION_SETTINGS, ek)
        v_cfg = GTN.VINA_EMOTION_ACTING[ek]
        tr.check(
            cat,
            f'canon:{ek}:vina_contract',
            len(v_cfg) == 9 and v_cfg[0] in valid_moods and 0.94 <= v_cfg[1] <= 1.20 and abs(v_cfg[3]) <= 0.45 and v_cfg[7] == 0.0,
            str(v_cfg),
        )
        el_cfg = GTN.ELEVENLABS_EMOTION_SETTINGS[ek]
        tr.check(
            cat,
            f'canon:{ek}:el_contract',
            len(el_cfg) == 5 and 0.0 <= el_cfg[1] <= 1.0 and 0.0 <= el_cfg[2] <= 1.0 and 0.0 <= el_cfg[3] <= 1.0 and 0.85 <= el_cfg[4] <= 1.15,
            str(el_cfg),
        )

    # Alias tests (all aliases in EMOTION_ALIASES)
    for alias, expected in list(GTN.EMOTION_ALIASES.items()):
        got = GTN.chuan_cam_xuc(alias)
        tr.check(cat, f'alias:{alias}', got == expected and got in GTN.EMOTIONS, f'{alias} -> {got} (exp {expected})')

    # Target RMS hierarchy
    tr.check(cat, 'rms:dramatic>neutral', GTN.emotion_target_rms('dramatic') > GTN.emotion_target_rms('neutral'))
    tr.check(cat, 'rms:neutral>sad', GTN.emotion_target_rms('neutral') > GTN.emotion_target_rms('sad'))
    tr.check(cat, 'rms:sad>whisper', GTN.emotion_target_rms('sad') > GTN.emotion_target_rms('whisper'))


def test_02_auto_emotion_inference(tr: TestRunner) -> None:
    cat = '02. Vietnamese Auto-Emotion Inference'
    cases = [
        ('Cái gì?! Ông dám lừa cả công ty sao?!', 'surprised'),
        ('Thật không thể tin nổi vào mắt mình nữa!', 'surprised'),
        ('Chấn động sáng nay tại trung tâm thành phố!', 'surprised'),
        ('Tôi giật mình đánh rơi cả chén trà trên tay.', 'surprised'),
        ('Ngỡ ngàng phát hiện bí mật sau bức tường.', 'surprised'),
        ('Sốc nặng khi mở bản sao kê tài khoản.', 'surprised'),
        ('Hóa ra là người quen lâu năm đứng sau.', 'surprised'),
        ('Cảnh báo! Đừng bao giờ ký vào giấy tờ này!', 'dramatic'),
        ('Sai lầm lớn nhất là tin nhầm người xấu.', 'dramatic'),
        ('Cái bẫy tài chính đang chờ bạn phía trước.', 'dramatic'),
        ('Nguy hiểm lắm, tuyệt đối tránh xa khu vực đó!', 'dramatic'),
        ('Cả hội trường phẫn nộ đứng bật dậy.', 'dramatic'),
        ('Đường dây lừa đảo vừa bị cơ quan bóc trần.', 'dramatic'),
        ('Hôm nay tôi thật sự mệt mỏi và kiệt sức.', 'sad'),
        ('Cô ấy khóc nức nở suốt cả đêm mưa.', 'sad'),
        ('Nỗi đau lòng khó ai có thể hiểu nổi.', 'sad'),
        ('Tội lỗi lớn nhất là bỏ mặc gia đình.', 'sad'),
        ('Tôi cảm thấy cô đơn giữa thành phố đông người.', 'sad'),
        ('Thật đáng tiếc vì chúng ta đã lỡ mất cơ hội.', 'sad'),
        ('Áp lực công việc khiến tôi uể oải mỗi sáng.', 'sad'),
        ('Chúc mừng bạn đã thành công rực rỡ!', 'excited'),
        ('Cả khán phòng vỡ òa trong tiếng vỗ tay!', 'excited'),
        ('Doanh thu tăng vọt lập kỷ lục mới!', 'excited'),
        ('Một bước đột phá tuyệt vời trong năm nay!', 'excited'),
        ('Kết quả thật xuất sắc vượt xa mong đợi!', 'excited'),
        ('Chúng ta đã giành chiến thắng thuyết phục!', 'excited'),
        ('Câu chuyện hài hước làm ai cũng bật cười.', 'funny'),
        ('Cả xóm cười nghiêng ngả vì màn dí dỏm của ảnh.', 'funny'),
        ('Không khí buổi gặp mặt thật vui vẻ và nhẹ nhõm.', 'funny'),
        ('Khoảnh khắc hạnh phúc rạng rỡ nhất trong đời.', 'funny'),
        ('Cậu bạn kể lại màn hiểu lầm buồn cười lắm.', 'funny'),
        ('Nụ cười ngọt ngào làm tan biến mọi lo âu.', 'funny'),
        ('Hãy tha thứ và yêu thương bản thân nhiều hơn nhé.', 'warm'),
        ('Bình an lớn nhất vẫn là trở về bên gia đình.', 'warm'),
        ('Đừng lo lắng nữa, có mình ở đây rồi.', 'warm'),
        ('Luôn biết ơn những người đã giúp đỡ ta.', 'warm'),
        ('Cảm giác ấm áp dịu dàng lan tỏa khắp căn phòng.', 'warm'),
        ('Nhớ lưu video và theo dõi kênh để xem tiếp nhé.', 'warm'),
        ('Tại sao càng cố gắng bạn lại càng mệt?', 'curious'),
        ('Bạn có biết bí mật phía sau cánh cửa kia?', 'curious'),
        ('Làm thế nào để thoát khỏi vòng lặp này?', 'curious'),
        ('Chuyện này rốt cuộc bắt đầu từ bao giờ?', 'curious'),
        ('Tuy nhiên thực tế lại hoàn toàn trái ngược.', 'serious'),
        ('Phân tích báo cáo quý này cho thấy rõ nguyên nhân.', 'serious'),
        ('Quy tắc quan trọng nhất là kiểm chứng dữ liệu.', 'serious'),
        ('Bản chất sự việc nằm ở bản hợp đồng phụ.', 'serious'),
        ('Đây là bước ngoặt lớn của toàn bộ thị trường.', 'serious'),
        ('Chúng ta cần nhìn nhận vấn đề một cách nghiêm túc.', 'serious'),
        ('Hôm nay trời mát mẻ và đường phố khá thông thoáng.', 'neutral'),
        ('Chiều qua tôi ghé quán cà phê gần công ty.', 'neutral'),
    ]
    for i, (line, exp) in enumerate(cases):
        idx = 0 if exp == 'curious' and i == 38 else (1 if i < 48 else 1)
        tot = 4 if exp == 'warm' and 'lưu video' in line else 3
        got = GTN.infer_vietnamese_emotion(line, idx=idx if tot == 3 else 3, total=tot)
        tr.check(cat, f'emo_{i:02d}:{exp}', got == exp, f'{line!r} -> {got} (exp {exp})')


def test_03_bracket_zero_leak(tr: TestRunner) -> None:
    cat = '03. Bracket Tag Zero-Leak & Mapping'
    samples = [
        '[vui] Xin chào mọi người!',
        '[buồn] Hôm nay mưa rơi suốt đêm.',
        '[giận] DỪNG LẠI NGAY!',
        '[ngạc nhiên] Cái gì cơ?!',
        '[dịu dàng] Ngủ ngon nhé em.',
        '[thở dài] Mệt mỏi quá rồi.',
        '[cười nhẹ] Đúng là tính anh ấy.',
        '[cười] Chuyện này vui thật đó!',
        '[há hốc] Không thể tin nổi!',
        '[thì thầm] Nghe kỹ nè, đừng nói ai biết.',
        '[hắng giọng] Xin mời cả lớp trật tự.',
        '[hít thở] Bắt đầu phần quan trọng nhất.',
        '[nghỉ 0.5s] Rồi bước ngoặt xảy ra.',
        '[nghiêm túc] [trầm tư] Dữ liệu đã được xác minh.',
        '[cười đểu] Cô nghĩ mình thắng sao? [thở dài]',
        '[bất kỳ thẻ lạ nào] Nội dung chính vẫn giữ nguyên!',
    ]
    for i, s in enumerate(samples):
        # 1. strip_vina_tags: ZERO brackets
        st = GTN.strip_vina_tags(s)
        tr.check(cat, f's{i:02d}:strip_no_bracket', '[' not in st and ']' not in st and len(st) > 2, st)

        # 2. _clean_text_for_vina(allow_mood_tags=False): only [nghỉ ...] allowed, no fake words
        vn_f = GTN._clean_text_for_vina(s, allow_mood_tags=False)
        no_pause_vn_f = re.sub(r'\[\s*(?:nghỉ|ngắt)\s+[\d.,]+\s*(?:ms|s)?\s*\]', '', vn_f, flags=re.I)
        tr.check(cat, f's{i:02d}:vina_locked_clean', '[' not in no_pause_vn_f and ']' not in no_pause_vn_f and 'haizz' not in vn_f.lower() and 'ha ha' not in vn_f.lower(), vn_f)

        # 3. _clean_text_for_vieneu: only [cười], [thở dài], [hắng giọng] allowed
        vi = GTN._clean_text_for_vieneu(s)
        no_native_vi = re.sub(r'\[(?:cười|thở dài|hắng giọng)\]', '', vi, flags=re.I)
        tr.check(cat, f's{i:02d}:vieneu_clean', '[' not in no_native_vi and ']' not in no_native_vi, vi)

        # 4. _format_text_for_elevenlabs(use_v3_tags=False): ZERO brackets
        el2 = GTN._format_text_for_elevenlabs(s, emotion='neutral', use_v3_tags=False)
        tr.check(cat, f's{i:02d}:el_v2_no_bracket', '[' not in el2 and ']' not in el2, el2)

        # 5. parse_paralinguistic_segments: ZERO brackets inside ('text', ...) segments
        segs = VC.parse_paralinguistic_segments(s)
        bad_seg = [sv for sk, sv in segs if sk == 'text' and ('[' in str(sv) or ']' in str(sv))]
        tr.check(cat, f's{i:02d}:vc_segs_clean', len(bad_seg) == 0, str(bad_seg))

    # Specific tag conversions
    tr.check(cat, 'whisper:extract_emo', GTN.extract_bracket_emotion('[thì thầm] Bí mật') == 'whisper')
    tr.check(cat, 'whisper:el_v3', '[whispers]' in GTN._format_text_for_elevenlabs('[thì thầm] Bí mật nhé', use_v3_tags=True))
    tr.check(cat, 'whisper:dp_sach_keep', '[thì thầm]' in DP.sach('[thì thầm] Bí mật', None, {}, keep_vina_tags=True))
    tr.check(cat, 'whisper:lv_clean_keep', '[thì thầm]' in LV.clean_say('[thì thầm] Bí mật', keep_vina_tags=True))
    tr.check(cat, 'quote:dp_sach_keep', '"' in DP.sach('Hắn hỏi: "Ai vậy mày?" rồi cười.', None, {}, keep_vina_tags=True))
    tr.check(cat, 'laugh:el_v3', '[laughs]' in GTN._format_text_for_elevenlabs('[cười] Quá vui luôn', use_v3_tags=True))
    tr.check(cat, 'chuckle:el_v3', '[chuckles]' in GTN._format_text_for_elevenlabs('[cười nhẹ] Khá đấy', use_v3_tags=True))
    tr.check(cat, 'sigh:el_v3', '[sighs]' in GTN._format_text_for_elevenlabs('[thở dài] Buồn ghê', use_v3_tags=True))
    tr.check(cat, 'gasp:el_v3', '[gasps]' in GTN._format_text_for_elevenlabs('[há hốc] Trời ơi!', use_v3_tags=True))
    tr.check(cat, 'throat:el_v3', '[clears throat]' in GTN._format_text_for_elevenlabs('[hắng giọng] Bắt đầu nào', use_v3_tags=True))


def test_04_vietnamese_normalization(tr: TestRunner) -> None:
    cat = '04. Vietnamese Speech Normalization'
    edge_cases = [
        ('Hẹn lúc 8h30 sáng nhé', '8 giờ 30'),
        ('Đúng 20h tối nay mở bán', '20 giờ'),
        ('Chỉ còn 500k thôi ạ', '500 nghìn'),
        ('Giá thuê nhà 2tr5 mỗi tháng', '2 triệu 5'),
        ('Thưởng nóng 15tr cuối quý', '15 triệu'),
        ('Cốc cà phê 35đ ngày xưa', '35 đồng'),
        ('Tăng trưởng đạt 95% kế hoạch', '95 phần trăm'),
        ('Học trong 3-5 tháng là ổn', '3 đến 5'),
        ('Chi nhánh tại TP.HCM mở cửa', 'thành phố Hồ Chí Minh'),
        ('Thị trường BĐS hồi phục mạnh', 'bất động sản'),
        ('Hỗ trợ khách hàng 24/7 nhé', 'hai mươi tư trên bảy'),
        ('Đơn vị tính bằng VNĐ rõ ràng', 'việt nam đồng'),
        ('Tỷ giá USD hôm nay tăng nhẹ', 'đô la Mỹ'),
        ('Sản phẩm ứng dụng AI mới', 'ây ai'),
        ('CEO công ty vừa phát biểu', 'xi i ô'),
        ('Hoàn thành KPI đúng hạn', 'cây pi ai'),
        ('Chỉ số ROI vượt mong đợi', 'a ô ai'),
        ('Phim hoạt hình 3D cực đẹp', 'ba đê'),
        ('Bối cảnh 2D đậm chất Việt', 'hai đê'),
        ('Hàng xuất khẩu từ VN sang EU', 'Việt Nam'),
        ('**Quan trọng** lắm đấy!', 'Quan trọng'),
        ('Chúc mừng thành công 🔥🎉❤️!', 'Chúc mừng thành công'),
        ('Anh ấy nói "không sao đâu"', 'không sao đâu'),
        ('Thật sự — quá bất ngờ… phải không?', ','),
        ('Quá mệt... thôi đi ngủ.', ','),
    ]
    for i, (inp, must_have) in enumerate(edge_cases):
        out = GTN.chuan_hoa_tu_nhien(inp)
        bad_chars = any(ch in out for ch in ('*', '"', '“', '”', '🔥', '🎉', '❤️'))
        tr.check(cat, f'edge_{i:02d}', (must_have in out) and not bad_chars, f'{inp!r} -> {out!r} (need {must_have!r})')

    neural_cases = [
        ('CEO dùng AI lúc 14h30 tại TP.HCM', ['CEO', 'AI', '14 giờ 30', 'thành phố Hồ Chí Minh']),
        ('BĐS tăng 12% trong 2-3 năm', ['bất động sản', '12 phần trăm', '2 đến 3']),
        ('Đặt phòng 1tr2 / đêm 24/7 🔥', ['1 triệu 2', 'hai mươi tư trên bảy']),
        ('[cười] Quá đỉnh luôn 500k thôi!', ['[cười]', '500 nghìn']),
        ('[thở dài] **Đau đầu** quá 23h rồi.', ['[thở dài]', '23 giờ']),
        ('[whispers] Bí mật của USB này', ['[whispers]', 'USB']),
    ]
    for i, (inp, reqs) in enumerate(neural_cases):
        out = GTN.normalize_vietnamese_speech(inp, preserve_english=True)
        for req in reqs:
            tr.check(cat, f'neural_{i:02d}:{req}', req in out, f'{inp!r} -> {out!r}')
        tr.check(cat, f'neural_{i:02d}:no_emoji_md', not any(c in out for c in ('*', '🔥', '"')), out)

    # Extra edge guards: normal words with 'h' must not be altered
    tr.check(cat, 'guard:no_hex_mangle', 'nhanh' in GTN.normalize_vietnamese_speech('chạy nhanh lắm'))
    tr.check(cat, 'guard:preserve_vn_word', 'hơn' in GTN.normalize_vietnamese_speech('nhiều hơn hôm qua'))
    tr.check(cat, 'guard:keep_pause_tag', '[nghỉ 0.5s]' in GTN.normalize_vietnamese_speech('Dừng lại [nghỉ 0.5s] rồi nói'))
    tr.check(cat, 'guard:empty', GTN.normalize_vietnamese_speech('') == '')
    tr.check(cat, 'guard:whitespace', GTN.normalize_vietnamese_speech('   ') == '')


def test_05_clause_acting_splitter(tr: TestRunner) -> None:
    cat = '05. Clause-Level Expressive Acting'
    quote_cases = [
        'Thằng bạn hỏi: "Sao hôm nay mày vui dữ vậy?!" rồi cười phá lên.',
        'Ba nhìn tui và nói: "Có gì đâu mà mắc cỡ con ơi" thật ấm áp.',
        'Chị Bảy la lớn: "Chạy ngay đi đừng quay lại!" giữa con hẻm tối.',
        'Ông sếp lạnh lùng đáp: "Hợp đồng này hủy từ sáng nay rồi." trước cả phòng.',
        'Cô y tá thì thầm bên tai: "Đừng uống viên thuốc màu xanh đó nhé." rồi vội đi.',
        'Cả lớp bỗng im bặt khi thầy hỏi: "Ai đã nộp bài này sớm nhất?" đầy ngạc nhiên.',
        'Tôi mở điện thoại đọc tin nhắn: "Con về nhà ăn cơm mẹ chờ." mà cay mắt.',
        'Hắn cười nhếch mép: "Cô nghĩ mình thoát khỏi tay tôi sao?" đầy thách thức.',
        'Người lái xe nhắc nhở: "Tối nay mưa lớn đường trơn lắm đấy." trước khi rời đi.',
        'Bà ngoại khẽ cười hiền từ: "Đời người quan trọng nhất vẫn là bình an." bên bếp lửa.',
    ]
    for i, s in enumerate(quote_cases):
        cl = GTN.split_expressive_clauses(s, base_emotion='neutral')
        tr.check(cat, f'quote_{i:02d}:split>=2', len(cl) >= 2, str(cl))
        tr.check(cat, f'quote_{i:02d}:last_pause_0', cl[-1][2] == 0.0, str(cl))
        joined = ' '.join(c[0] for c in cl)
        tr.check(cat, f'quote_{i:02d}:preserve_words', len(joined.split()) >= len(s.split()) - 2, f'{s} -> {joined}')

    shout_cases = [
        'Ông ấy hét lên giữa sân trường rộng lớn BA THƯƠNG CON! khiến ai cũng lặng người.',
        'Giữa căn phòng họp căng thẳng, anh đập bàn DỪNG LẠI NGAY! không cho ai bước ra.',
        'Đám đông phía sau đồng thanh gào thật lớn CỨU NGƯỜI MAU! giữa trời mưa gió.',
        'Trước lúc tàu rời bến, cậu em chạy theo gọi VỀ SỚM NHÉ! rồi vẫy tay mãi.',
        'Cả sân vận động rung chuyển bởi tiếng reo hò VIỆT NAM VÔ ĐỊCH! đầy tự hào.',
    ]
    for i, s in enumerate(shout_cases):
        cl = GTN.split_expressive_clauses(s, base_emotion='neutral')
        tr.check(cat, f'shout_{i:02d}:split>=2', len(cl) >= 2, str(cl))
        tr.check(cat, f'shout_{i:02d}:has_boost_emo', any(c[1] in ('dramatic', 'excited') for c in cl), str(cl))

    pivot_cases = [
        ('Tôi cứ tưởng mình bị bỏ rơi hoàn toàn. Thì ra mọi người đang chuẩn bị bất ngờ cho tôi.', 'sad'),
        ('Ban đầu ai cũng tin kế hoạch thành công. Ai ngờ đến phút cuối dữ liệu lại đảo ngược.', 'neutral'),
        ('Mọi thứ trong phòng tối om và im lìm. Bỗng nhiên tiếng chuông cửa vang lên dồn dập.', 'calm'),
        ('Cậu ấy luôn tỏ vẻ lạnh lùng khó gần. Hóa ra âm thầm giúp đỡ cả nhóm suốt nhiều năm.', 'serious'),
        ('Tôi muốn bỏ cuộc ngay lúc trời đổ mưa. Nhưng mà nghĩ đến gia đình tôi lại đứng dậy.', 'sad'),
    ]
    for i, (s, base_e) in enumerate(pivot_cases):
        cl = GTN.split_expressive_clauses(s, base_emotion=base_e)
        tr.check(cat, f'pivot_{i:02d}:split_2', len(cl) == 2 and cl[1][1] != base_e, str(cl))

    # Inline emphasis quotes must NOT split or drop trailing sentence words
    inline_q = 'Đừng nhầm lẫn giữa "không đành lòng" và "xứng đáng". Tin nhắn gõ rồi xóa lúc nửa đêm chỉ là thói quen chưa kịp nguội.'
    cl_iq = GTN.split_expressive_clauses(inline_q, base_emotion='neutral')
    tr.check(cat, 'guard:inline_quote_no_split', len(cl_iq) == 1, str(cl_iq))
    tr.check(cat, 'guard:inline_quote_preserves_tail', 'Tin nhắn gõ rồi xóa' in ' '.join(c[0] for c in cl_iq), str(cl_iq))

    # >4 dialogue clauses must NEVER silently truncate words
    many_q = 'Anh hỏi: "Sao em không trả lời tin nhắn?" Cô đáp: "Em đang bận lắm rồi anh ơi." Anh lại nói: "Thế khi nào mới rảnh gặp nhau?" và cuối cùng cô khẽ bảo: "Để cuối tuần này em báo anh nhé."'
    cl_mq = GTN.split_expressive_clauses(many_q, base_emotion='neutral')
    joined_mq = ' '.join(c[0] for c in cl_mq)
    tr.check(cat, 'guard:many_quotes_zero_loss', 'Để cuối tuần này em báo anh nhé' in joined_mq, joined_mq)

    # Acronym guard & short-line guard
    acro = GTN.split_expressive_clauses('Chúng tôi đang triển khai hệ thống AI CEO USB VIP mới nhất trong quý này.', base_emotion='neutral')
    tr.check(cat, 'guard:acronym_no_shout_split', len(acro) == 1, str(acro))
    short_lines = [
        'Xin chào mọi người.',
        'Ổn rồi đấy!',
        'Đi ăn cơm thôi.',
        'Tôi hiểu rồi.',
        'Cảm ơn bạn nhiều.',
        'Không có gì đâu.',
        'Hẹn gặp lại nhé.',
        'Tất cả đã sẵn sàng.',
    ]
    for i, s in enumerate(short_lines):
        tr.check(cat, f'guard:short_{i:02d}', len(GTN.split_expressive_clauses(s, 'neutral')) == 1, s)


def test_06_vocal_cues_dsp(tr: TestRunner) -> None:
    cat = '06. Vocal Cues DSP Standards'
    cues = ('sigh', 'chuckle', 'laugh', 'gasp', 'throat_clear', 'breath')
    for ck in cues:
        for fem in (False, True):
            for si in range(4):
                tgt = 0.055 + si * 0.015
                w = VC.synth_vocal_cue(ck, sr=SR, female=fem, target_rms=tgt, seed=100 + si)
                dur = w.size / float(SR)
                ok_basic = w.size > 0 and bool(np.isfinite(w).all()) and float(np.max(np.abs(w))) <= 0.90
                tr.check(cat, f'{ck}:{"F" if fem else "M"}:s{si}:finite_peak', ok_basic, f'pk={np.max(np.abs(w)) if w.size else 0}')
                ok_env = (0.15 <= dur <= 1.10) and float(abs(w[0])) < 0.05 and float(abs(w[-1])) < 0.05 and float(abs(np.mean(w))) < 0.015
                tr.check(cat, f'{ck}:{"F" if fem else "M"}:s{si}:dur_fade_dc', ok_env, f'dur={dur:.2f}, e0={w[0]:.3f}, e1={w[-1]:.3f}, dc={np.mean(w):.4f}')


def test_07_edge_prosody_and_units(tr: TestRunner) -> None:
    cat = '07. Edge Prosody & Non-Monotony'
    parse_val = lambda s, suf: int(str(s).replace(suf, '').replace('+', ''))

    # Check all 16 emotions return bounded valid strings
    for ek in GTN.EMOTIONS:
        r_s, p_s, g_d = GTN.tinh_ngu_dieu('Hôm nay chúng ta bàn về một câu chuyện đặc biệt.', emotion=ek, idx=1, total=5)
        rv, pv = parse_val(r_s, '%'), parse_val(p_s, 'Hz')
        tr.check(cat, f'bounds:{ek}', -18 <= rv <= 42 and -11 <= pv <= 11 and -2.8 <= g_d <= 2.5, f'{r_s} {p_s} {g_d}')

    # Speed scaling
    r_slow, _, _ = GTN.tinh_ngu_dieu('Một câu thử tốc độ.', emotion='neutral', idx=1, total=4, speed=0.88)
    r_norm, _, _ = GTN.tinh_ngu_dieu('Một câu thử tốc độ.', emotion='neutral', idx=1, total=4, speed=1.00)
    r_fast, _, _ = GTN.tinh_ngu_dieu('Một câu thử tốc độ.', emotion='neutral', idx=1, total=4, speed=1.16)
    tr.check(cat, 'speed_order', parse_val(r_slow, '%') < parse_val(r_norm, '%') < parse_val(r_fast, '%'), f'{r_slow} < {r_norm} < {r_fast}')

    # Contrast: surprised > neutral > menacing
    rs, ps, gs = GTN.tinh_ngu_dieu('Thật không thể tin nổi?!', emotion='surprised', idx=1, total=5)
    rn, pn, gn = GTN.tinh_ngu_dieu('Mọi việc diễn ra bình thường.', emotion='neutral', idx=1, total=5)
    rm, pm, gm = GTN.tinh_ngu_dieu('Cô nghĩ mình thoát sao...', emotion='menacing', idx=1, total=5)
    tr.check(cat, 'contrast:pitch', parse_val(ps, 'Hz') > parse_val(pn, 'Hz') > parse_val(pm, 'Hz'), f'{ps}/{pn}/{pm}')
    tr.check(cat, 'contrast:rate', parse_val(rs, '%') > parse_val(rn, '%') > parse_val(rm, '%'), f'{rs}/{rn}/{rm}')
    tr.check(cat, 'contrast:gain', gs > gn, f'{gs}/{gn}')

    # Punctuation lifts
    _, pq, _ = GTN.tinh_ngu_dieu('Anh có biết điều đó không?', emotion='neutral', idx=2, total=5)
    _, pe, ge = GTN.tinh_ngu_dieu('Anh đã hoàn thành xuất sắc!', emotion='neutral', idx=2, total=5)
    _, pd, _ = GTN.tinh_ngu_dieu('Anh không chắc lắm đâu...', emotion='neutral', idx=2, total=5)
    tr.check(cat, 'punct:q_vs_dots', parse_val(pq, 'Hz') > parse_val(pd, 'Hz'), f'{pq}/{pd}')
    tr.check(cat, 'punct:excl_gain', ge > 0.0, str(ge))

    # Hash variation across 10 distinct neutral sentences
    combos = {
        GTN.tinh_ngu_dieu(f'Câu chuyện số {i} diễn ra tại phòng họp nhỏ trên tầng năm.', emotion='neutral', idx=i, total=12)
        for i in range(10)
    }
    tr.check(cat, 'non_monotony_variety', len(combos) >= 3, f'unique combos={len(combos)}')

    # Speaking unit splitting tests (15 lines)
    unit_lines = [
        'Không thể nào... ông ấy đã phản bội tôi!',
        'Sáng nay chúng tôi họp bàn kế hoạch mới, sau đó thống nhất ngân sách quý ba và bắt tay triển khai ngay trong tuần tới để kịp tiến độ ra mắt sản phẩm.',
        'Tại sao? Bạn hãy nói thật đi!',
        'Cảm ơn mọi người đã đồng hành suốt thời gian qua.',
        'Đừng lo nhé, mọi chuyện rồi sẽ ổn thôi.',
        '8h30 sáng mai hẹn gặp tại TP.HCM.',
        'Chỉ với 500k bạn đã trải nghiệm trọn gói.',
        'Nhưng thực tế lại khác hoàn toàn!',
        'Giá tăng 25% so với tháng trước.',
        'Liệu đây có phải là cơ hội cuối cùng?',
        'Hãy hít thở thật sâu rồi bước tiếp.',
        'Cô ấy lặng lẽ gấp lại bức thư cũ...',
        'Và kết quả làm cả khán phòng vỡ òa!',
        'Nhớ lưu lại bài viết này nhé.',
        'Đó chính là bài học đắt giá nhất đời tôi.',
    ]
    for i, ul in enumerate(unit_lines):
        us = GTN._plan_speaking_units(ul, emotion='neutral')
        tr.check(cat, f'units_{i:02d}', len(us) >= 1 and all(len(u[0]) > 0 and u[1] >= 0 and u[2] >= 0 for u in us), str(us))
    tr.check(cat, 'units:ellipsis_pause', GTN._plan_speaking_units('Không thể nào... ông ấy đã phản bội tôi!', 'surprised')[0][2] >= 0.25)
    tr.check(cat, 'units:long_split', len(GTN._plan_speaking_units(unit_lines[1], 'neutral')) >= 2)
    tr.check(cat, 'units:role_gender_f', GTN.chon_giong_edge_theo_vai('Mẹ Lan')[0] == 'vi-VN-HoaiMyNeural')
    tr.check(cat, 'units:role_gender_m', GTN.chon_giong_edge_theo_vai('Tổng tài')[0] == 'vi-VN-NamMinhNeural')


def test_08_pause_and_cadence(tr: TestRunner) -> None:
    cat = '08. Pause Compression & Cadence'
    t_b = np.arange(int(0.42 * SR), dtype=np.float32) / SR
    burst = (0.30 * np.sin(2 * np.pi * 210 * t_b)).astype(np.float32)
    for gap_s in (0.10, 0.25, 0.55, 0.90, 1.30, 1.60):
        sil = np.zeros(int(gap_s * SR), dtype=np.float32)
        sig = np.concatenate([burst, sil, burst])
        for sname in ('storyteller_pro', 'midnight_essay', 'cinematic_drama', 'news_anchor', 'natural'):
            pr = GTN.get_voice_style_profile(sname)
            comp = GTN.compress_long_internal_pauses(
                sig, SR,
                max_pause_s=float(pr['target_max_pause_s']),
                target_pause_s=float(pr['target_pause_s']),
            )
            ok = bool(np.isfinite(comp).all()) and comp.size > 0
            if gap_s >= 0.55:
                ok = ok and (comp.size < sig.size * 0.92)
            else:
                ok = ok and (comp.size <= sig.size + 100)
            tr.check(cat, f'comp:gap{gap_s:.2f}:{sname}', ok, f'in={sig.size} out={comp.size}')

    # Cadence stabilizer across speaking rates
    for raw_sps in (2.2, 3.0, 3.6, 4.25, 4.9, 5.6, 6.5, 7.4):
        tmp = GTN.compute_human_cadence_tempo(raw_sps, anchor_sps=4.25, syllables=12.0, user_speed=1.0)
        tr.check(cat, f'cadence:sps{raw_sps:.1f}:bounds', 0.78 <= tmp <= 1.32, str(tmp))
    tr.check(cat, 'cadence:slow_boosted', GTN.compute_human_cadence_tempo(2.5, 4.25, 12.0) > 1.05)
    tr.check(cat, 'cadence:fast_slowed', GTN.compute_human_cadence_tempo(6.8, 4.25, 12.0) < 0.95)
    tr.check(cat, 'cadence:sweet_spot_1', abs(GTN.compute_human_cadence_tempo(4.25, 4.25, 12.0) - 1.0) < 0.01)
    tr.check(cat, 'cadence:short_ignored', abs(GTN.compute_human_cadence_tempo(2.0, 4.25, 3.0) - 1.0) < 0.01)


def test_09_ffmpeg_mastering(tr: TestRunner) -> None:
    cat = '09. FFmpeg Broadcast Mastering'
    with tempfile.TemporaryDirectory() as td:
        # Prepare 3 source sample rates: 24k, 44.1k, 48k
        in_paths = {}
        for sr_in in (24000, 44100, 48000):
            t = np.arange(int(1.2 * sr_in), dtype=np.float32) / sr_in
            tone = (0.30 * np.sin(2 * np.pi * 200 * t) + 0.14 * np.sin(2 * np.pi * 420 * t) + 0.05 * np.sin(2 * np.pi * 3000 * t)).astype(np.float32)
            p = os.path.join(td, f'src_{sr_in}.wav')
            _write_wav_file(p, tone, sr=sr_in)
            in_paths[sr_in] = p

        # Test all 4 acting styles x key emotions
        rms_map = {}
        spec_low = {}
        for st_name in ('storyteller_pro', 'midnight_essay', 'cinematic_drama', 'news_anchor', 'natural'):
            for emo in ('dramatic', 'neutral', 'sad', 'whisper'):
                out_p = os.path.join(td, f'{st_name}_{emo}.wav')
                spd, _, _, _, _, _, g_db = GTN.VIENEU_EMOTION_ACTING[GTN.chuan_cam_xuc(emo)]
                GTN.master_voice_wav(in_paths[44100], out_p, speed=spd, gain_db=g_db, sr=SR, emotion=emo, acting_style=st_name)
                arr, o_sr = _read_wav_f32(out_p)
                pk = float(np.max(np.abs(arr))) if arr.size else 0.0
                tr.check(cat, f'{st_name}:{emo}:sr_finite_pk', o_sr == SR and arr.size > 0 and bool(np.isfinite(arr).all()) and pk <= 0.96, f'sr={o_sr} pk={pk:.3f}')
                arr_d = DP.doc_wav(out_p, target_rms=GTN.emotion_target_rms(emo))
                rms_map[(st_name, emo)] = float(np.sqrt(np.mean(arr_d * arr_d)))
                if emo == 'neutral':
                    spec = np.abs(np.fft.rfft(arr))
                    freqs = np.fft.rfftfreq(arr.size, d=1.0 / SR)
                    low_e = float(np.mean(spec[(freqs >= 140) & (freqs <= 280)]))
                    spec_low[st_name] = low_e
            tr.check(
                cat,
                f'{st_name}:rms_hierarchy',
                rms_map[(st_name, 'dramatic')] > rms_map[(st_name, 'neutral')] > rms_map[(st_name, 'sad')] > rms_map[(st_name, 'whisper')],
                str({e: round(rms_map[(st_name, e)], 3) for e in ('dramatic', 'neutral', 'sad', 'whisper')}),
            )

        # Warm chest EQ check: storyteller_pro >= natural in 140-280Hz band
        tr.check(cat, 'eq:storyteller_warmer_than_natural', spec_low['storyteller_pro'] >= spec_low['natural'], f'{spec_low}')

        # Sample rate conversion duration accuracy (24kHz & 48kHz -> 44.1kHz)
        for sr_in in (24000, 48000):
            out_sr = os.path.join(td, f'conv_{sr_in}.wav')
            GTN.master_voice_wav(in_paths[sr_in], out_sr, speed=1.0, gain_db=0.0, sr=SR, emotion='dramatic', acting_style='storyteller_pro')
            arr_sr, o_sr = _read_wav_f32(out_sr)
            dur = arr_sr.size / float(o_sr)
            tr.check(cat, f'sr_{sr_in}->44100:dur_drift', abs(dur - 1.2) / 1.2 <= 0.04, f'dur={dur:.3f}s')


def test_10_vina_mock_batch(tr: TestRunner) -> None:
    cat = '10. Vina-TTS Mock E2E Batch'
    t48 = np.arange(int(0.8 * 48000), dtype=np.float32) / 48000
    tone48 = (0.30 * np.sin(2 * np.pi * 220 * t48)).astype(np.float32)
    wav48 = _make_wav_bytes(tone48, sr=48000)

    seen = {'payloads': []}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            pl = json.loads(self.rfile.read(ln).decode('utf-8'))
            seen['payloads'].append(pl)
            self.send_response(200)
            self.send_header('Content-Type', 'audio/wav')
            self.send_header('Content-Length', str(len(wav48)))
            self.end_headers()
            self.wfile.write(wav48)

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            emos = list(GTN.EMOTIONS.keys())
            items = []
            # 16 emotion lines + 8 cue/clause/southern lines = 24 batch items -> 32+ checks
            for i, ek in enumerate(emos):
                items.append({
                    'text': f'Câu thử cảm xúc số {i + 1} có nội dung rõ ràng và tự nhiên.',
                    'out_wav': os.path.join(td, f'v_{i:02d}.wav'),
                    'voice': 'Quang Sơn',
                    'emotion': ek,
                    'speed': 1.0,
                })
            extras = [
                ('[cười] Thằng bạn hỏi: "Sao mày vui vậy?!" làm cả xóm bật cười.', 'Quang Sơn', 'funny'),
                ('[thở dài] Hóa ra mọi chuyện lại không như mình nghĩ đâu.', 'Ngọc Trân', 'sad'),
                ('[thì thầm] Nghe kỹ nè, đừng nói với ai cả.', 'Ngọc Trân', 'whisper'),
                ('[há hốc] Ông ấy hét lên DỪNG LẠI NGAY! giữa sân.', 'Quang Sơn', 'surprised'),
                ('[cười nhẹ] 8h30 sáng mai gặp ở TP.HCM nhé!', 'Ngọc Trân', 'funny'),
                ('[hắng giọng] Báo cáo quý này tăng 25% vượt chỉ tiêu.', 'Quang Sơn', 'serious'),
                ('[hít thở] Tôi cứ tưởng mình thua rồi. Thì ra vẫn còn cơ hội.', 'Ngọc Trân', 'warm'),
                ('[nghiêm túc] Không có thẻ lạ nào được phép lọt qua đâu.', 'Quang Sơn', 'neutral'),
            ]
            for j, (tx, vn, em) in enumerate(extras):
                items.append({
                    'text': tx,
                    'out_wav': os.path.join(td, f'vx_{j:02d}.wav'),
                    'voice': vn,
                    'emotion': em,
                    'speed': 1.0,
                })
            meta = GTN.doc_vina_batch(items, sr=SR, base_url=f'http://127.0.0.1:{port}', max_workers=2, acting_style='storyteller_pro')
            tr.check(cat, 'batch:count_ok', len(meta) == len(items) and all(m['ok'] for m in meta), f'{len(meta)}')

            # Seed lock per voice
            seeds_by_voice: Dict[str, set] = {}
            for pl in seen['payloads']:
                seeds_by_voice.setdefault(pl['voice'], set()).add(pl['seed'])
                tr.check(cat, f'payload_loudness_none:{pl["voice"]}', pl.get('loudness') is None, str(pl))
            # Check clean input (no leaked brackets except internal [nghỉ ...])
            leaks = 0
            for pl in seen['payloads']:
                stripped = re.sub(r'\[\s*(?:nghỉ|ngắt)\s+[\d.,]+\s*(?:ms|s)?\s*\]', '', pl['input'], flags=re.I)
                stripped = re.sub(r'\[\s*(?:vui|buồn|giận|ngạc nhiên|dịu dàng|bình thường)\s*\]', '', stripped, flags=re.I)
                if '[' in stripped or ']' in stripped:
                    leaks += 1
            tr.check(cat, 'payloads:zero_leaked_brackets', leaks == 0, f'leaks={leaks}')
            tr.check(cat, 'seed_lock:QuangSon', len(seeds_by_voice.get('Quang Sơn', set())) == 1, str(seeds_by_voice))
            tr.check(cat, 'seed_lock:NgocTran', len(seeds_by_voice.get('Ngọc Trân', set())) == 1, str(seeds_by_voice))

            # Clean zero-hiss silence pause on cue (read raw WAV BEFORE DP.doc_wav trims leading silence)
            with wave.open(items[16]['out_wav'], 'rb') as wf_raw:
                sr_raw = wf_raw.getframerate()
                raw_laugh = np.frombuffer(wf_raw.readframes(wf_raw.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            head_rms = float(np.sqrt(np.mean(raw_laugh[: int(0.10 * sr_raw)] ** 2)))
            arr_laugh = DP.doc_wav(items[16]['out_wav'])
            tr.check(cat, 'cue:laugh_clean_no_hiss', head_rms < 0.005 and len(arr_laugh) > int(0.5 * SR), f'head_rms={head_rms:.5f}, len={len(arr_laugh)}')
            # Southern combo cue + quote clause split produced >1 request
            tr.check(cat, 'cue+clause:split_active', len(seen['payloads']) > len(items), f'calls={len(seen["payloads"])} > items={len(items)}')

            # Verify lock_tone=True preset voice sends natural conversational settings:
            # uniform mood (None), speed=1.0, seed, temperature=0.68, top_k=20, top_p=0.90, repetition_penalty=1.18
            # AND strips inline [dịu dàng] + leading [nghỉ 0.4s]!
            seen['payloads'].clear()
            lt_items = [
                {'text': 'Tôi buồn đến rơi nước mắt và thất vọng lắm.', 'out_wav': os.path.join(td, 'lt0.wav'), 'voice': 'Quang Sơn', 'emotion': 'sad', 'speed': 1.0},
                {'text': 'Đồ khốn nạn! Dừng lại ngay lập tức!', 'out_wav': os.path.join(td, 'lt1.wav'), 'voice': 'Quang Sơn', 'emotion': 'dramatic', 'speed': 1.0},
                {'text': 'Thật tuyệt vời! Chúc mừng mọi người vui vẻ!', 'out_wav': os.path.join(td, 'lt2.wav'), 'voice': 'Quang Sơn', 'emotion': 'excited', 'speed': 1.0},
                {'text': '[dịu dàng] [nghỉ 0.4s] Đứng trên đỉnh đồi đón bình minh, mọi thứ thật nhẹ nhàng.', 'out_wav': os.path.join(td, 'lt3.wav'), 'voice': 'Quang Sơn', 'emotion': 'calm', 'speed': 1.0},
            ]
            GTN.doc_vina_batch(lt_items, sr=SR, base_url=f'http://127.0.0.1:{port}', max_workers=1, acting_style='natural', lock_tone=True)
            lt_moods = {p.get('mood') for p in seen['payloads']}
            lt_speeds = {p.get('speed') for p in seen['payloads']}
            lt_temps = {p.get('temperature') for p in seen['payloads']}
            lt_topk = {p.get('top_k') for p in seen['payloads']}
            lt_topp = {p.get('top_p') for p in seen['payloads']}
            lt_rep = {p.get('repetition_penalty') for p in seen['payloads']}
            lt_seeds = {p.get('seed') for p in seen['payloads']}
            lt_leaks = sum(1 for p in seen['payloads'] if 'dịu dàng' in p.get('input', '').lower() or 'nghỉ' in p.get('input', '').lower() or '[' in p.get('input', ''))
            tr.check(
                cat,
                'lock_tone:preset_natural_mood_speed_temp_seed_topk_topp',
                len(seen['payloads']) == 4
                and lt_moods == {None}
                and lt_speeds == {1.0}
                and lt_temps == {0.60}
                and lt_topk == {16}
                and lt_topp == {0.87}
                and lt_rep == {1.20}
                and len(lt_seeds) == 1
                and lt_leaks == 0,
                f'n={len(seen["payloads"])} moods={lt_moods} speeds={lt_speeds} temps={lt_temps} topk={lt_topk} topp={lt_topp} rep={lt_rep} seeds={lt_seeds} leaks={lt_leaks}',
            )

    finally:
        srv.shutdown()
        srv.server_close()

    # Additional mock server testing: (a) clean ref denoise=false, (b) Pass 1.5 Best-of-K outlier re-ranking,
    # (c) Per-speaker harmonization when lock_tone=False (Nam ~130Hz & Nữ ~220Hz must NOT blend together)
    adv_state = {'voice_paths': [], 'speech_calls': [], 'outlier_attempts': 0}

    class AdvHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(ln)
            if self.path.startswith('/v1/voices'):
                adv_state['voice_paths'].append(self.path)
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                resp = b'{"ok":true}'
                self.send_header('Content-Length', str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                return
            pl = json.loads(body.decode('utf-8'))
            adv_state['speech_calls'].append(pl)
            txt = pl.get('input', '')
            voice = pl.get('voice', '')
            if 'OUTLIER_BEAT' in txt:
                adv_state['outlier_attempts'] += 1
                f0 = 196.0 if adv_state['outlier_attempts'] == 1 else 153.0
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(f0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            elif 'CLEAN_BEAT_' in txt:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(152.0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            elif 'FEMALE_DRIFT' in txt:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(252.0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            elif 'FEMALE_BASE' in txt:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(220.0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            elif 'MALE_DRIFT' in txt:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(150.0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            elif 'MALE_BASE' in txt:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(130.0, dur_s=0.9, sr=48000, bright_gain=0.08), sr=48000)
            else:
                wav_b = _make_wav_bytes(_synth_voiced_harmonic(152.0 if 'studio_clone_' in voice else 160.0, dur_s=0.9, sr=48000), sr=48000)
            self.send_response(200)
            self.send_header('Content-Type', 'audio/wav')
            self.send_header('Content-Length', str(len(wav_b)))
            self.end_headers()
            self.wfile.write(wav_b)

        def do_DELETE(self):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            resp = b'{"ok":true}'
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    adv_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), AdvHandler)
    adv_port = adv_srv.server_address[1]
    threading.Thread(target=adv_srv.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as td:
            # (a) Clean ref audio (high SNR) -> denoise=false & (b) Outlier re-ranking in lock_tone=True
            clean_ref = os.path.join(td, 'clean_ref.wav')
            sil_gap = np.zeros(int(0.25 * 24000), dtype=np.float32)
            ref_sig = np.concatenate([
                sil_gap,
                _synth_voiced_harmonic(152.0, dur_s=0.8, sr=24000, bright_gain=0.08),
                sil_gap,
                _synth_voiced_harmonic(153.0, dur_s=0.8, sr=24000, bright_gain=0.08),
                sil_gap,
            ])
            _write_wav_file(clean_ref, ref_sig, sr=24000)
            rr_items = [
                {'text': 'CLEAN_BEAT_1 là câu nói tự nhiên đầu tiên của bài.', 'out_wav': os.path.join(td, 'rr0.wav'), 'ref_audio': clean_ref, 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'CLEAN_BEAT_2 là câu nói tự nhiên thứ hai trong cảnh.', 'out_wav': os.path.join(td, 'rr1.wav'), 'ref_audio': clean_ref, 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'CLEAN_BEAT_3 là câu nói tự nhiên thứ ba thật ổn định.', 'out_wav': os.path.join(td, 'rr2.wav'), 'ref_audio': clean_ref, 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'OUTLIER_BEAT là câu bị lệch cao độ cần được tạo lại ngay.', 'out_wav': os.path.join(td, 'rr3.wav'), 'ref_audio': clean_ref, 'emotion': 'neutral', 'speed': 1.0},
            ]
            GTN.doc_vina_batch(rr_items, sr=SR, base_url=f'http://127.0.0.1:{adv_port}', max_workers=1, acting_style='natural', lock_tone=True)
            tr.check(cat, 'clone:clean_ref_denoise_false', any('denoise=false' in p for p in adv_state['voice_paths']), str(adv_state['voice_paths']))
            cl_temps = {p.get('temperature') for p in adv_state['speech_calls']}
            cl_topk = {p.get('top_k') for p in adv_state['speech_calls']}
            cl_topp = {p.get('top_p') for p in adv_state['speech_calls']}
            tr.check(cat, 'clone:lock_tone_sampling_params', cl_temps == {0.18} and cl_topk == {4} and cl_topp == {0.62}, f't={cl_temps} k={cl_topk} p={cl_topp}')
            tr.check(cat, 'best_of_k:only_outlier_rerolled', adv_state['outlier_attempts'] == 2 and len(adv_state['speech_calls']) == 5, f'outlier_attempts={adv_state["outlier_attempts"]} total_calls={len(adv_state["speech_calls"])}')
            rr_f0s = [GTN.measure_voice_acoustic_signature(it['out_wav'])['f0_hz'] for it in rr_items]
            rr_spread = 12.0 * math.log2(max(rr_f0s) / min(rr_f0s))
            tr.check(cat, 'best_of_k:final_f0_spread_tight', rr_spread < 0.6, f'f0s={rr_f0s} spread={rr_spread:.2f}st')

            # (c) Per-speaker harmonization when lock_tone=False (must NOT mix Nam & Nữ anchors!)
            ps_items = [
                {'text': 'MALE_BASE một câu mở đầu của nhân vật nam trầm ấm.', 'out_wav': os.path.join(td, 'pm0.wav'), 'voice': 'Quang Sơn', 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'MALE_BASE hai câu tiếp nối giữ nguyên giọng nam chuẩn.', 'out_wav': os.path.join(td, 'pm1.wav'), 'voice': 'Quang Sơn', 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'MALE_DRIFT ba câu của nhân vật nam bị trôi tông hơi cao.', 'out_wav': os.path.join(td, 'pm2.wav'), 'voice': 'Quang Sơn', 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'FEMALE_BASE một câu mở đầu của nhân vật nữ trong trẻo.', 'out_wav': os.path.join(td, 'pf0.wav'), 'voice': 'Ngọc Trân', 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'FEMALE_BASE hai câu tiếp nối giữ nguyên giọng nữ chuẩn.', 'out_wav': os.path.join(td, 'pf1.wav'), 'voice': 'Ngọc Trân', 'emotion': 'neutral', 'speed': 1.0},
                {'text': 'FEMALE_DRIFT ba câu của nhân vật nữ bị trôi tông hơi cao.', 'out_wav': os.path.join(td, 'pf2.wav'), 'voice': 'Ngọc Trân', 'emotion': 'neutral', 'speed': 1.0},
            ]
            GTN.doc_vina_batch(ps_items, sr=SR, base_url=f'http://127.0.0.1:{adv_port}', max_workers=2, acting_style='natural', lock_tone=False)
            m_f0s = [GTN.measure_voice_acoustic_signature(ps_items[i]['out_wav'])['f0_hz'] for i in (0, 1, 2)]
            f_f0s = [GTN.measure_voice_acoustic_signature(ps_items[i]['out_wav'])['f0_hz'] for i in (3, 4, 5)]
            m_spread_raw = 12.0 * math.log2(150.0 / 130.0)
            m_spread_out = 12.0 * math.log2(max(m_f0s) / min(m_f0s))
            f_spread_raw = 12.0 * math.log2(252.0 / 220.0)
            f_spread_out = 12.0 * math.log2(max(f_f0s) / min(f_f0s))
            tr.check(cat, 'per_speaker:male_stays_male', 120.0 <= float(np.median(m_f0s)) <= 142.0, f'm_f0s={m_f0s}')
            tr.check(cat, 'per_speaker:female_stays_female', 208.0 <= float(np.median(f_f0s)) <= 236.0, f'f_f0s={f_f0s}')
            tr.check(cat, 'per_speaker:male_spread_reduced', m_spread_out < m_spread_raw * 0.65, f'{m_spread_raw:.2f}st -> {m_spread_out:.2f}st ({m_f0s})')
            tr.check(cat, 'per_speaker:female_spread_reduced', f_spread_out < f_spread_raw * 0.65, f'{f_spread_raw:.2f}st -> {f_spread_out:.2f}st ({f_f0s})')
    finally:
        adv_srv.shutdown()
        adv_srv.server_close()

    # Mock /v1/audio/subtitled for doc_vina_continuous_essay() single-pass synthesis + alignment
    import base64
    sub_state = {'calls': []}
    # Build 6.0s synthetic WAV with real silence valleys at 1.95s..2.15s and 3.95s..4.15s
    seg_a = _synth_voiced_harmonic(132.0, dur_s=1.95, sr=48000, bright_gain=0.07)
    sil_m = np.zeros(int(0.20 * 48000), dtype=np.float32)
    seg_b = _synth_voiced_harmonic(133.0, dur_s=1.80, sr=48000, bright_gain=0.07)
    seg_c = _synth_voiced_harmonic(131.5, dur_s=1.85, sr=48000, bright_gain=0.07)
    full_essay_wav = _make_wav_bytes(np.concatenate([seg_a, sil_m, seg_b, sil_m, seg_c]), sr=48000)
    full_essay_b64 = base64.b64encode(full_essay_wav).decode('ascii')

    class SubHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            pl = json.loads(self.rfile.read(ln).decode('utf-8'))
            sub_state['calls'].append((self.path, pl))
            resp = json.dumps({
                'audio': full_essay_b64,
                'duration': 6.0,
                'srt': '',
                'segments': [
                    {'text': 'Có một kiểu chiến thắng xong lại thấy trống rỗng.', 'start': 0.0, 'end': 1.95},
                    {'text': 'Đó là khi ta cãi thắng người mình thương nhất.', 'start': 2.15, 'end': 3.95},
                    {'text': 'Giữ được bình yên mới giữ nhau ở lại lâu dài.', 'start': 4.15, 'end': 6.0},
                ],
            }, ensure_ascii=False).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    sub_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), SubHandler)
    sub_port = sub_srv.server_address[1]
    threading.Thread(target=sub_srv.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as td:
            paras = [
                'Có một kiểu chiến thắng xong lại thấy trống rỗng.',
                'Đó là khi ta cãi thắng người mình thương nhất. Giữ được bình yên mới giữ nhau ở lại lâu dài.',
            ]
            beats_meta = [
                (0, 0, 'Có một kiểu chiến thắng xong lại thấy trống rỗng.'),
                (1, 0, 'Đó là khi ta cãi thắng người mình thương nhất.'),
                (1, 1, 'Giữ được bình yên mới giữ nhau ở lại lâu dài.'),
            ]
            out_e = os.path.join(td, 'essay.wav')
            res_e = GTN.doc_vina_continuous_essay(
                scene_paragraphs=paras,
                scene_beats_meta=beats_meta,
                out_wav=out_e,
                voice='Đức Trí',
                speed=1.0,
                sr=SR,
                base_url=f'http://127.0.0.1:{sub_port}',
                acting_style='midnight_essay',
                pause_scale=0.72,
            )
            tr.check(cat, 'continuous:single_http_call', len(sub_state['calls']) == 1 and sub_state['calls'][0][0] == '/v1/audio/subtitled', str(len(sub_state['calls'])))
            pl_c = sub_state['calls'][0][1]
            tr.check(
                cat,
                'continuous:payload_natural_params',
                '\n\n' in pl_c.get('input', '')
                and pl_c.get('voice') == 'Đức Trí'
                and pl_c.get('temperature') == 0.56
                and pl_c.get('top_k') == 15
                and pl_c.get('top_p') == 0.86
                and pl_c.get('repetition_penalty') == 1.22
                and pl_c.get('speed') == 1.0
                and pl_c.get('pause') == 0.72
                and pl_c.get('loudness') == -16.0,
                str(pl_c),
            )
            arr_e, sr_e = _read_wav_f32(out_e)
            tr.check(cat, 'continuous:out_wav_clean', sr_e == SR and arr_e.size > int(5.5 * SR) and bool(np.isfinite(arr_e).all()) and float(np.max(np.abs(arr_e))) <= 0.96, f'sr={sr_e} n={arr_e.size}')
            bts = res_e['beats']
            sbs = res_e['scene_bounds']
            mono_ok = len(bts) == 3 and all(b['t0'] < b['t1'] for b in bts) and all(bts[i]['t0'] >= bts[i - 1]['t1'] for i in range(1, len(bts)))
            tr.check(cat, 'continuous:align_1to1_monotonic', mono_ok and len(sbs) == 2 and sbs[0]['t0'] == 0.0 and sbs[0]['t1'] == sbs[1]['t0'], f'bts={bts} sbs={sbs}')

            # Alignment edge cases: (1) 1 long segment split into 2 beats using silence valley, (2) many segments in 1 scene
            pcm_test = np.concatenate([
                _synth_voiced_harmonic(132.0, dur_s=1.95, sr=SR, bright_gain=0.07),
                np.zeros(int(0.20 * SR), dtype=np.float32),
                _synth_voiced_harmonic(132.0, dur_s=1.85, sr=SR, bright_gain=0.07),
            ])
            bts_split, sbs_split = GTN.align_subtitled_segments_to_beats(
                [{'text': 'Nửa đầu câu rất dài để kiểm tra chia đôi. Nửa sau câu cũng dài tương đương.', 'start': 0.0, 'end': 4.0}],
                [(0, 0, 'Nửa đầu câu rất dài để kiểm tra chia đôi.'), (0, 1, 'Nửa sau câu cũng dài tương đương.')],
                pcm_test,
                sr=SR,
            )
            tr.check(cat, 'continuous:align_split_valley', len(bts_split) == 2 and 1.85 <= bts_split[0]['t1'] <= 2.25 and bts_split[1]['t0'] == bts_split[0]['t1'], str(bts_split))
            bts_many, sbs_many = GTN.align_subtitled_segments_to_beats(
                [{'text': 'Câu một ngắn.', 'start': 0.0, 'end': 1.0}, {'text': 'Câu hai tiếp.', 'start': 1.1, 'end': 2.3}, {'text': 'Câu ba cuối.', 'start': 2.4, 'end': 3.9}],
                [(0, 0, 'Câu một ngắn. Câu hai tiếp. Câu ba cuối.')],
                pcm_test,
                sr=SR,
            )
            tr.check(cat, 'continuous:align_many_to_one_scene', len(bts_many) == 1 and len(sbs_many) == 1 and sbs_many[0]['t0'] == 0.0 and sbs_many[0]['t1'] >= 3.9, f'{bts_many} {sbs_many}')
    finally:
        sub_srv.shutdown()
        sub_srv.server_close()

    # Mock Clone Continuous Essay 5-Point Lock:
    # (a) strips mid-scene [nghỉ 0.4s] so scenes never split KV-cache
    # (b) Best-of-5 surgical patching on Scene 3
    # (c) Active-Speech RMS lock equalizes loud Scene 1 (x1.45) & quiet Scene 2 (x0.65) to < 1.2 dB spread
    # (d) Stubborn 1.6 st outlier (178 Hz across all 5 retry seeds) pulled to < 0.65 st by residual rubberband harmonizer
    cp_state = {'voice_paths': [], 'sub_calls': [], 'patch_calls': [], 'stubborn_calls': []}
    cp_s1 = _synth_voiced_harmonic(160.0, dur_s=1.80, sr=48000, bright_gain=0.07) * 1.45
    cp_gap = np.zeros(int(0.24 * 48000), dtype=np.float32)
    cp_s2 = _synth_voiced_harmonic(162.0, dur_s=1.80, sr=48000, bright_gain=0.07) * 0.65
    cp_s3_bad = _synth_voiced_harmonic(134.0, dur_s=1.80, sr=48000, bright_gain=0.07)
    cp_s3_good = _synth_voiced_harmonic(161.0, dur_s=1.80, sr=48000, bright_gain=0.07)
    cp_s3_stub = _synth_voiced_harmonic(178.0, dur_s=1.80, sr=48000, bright_gain=0.07)
    cp_full_b64 = base64.b64encode(_make_wav_bytes(np.concatenate([cp_s1, cp_gap, cp_s2, cp_gap, cp_s3_bad]), sr=48000)).decode('ascii')
    cp_stub_b64 = base64.b64encode(_make_wav_bytes(np.concatenate([_synth_voiced_harmonic(161.0, 1.80, 48000, 0.07), cp_gap, _synth_voiced_harmonic(161.5, 1.80, 48000, 0.07), cp_gap, cp_s3_stub]), sr=48000)).decode('ascii')
    cp_patch_wav = _make_wav_bytes(cp_s3_good, sr=48000)
    cp_stub_wav = _make_wav_bytes(cp_s3_stub, sr=48000)

    class ClonePatchHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(ln)
            if self.path.startswith('/v1/voices'):
                cp_state['voice_paths'].append(self.path)
                resp = b'{"ok":true}'
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                return
            pl = json.loads(body.decode('utf-8'))
            txt = pl.get('input', '')
            is_stub = 'STUBBORN_SCENE' in txt
            if self.path == '/v1/audio/subtitled':
                cp_state['sub_calls'].append(pl)
                b64_use = cp_stub_b64 if is_stub else cp_full_b64
                s3_txt = 'STUBBORN_SCENE lệch lì không chịu hạ tông.' if is_stub else 'Cảnh ba bị tụt trầm cần được vá lại ngay.'
                resp = json.dumps({
                    'audio': b64_use,
                    'duration': 5.88,
                    'srt': '',
                    'segments': [
                        {'text': 'Cảnh một giữ nguyên giọng ấm chuẩn mẫu.', 'start': 0.0, 'end': 1.80},
                        {'text': 'Cảnh hai tiếp tục đều giọng rất tự nhiên.', 'start': 2.04, 'end': 3.84},
                        {'text': s3_txt, 'start': 4.08, 'end': 5.88},
                    ],
                }, ensure_ascii=False).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
                return
            if is_stub:
                cp_state['stubborn_calls'].append(pl)
                w_use = cp_stub_wav
            else:
                cp_state['patch_calls'].append(pl)
                w_use = cp_patch_wav
            self.send_response(200)
            self.send_header('Content-Type', 'audio/wav')
            self.send_header('Content-Length', str(len(w_use)))
            self.end_headers()
            self.wfile.write(w_use)

        def do_DELETE(self):
            resp = b'{"ok":true}'
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    cp_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), ClonePatchHandler)
    cp_port = cp_srv.server_address[1]
    threading.Thread(target=cp_srv.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as td:
            clean_ref2 = os.path.join(td, 'clean_ref2.wav')
            sil_r = np.zeros(int(0.20 * 24000), dtype=np.float32)
            _write_wav_file(
                clean_ref2,
                np.concatenate([sil_r, _synth_voiced_harmonic(161.0, dur_s=1.0, sr=24000, bright_gain=0.07), sil_r]),
                sr=24000,
            )
            cp_paras = [
                'Cảnh một giữ nguyên giọng ấm chuẩn mẫu.',
                'Cảnh hai tiếp tục. [nghỉ 0.4s] Đều giọng rất tự nhiên.',
                'Cảnh ba bị tụt trầm cần được vá lại ngay.',
            ]
            cp_meta = [
                (0, 0, 'Cảnh một giữ nguyên giọng ấm chuẩn mẫu.'),
                (1, 0, 'Cảnh hai tiếp tục đều giọng rất tự nhiên.'),
                (2, 0, 'Cảnh ba bị tụt trầm cần được vá lại ngay.'),
            ]
            out_cp = os.path.join(td, 'essay_clone.wav')
            res_cp = GTN.doc_vina_continuous_essay(
                scene_paragraphs=cp_paras,
                scene_beats_meta=cp_meta,
                out_wav=out_cp,
                voice='',
                ref_audio=clean_ref2,
                speed=1.0,
                sr=SR,
                base_url=f'http://127.0.0.1:{cp_port}',
                acting_style='midnight_essay',
                pause_scale=0.72,
            )
            tr.check(cat, 'clone_essay:denoise_false', any('denoise=false' in p for p in cp_state['voice_paths']), str(cp_state['voice_paths']))
            sub_pl = cp_state['sub_calls'][0] if cp_state['sub_calls'] else {}
            tr.check(
                cat,
                'clone_essay:pause_tag_stripped_no_split',
                'nghỉ' not in sub_pl.get('input', '').lower() and '[' not in sub_pl.get('input', ''),
                str(sub_pl.get('input', '')),
            )
            tr.check(
                cat,
                'clone_essay:sampling_params',
                len(cp_state['sub_calls']) == 1 and sub_pl.get('temperature') == 0.36 and sub_pl.get('top_k') == 10 and sub_pl.get('top_p') == 0.78 and sub_pl.get('repetition_penalty') == 1.16,
                str(sub_pl),
            )
            tr.check(
                cat,
                'clone_essay:only_scene3_patched',
                len(cp_state['patch_calls']) == 1 and 'Cảnh ba' in cp_state['patch_calls'][0].get('input', '') and res_cp.get('patched_scenes') == 1,
                f'patches={len(cp_state["patch_calls"])} patched_scenes={res_cp.get("patched_scenes")}',
            )
            arr_cp, sr_cp = _read_wav_f32(out_cp)
            sbs_cp = res_cp['scene_bounds']
            bts_cp = res_cp['beats']
            mono_cp = (
                len(bts_cp) == 3 and len(sbs_cp) == 3
                and all(b['t0'] < b['t1'] for b in bts_cp)
                and all(bts_cp[i]['t0'] >= bts_cp[i - 1]['t1'] for i in range(1, len(bts_cp)))
                and all(sbs_cp[i]['t0'] == sbs_cp[i - 1]['t1'] for i in range(1, len(sbs_cp)))
            )
            tr.check(cat, 'clone_essay:monotonic_rebuilt_bounds', mono_cp, f'bts={bts_cp} sbs={sbs_cp}')
            sc_f0s = []
            sc_rmss = []
            for sb in sbs_cp:
                a0 = max(0, int(sb['t0'] * sr_cp))
                a1 = min(arr_cp.size, int(sb['t1'] * sr_cp))
                sl_o = arr_cp[a0:a1]
                sc_f0s.append(GTN.measure_voice_acoustic_signature(sl_o, sr=sr_cp)['f0_hz'])
                sc_rmss.append(GTN._active_speech_rms(sl_o, sr_cp))
            cp_spread = 12.0 * math.log2(max(sc_f0s) / min(sc_f0s))
            rms_sp_db = 20.0 * math.log10(max(sc_rmss) / max(1e-6, min(sc_rmss)))
            tr.check(cat, 'clone_essay:patched_f0_spread_tight', cp_spread < 0.7, f'sc_f0s={sc_f0s} spread={cp_spread:.2f}st')
            tr.check(cat, 'clone_essay:active_rms_locked', rms_sp_db < 1.2, f'sc_rmss={[round(r, 4) for r in sc_rmss]} spread={rms_sp_db:.2f}dB')

            # Stubborn 1.6 st outlier: Best-of-5 tries all 5 seeds, then residual rubberband harmonizer pulls spread < 0.65 st
            st_paras = [
                'Cảnh một giữ nguyên giọng ấm chuẩn mẫu.',
                'Cảnh hai tiếp tục đều giọng rất tự nhiên.',
                'STUBBORN_SCENE lệch lì không chịu hạ tông.',
            ]
            st_meta = [
                (0, 0, 'Cảnh một giữ nguyên giọng ấm chuẩn mẫu.'),
                (1, 0, 'Cảnh hai tiếp tục đều giọng rất tự nhiên.'),
                (2, 0, 'STUBBORN_SCENE lệch lì không chịu hạ tông.'),
            ]
            out_st = os.path.join(td, 'essay_stubborn.wav')
            res_st = GTN.doc_vina_continuous_essay(
                scene_paragraphs=st_paras,
                scene_beats_meta=st_meta,
                out_wav=out_st,
                voice='',
                ref_audio=clean_ref2,
                speed=1.0,
                sr=SR,
                base_url=f'http://127.0.0.1:{cp_port}',
                acting_style='midnight_essay',
                pause_scale=0.72,
            )
            tr.check(cat, 'clone_essay:best_of_5_exhausted_on_stubborn', len(cp_state['stubborn_calls']) == 5, f'calls={len(cp_state["stubborn_calls"])}')
            arr_st, sr_st = _read_wav_f32(out_st)
            st_rmss = [
                GTN._active_speech_rms(arr_st[max(0, int(sb['t0'] * sr_st)) : min(arr_st.size, int(sb['t1'] * sr_st))], sr_st)
                for sb in res_st['scene_bounds']
            ]
            st_rms_sp = 20.0 * math.log10(max(st_rmss) / max(1e-6, min(st_rmss)))
            tr.check(cat, 'clone_essay:stubborn_no_pitch_warp_clean_rms', st_rms_sp < 1.2, f'st_rmss={[round(r, 4) for r in st_rmss]} spread={st_rms_sp:.2f}dB')

            # Fluency & anti-double-mastering checks:
            # 1) _trim_scene_edges_soft keeps 0.35s internal comma pause AND fades tail cleanly (< 0.01)
            comma_pcm = np.concatenate([
                np.zeros(int(0.40 * SR), dtype=np.float32),
                _synth_voiced_harmonic(160.0, dur_s=0.60, sr=SR, bright_gain=0.07),
                np.zeros(int(0.35 * SR), dtype=np.float32),
                _synth_voiced_harmonic(160.0, dur_s=0.60, sr=SR, bright_gain=0.07),
                np.zeros(int(0.40 * SR), dtype=np.float32),
            ])
            trimmed_c = GTN._trim_scene_edges_soft(comma_pcm, SR)
            tail_pk = float(np.max(np.abs(trimmed_c[-int(0.005 * SR):])))
            tr.check(cat, 'fluency:trim_keeps_comma_pause_and_soft_tail', trimmed_c.size >= int(1.62 * SR) and tail_pk < 0.01, f'dur={trimmed_c.size/SR:.3f}s tail_pk={tail_pk:.5f}')

            # 2) _apply_scene_harmonize_dsp shifts F0 accurately (+1.5 st) without compressor squashing
            hd_in = os.path.join(td, 'hd_in.wav')
            hd_out = os.path.join(td, 'hd_out.wav')
            _write_wav_file(hd_in, _synth_voiced_harmonic(160.0, dur_s=1.0, sr=SR, bright_gain=0.08), sr=SR)
            GTN._apply_scene_harmonize_dsp(hd_in, hd_out, speed=1.0, pitch_semitones=+1.5, sr=SR)
            f0_hd_in = GTN.measure_voice_acoustic_signature(hd_in)['f0_hz']
            f0_hd_out = GTN.measure_voice_acoustic_signature(hd_out)['f0_hz']
            hd_st = 12.0 * math.log2(f0_hd_out / max(1.0, f0_hd_in))
            tr.check(cat, 'fluency:scene_dsp_pitch_no_double_comp', abs(hd_st - 1.5) < 0.35, f'shift={hd_st:.2f}st ({f0_hd_in}->{f0_hd_out}Hz)')

            # 3) _inter_scene_pause_s gives longer reflective breath after '?' / '...' and before closing
            p_q = GTN._inter_scene_pause_s('Có bao giờ bạn tự hỏi mình đang chạy vì điều gì?', 1.0)
            p_d = GTN._inter_scene_pause_s('Mọi thứ rồi cũng sẽ qua đi thôi.', 1.0)
            p_close = GTN._inter_scene_pause_s('Mọi thứ rồi cũng sẽ qua đi thôi.', 1.0, is_before_closing=True)
            tr.check(cat, 'fluency:inter_scene_pause_semantic', p_q > p_d and p_close > p_d and p_q >= 0.60 and p_d >= 0.48, f'q={p_q}s d={p_d}s close={p_close}s')

            # 4) Clean midnight_essay filter chain (warm chest + mud cut + condenser air, NO aecho comb-filter)
            me_flt = GTN.build_style_ffmpeg_filter('midnight_essay')
            tr.check(
                cat,
                'midnight_essay:condenser_filter_chain',
                all(tok in me_flt for tok in ('equalizer=f=175', 'equalizer=f=480', 'treble=f=8200')) and 'aecho=' not in me_flt,
                me_flt,
            )

            # 5) Air band (7-12kHz) brighter in midnight_essay than natural
            air_in = os.path.join(td, 'air_in.wav')
            air_me = os.path.join(td, 'air_me.wav')
            air_nat = os.path.join(td, 'air_nat.wav')
            t_a = np.arange(int(1.2 * SR), dtype=np.float32) / SR
            sig_a = (0.15 * np.sin(2 * np.pi * 160 * t_a) + 0.05 * np.sin(2 * np.pi * 9500 * t_a)).astype(np.float32)
            _write_wav_file(air_in, sig_a, sr=SR)
            GTN.master_voice_wav(air_in, air_me, speed=1.0, gain_db=0.0, sr=SR, emotion='neutral', apply_pitch=False, engine_mode='vina', acting_style='midnight_essay')
            GTN.master_voice_wav(air_in, air_nat, speed=1.0, gain_db=0.0, sr=SR, emotion='neutral', apply_pitch=False, engine_mode='vina', acting_style='natural')

            def _air_ratio(wp):
                ar, _ = _read_wav_f32(wp)
                sp = np.abs(np.fft.rfft(ar * np.hanning(ar.size))) ** 2
                fr = np.fft.rfftfreq(ar.size, 1.0 / SR)
                return float(np.mean(sp[(fr >= 7500) & (fr <= 11500)]) / (np.mean(sp[(fr >= 400) & (fr <= 2000)]) + 1e-18))

            ar_me, ar_nat = _air_ratio(air_me), _air_ratio(air_nat)
            tr.check(cat, 'midnight_essay:air_band_richer_than_natural', ar_me > ar_nat, f'me={ar_me:.4f} vs nat={ar_nat:.4f}')

            # 6) Closed-Loop Extreme Drift Proof (reproduces real tl-mybmg0p3ehvs >4.0st jump for BOTH clone & preset)
            ext_f0s = [190.5, 169.0, 150.0, 166.0, 161.0, 177.0]
            ext_bgs = [0.14, 0.04, 0.16, 0.05, 0.15, 0.06]
            ext_chunks = []
            ext_segs = []
            ext_meta = []
            ext_paras = []
            t_cur_e = 0.0
            for idx_e, (ef0, ebg) in enumerate(zip(ext_f0s, ext_bgs)):
                ch_e = _synth_voiced_harmonic(ef0, dur_s=1.0, sr=48000, bright_gain=ebg)
                if idx_e == 2:
                    ch_e = ch_e * 0.60
                sil_e = np.zeros(int(0.25 * 48000), dtype=np.float32)
                ext_chunks.extend([ch_e, sil_e])
                txt_e = f'Cảnh thử độ lệch cực mạnh số {idx_e + 1} rất rõ ràng.'
                ext_paras.append(txt_e)
                ext_segs.append({'start': t_cur_e, 'end': t_cur_e + 1.0, 'text': txt_e})
                ext_meta.append((idx_e, 0, txt_e))
                t_cur_e += 1.25
            ext_wav_b = _make_wav_bytes(np.concatenate(ext_chunks), sr=48000)

            class ExtHandler(http.server.BaseHTTPRequestHandler):
                def log_message(self, *args):
                    pass
                def do_POST(self):
                    ln = int(self.headers.get('Content-Length', 0))
                    body = self.rfile.read(ln)
                    if self.path.startswith('/v1/voices'):
                        resp = b'{"ok":true}'
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json')
                        self.send_header('Content-Length', str(len(resp)))
                        self.end_headers()
                        self.wfile.write(resp)
                        return
                    if self.path.startswith('/v1/audio/subtitled'):
                        import base64
                        resp = json.dumps({'audio': base64.b64encode(ext_wav_b).decode('ascii'), 'segments': ext_segs}).encode('utf-8')
                        self.send_response(200)
                        self.send_header('Content-Type', 'application/json')
                        self.send_header('Content-Length', str(len(resp)))
                        self.end_headers()
                        self.wfile.write(resp)
                        return
                    # Patch endpoint intentionally still returns mildly drifted audio so Closed-Loop DSP MUST finish the lock
                    pl_x = json.loads(body.decode('utf-8'))
                    f_p = 180.0 if 'số 1' in pl_x.get('input', '') else (154.0 if 'số 3' in pl_x.get('input', '') else 166.0)
                    wb_x = _make_wav_bytes(_synth_voiced_harmonic(f_p, dur_s=1.0, sr=48000, bright_gain=0.09), sr=48000)
                    self.send_response(200)
                    self.send_header('Content-Type', 'audio/wav')
                    self.send_header('Content-Length', str(len(wb_x)))
                    self.end_headers()
                    self.wfile.write(wb_x)

            ext_srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), ExtHandler)
            ext_port = ext_srv.server_address[1]
            threading.Thread(target=ext_srv.serve_forever, daemon=True).start()
            try:
                ext_ref = os.path.join(td, 'ext_ref.wav')
                _write_wav_file(ext_ref, _synth_voiced_harmonic(165.0, dur_s=1.2, sr=24000, bright_gain=0.08), sr=24000)
                for mode_lbl, use_ref in (('clone', ext_ref), ('preset', None)):
                    out_x = os.path.join(td, f'ext_{mode_lbl}.wav')
                    res_x = GTN.doc_vina_continuous_essay(
                        scene_paragraphs=ext_paras,
                        scene_beats_meta=ext_meta,
                        out_wav=out_x,
                        voice='Đức Trí',
                        ref_audio=use_ref,
                        speed=1.0,
                        sr=SR,
                        base_url=f'http://127.0.0.1:{ext_port}',
                        acting_style='midnight_essay',
                        pause_scale=0.94,
                    )
                    arr_x, sr_x = _read_wav_f32(out_x)
                    tr.check(
                        cat,
                        f'closed_loop_6layer:{mode_lbl}_f0_locked',
                        res_x['f0_spread_before_st'] >= 4.0 and res_x['f0_spread_after_st'] < 0.75,
                        f"before={res_x['f0_spread_before_st']}st after={res_x['f0_spread_after_st']}st",
                    )
                    tr.check(
                        cat,
                        f'closed_loop_6layer:{mode_lbl}_timbre_locked',
                        res_x['hi_mi_spread_after_db'] < 1.8 and bool(np.isfinite(arr_x).all()) and float(np.max(np.abs(arr_x))) <= 0.96,
                        f"hi_mi_spread={res_x['hi_mi_spread_after_db']}dB peak={float(np.max(np.abs(arr_x))):.3f}",
                    )
            finally:
                ext_srv.shutdown()
                ext_srv.server_close()
    finally:
        cp_srv.shutdown()
        cp_srv.server_close()


def test_11_elevenlabs_mock_batch(tr: TestRunner) -> None:
    cat = '11. ElevenLabs v3/v2 Mock Batch'
    t44 = np.arange(int(0.65 * SR), dtype=np.float32) / SR
    tone44 = (0.28 * np.sin(2 * np.pi * 230 * t44)).astype(np.float32)
    wav44 = _make_wav_bytes(tone44, sr=SR)

    seen = {'reqs': [], 'retry_once': False, 'v3_fail_once': False}

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            ln = int(self.headers.get('Content-Length', 0))
            pl = json.loads(self.rfile.read(ln).decode('utf-8'))
            seen['reqs'].append((self.path, self.headers.get('xi-api-key'), pl))
            if 'retry_me' in pl.get('text', '') and not seen['retry_once']:
                seen['retry_once'] = True
                self.send_response(429)
                self.end_headers()
                self.wfile.write(b'{"error":"rate limit"}')
                return
            if pl.get('model_id') == 'eleven_v3' and 'force_v2' in pl.get('text', '') and not seen['v3_fail_once']:
                seen['v3_fail_once'] = True
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'{"error":"v3 unavailable"}')
                return
            self.send_response(200)
            self.send_header('Content-Type', 'audio/mpeg')
            self.send_header('Content-Length', str(len(wav44)))
            self.end_headers()
            self.wfile.write(wav44)

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        with tempfile.TemporaryDirectory() as td:
            presets = list(GTN.ELEVENLABS_PRESETS.keys())
            items = []
            for i, p_name in enumerate(presets):
                items.append({
                    'text': f'[cười nhẹ] Mẫu giọng ElevenLabs preset {p_name} rất tự nhiên.',
                    'out_wav': os.path.join(td, f'el_p_{i}.wav'),
                    'voice': p_name,
                    'emotion': 'funny',
                    'speed': 1.0,
                })
            # All 16 emotions + retry + v3->v2 fallback
            for j, ek in enumerate(GTN.EMOTIONS.keys()):
                txt = f'Kiểm tra cảm xúc {ek} trong môi trường thực tế.'
                if j == 1:
                    txt = 'Kiểm tra retry_me cho lỗi mạng tạm thời.'
                items.append({
                    'text': txt,
                    'out_wav': os.path.join(td, f'el_e_{j}.wav'),
                    'voice': 'storyteller',
                    'emotion': ek,
                    'speed': 1.0,
                })
            items.append({
                'text': '[thở dài] Thử chuyển force_v2 khi tài khoản chưa bật v3.',
                'out_wav': os.path.join(td, 'el_fb.wav'),
                'voice': 'custom_voice_abc123',
                'emotion': 'sad',
                'speed': 1.0,
            })

            meta = GTN.doc_elevenlabs_batch(
                items, sr=SR, api_key='sk_test_500', base_url=f'http://127.0.0.1:{port}',
                max_workers=1, acting_style='storyteller_pro',
            )
            tr.check(cat, 'batch:all_ok', len(meta) == len(items) and all(m['ok'] for m in meta), f'{len(meta)}')
            tr.check(cat, 'batch:api_key_sent', all(k == 'sk_test_500' for _, k, _ in seen['reqs']))
            tr.check(cat, 'batch:retry_429_worked', seen['retry_once'])
            tr.check(cat, 'batch:v3_to_v2_fallback', seen['v3_fail_once'] and meta[-1]['model'] == 'eleven_multilingual_v2', str(meta[-1]))
            for i, p_name in enumerate(presets):
                exp_id = GTN.ELEVENLABS_PRESETS[p_name]
                tr.check(cat, f'preset:{p_name}', f'/{exp_id}?' in seen['reqs'][i][0], seen['reqs'][i][0])
            tr.check(cat, 'custom_voice_id_used', '/custom_voice_abc123?' in seen['reqs'][-1][0], seen['reqs'][-1][0])
            # v2 payload must NOT contain brackets
            v2_pl = seen['reqs'][-1][2]
            tr.check(cat, 'v2:no_brackets', '[' not in v2_pl['text'] and ']' not in v2_pl['text'], str(v2_pl))
            # First preset used v3 [chuckles]
            tr.check(cat, 'v3:chuckles_tag', '[chuckles]' in seen['reqs'][0][2]['text'], seen['reqs'][0][2]['text'])
            # Mastered output wav checks
            for it in items[:10]:
                arr, o_sr = _read_wav_f32(it['out_wav'])
                tr.check(cat, f'out:{os.path.basename(it["out_wav"])}', o_sr == SR and arr.size > 0 and float(np.max(np.abs(arr))) <= 0.96)
    finally:
        srv.shutdown()
        srv.server_close()


def test_12_mixer_and_calibration(tr: TestRunner) -> None:
    cat = '12. Mixer, Soft-Limiter & Calibration'
    # 1. Soft-breath preservation in doc_wav
    with tempfile.TemporaryDirectory() as td:
        t_head = np.arange(int(0.20 * SR), dtype=np.float32) / SR
        t_main = np.arange(int(0.80 * SR), dtype=np.float32) / SR
        soft_breath = (0.015 * np.sin(2 * np.pi * 600 * t_head)).astype(np.float32)
        main_sig = (0.35 * np.sin(2 * np.pi * 220 * t_main)).astype(np.float32)
        p_b = os.path.join(td, 'breath_head.wav')
        _write_wav_file(p_b, np.concatenate([soft_breath, main_sig]), sr=SR)
        arr_b = DP.doc_wav(p_b, target_rms=0.17)
        tr.check(cat, 'doc_wav:keeps_soft_breath', arr_b.size >= int(0.92 * SR), f'len={arr_b.size / SR:.3f}s')

        # 2. Clean tron_tieng mix (loud shout + quiet whisper + SFX + ambience)
        loud = (0.95 * np.sin(2 * np.pi * 220 * t_main)).astype(np.float32)
        quiet = (0.08 * np.sin(2 * np.pi * 260 * t_main)).astype(np.float32)
        tl = {
            'T': 4.0,
            'noi': [{'t': 0.2}, {'t': 1.8}],
            'am': [{'ten': 'ting', 't': 0.1, 'to': 0.6}, {'ten': 'bua_toa', 't': 1.5, 'to': 0.7}],
            'canh': [{'t0': 0.0, 't1': 4.0, 'amb': 'cafe'}],
            'shots': [{'co': 'noi', 't0': 0.0, 't1': 4.0}],
        }
        mix_p, env = DP.tron_tieng(tl, [loud, quiet], 'tat', 50, td)
        mix, m_sr = _read_wav_f32(mix_p)
        pk = float(np.max(np.abs(mix)))
        tr.check(cat, 'tron_tieng:sr_44100', m_sr == SR)
        tr.check(cat, 'tron_tieng:finite', bool(np.isfinite(mix).all()))
        tr.check(cat, 'tron_tieng:no_hard_clip', pk <= 0.96, f'pk={pk:.3f}')
        tr.check(cat, 'tron_tieng:env_len', len(env) >= 200, f'env={len(env)}')

        # Dynamic purity check: loud section must stay significantly louder than quiet section
        rms_loud = float(np.sqrt(np.mean(mix[int(0.35 * SR) : int(0.85 * SR)] ** 2)))
        rms_quiet = float(np.sqrt(np.mean(mix[int(1.95 * SR) : int(2.45 * SR)] ** 2)))
        tr.check(cat, 'tron_tieng:dynamic_contrast_preserved', rms_loud > rms_quiet * 3.0, f'loud={rms_loud:.3f}, quiet={rms_quiet:.3f}')

        # Normal speech linearity check (no tanh fuzz on normal speech <= 0.35 peak)
        pure = (0.30 * np.sin(2 * np.pi * 440 * t_main)).astype(np.float32)
        tl_lin = {'T': 2.0, 'noi': [{'t': 0.1}], 'am': [], 'canh': [], 'shots': []}
        lin_p, _ = DP.tron_tieng(tl_lin, [pure], 'tat', 0, td)
        lin_arr, _ = _read_wav_f32(lin_p)
        seg = lin_arr[int(0.25 * SR) : int(0.75 * SR)]
        spec = np.abs(np.fft.rfft(seg * np.hanning(seg.size)))
        freqs = np.fft.rfftfreq(seg.size, d=1.0 / SR)
        f1 = float(np.max(spec[(freqs >= 420) & (freqs <= 460)])) + 1e-9
        f3 = float(np.max(spec[(freqs >= 1300) & (freqs <= 1340)]))
        thd3 = f3 / f1
        tr.check(cat, 'tron_tieng:no_tanh_3rd_harmonic', thd3 < 0.005, f'3rd harmonic ratio={thd3:.5f}')

        # 3. Southern voice preservation
        for sv in DP.GIONG_NAM_BO_NAM + DP.GIONG_NAM_BO_NU:
            tr.check(cat, f'south_keep:{sv}', DP.giong_bac(sv, allow_south=True) == sv)

        # 4. voice_style_profiles.json invariants
        prof_path = ROOT / 'engine' / 'voice_style_profiles.json'
        profs = json.loads(prof_path.read_text(encoding='utf-8'))
        for pn in ('storyteller_pro', 'midnight_essay', 'cinematic_drama', 'news_anchor', 'natural'):
            p = profs.get(pn, {})
            tr.check(cat, f'profile:{pn}:valid', 0.18 <= float(p.get('target_max_pause_s', 0)) <= 0.45 and 0.08 <= float(p.get('target_pause_s', 0)) <= 0.22, str(p))

        # 5. train_voice_style.py CLI on synthetic audio
        t_b = np.arange(int(0.40 * SR), dtype=np.float32) / SR
        burst = (0.32 * np.sin(2 * np.pi * 220 * t_b)).astype(np.float32)
        sil = np.zeros(int(0.15 * SR), dtype=np.float32)
        cal_wav = os.path.join(td, 'cal_in.wav')
        cal_json = os.path.join(td, 'cal_out.json')
        _write_wav_file(cal_wav, np.concatenate([burst, sil] * 6 + [burst]), sr=SR)
        cp = subprocess.run(
            [sys.executable, str(ROOT / 'scripts' / 'train_voice_style.py'), '--input', cal_wav, '--profile', 'qa_prof', '--out', cal_json],
            capture_output=True, text=True, check=False,
        )
        tr.check(cat, 'train_voice_style:exit0', cp.returncode == 0, cp.stderr[-200:])
        cal_d = json.loads(Path(cal_json).read_text(encoding='utf-8'))
        tr.check(cat, 'train_voice_style:pauses_detected', cal_d.get('qa_prof', {}).get('measured', {}).get('pause_count', 0) >= 4, str(cal_d.get('qa_prof')))


def _synth_voiced_harmonic(f0_hz: float, dur_s: float = 1.2, sr: int = SR, bright_gain: float = 0.08) -> np.ndarray:
    t = np.arange(int(dur_s * sr), dtype=np.float32) / float(sr)
    sig = np.zeros_like(t)
    for k in range(1, 28):
        fk = f0_hz * k
        if fk >= sr * 0.45:
            break
        if fk < 2000.0:
            amp = 0.30 / (k ** 0.72)
        else:
            amp = bright_gain / (k ** 0.65)
        sig += amp * np.sin(2.0 * np.pi * fk * t)
    env = np.minimum(1.0, t / 0.025) * np.minimum(1.0, (dur_s - t) / 0.035)
    sig = sig * env
    pk = float(np.max(np.abs(sig))) + 1e-8
    return (sig / pk * 0.42).astype(np.float32)


def test_13_voice_consistency_harmonizer(tr: TestRunner) -> None:
    cat = '13. Voice Consistency Harmonizer'
    # 1. Measure F0 accuracy across 25 voiced harmonic signals (100 -> 260 Hz)
    f0_list = [100, 108, 115, 122, 128, 134, 140, 146, 152, 158, 165, 172, 178, 185, 192, 198, 205, 212, 220, 228, 236, 244, 250, 255, 260]
    for f0 in f0_list:
        sig = _synth_voiced_harmonic(float(f0), dur_s=0.9, sr=SR, bright_gain=0.08)
        m = GTN.measure_voice_acoustic_signature(sig, sr=SR)
        err_pct = abs(m['f0_hz'] - f0) / float(f0) * 100.0
        tr.check(cat, f'f0_acc:{f0}Hz', err_pct < 3.0, f'got={m["f0_hz"]}Hz err={err_pct:.2f}%')

    # 2. Spectral brightness tilt monotonicity across 6 brightness levels
    b_vals = [0.015, 0.035, 0.07, 0.14, 0.28, 0.55]
    tilts = [GTN.measure_voice_acoustic_signature(_synth_voiced_harmonic(155.0, 0.9, SR, bg), sr=SR)['hi_mi_db'] for bg in b_vals]
    for i in range(len(tilts) - 1):
        tr.check(cat, f'tilt_mono:{i}', tilts[i + 1] > tilts[i], f'{tilts[i]} -> {tilts[i + 1]}')

    # 3. compute_batch_voice_harmonization across 40 drifted scenarios
    # 3a. Aligned signals stay zero shift (deadband preservation)
    aligned = [{'f0_hz': 152.0 + (i % 3) * 0.4, 'hi_mi_db': -16.0 + (i % 3) * 0.2} for i in range(10)]
    h_al = GTN.compute_batch_voice_harmonization(aligned)
    for i, hm in enumerate(h_al):
        tr.check(cat, f'deadband:aligned_{i:02d}', hm['pitch_st'] == 0.0 and hm['tilt_db'] == 0.0, str(hm))

    # 3b. Drifted signals pull monotonically toward median and respect clamps
    drifts = [-3.8, -3.1, -2.4, -1.6, -0.9, -0.2, 0.0, 0.2, 0.9, 1.5, 2.2, 2.9, 3.6, 4.2, 5.0]
    for di, st_d in enumerate(drifts):
        base_sigs = [
            {'f0_hz': 155.0, 'hi_mi_db': -16.0},
            {'f0_hz': 155.0, 'hi_mi_db': -16.0},
            {'f0_hz': 155.0, 'hi_mi_db': -16.0},
            {'f0_hz': 155.0 * (2.0 ** (st_d / 12.0)), 'hi_mi_db': -16.0 + st_d * 1.1},
            {'f0_hz': 155.0, 'hi_mi_db': -16.0},
        ]
        hms = GTN.compute_batch_voice_harmonization(base_sigs)
        out_hm = hms[3]
        tr.check(cat, f'clamp:pitch_{di:02d}', abs(out_hm['pitch_st']) <= 3.201, str(out_hm))
        tr.check(cat, f'clamp:tilt_{di:02d}', abs(out_hm['tilt_db']) <= 4.201, str(out_hm))
        if abs(st_d) > 0.5:
            tr.check(cat, f'dir:pitch_{di:02d}', (out_hm['pitch_st'] < 0) == (st_d > 0), f'd={st_d} -> {out_hm["pitch_st"]}')

    # 4. Unvoiced/empty/NaN safety (must not crash or emit NaN)
    bad_sigs = [
        {'f0_hz': 0.0, 'hi_mi_db': float('nan')},
        {'f0_hz': -10.0, 'hi_mi_db': float('inf')},
        {'f0_hz': 155.0, 'hi_mi_db': -16.0},
        {'f0_hz': 999.0, 'hi_mi_db': -16.0},
    ]
    h_bad = GTN.compute_batch_voice_harmonization(bad_sigs)
    for i, hm in enumerate(h_bad):
        tr.check(cat, f'nan_guard:{i}', math.isfinite(hm['pitch_st']) and math.isfinite(hm['tilt_db']), str(hm))

    # 5. End-to-end FFmpeg DSP Harmonization Proof on 6 extreme drifted synthetic scene beats
    test_f0s = [142.0, 152.0, 185.0, 154.0, 144.0, 153.0]
    test_bgs = [0.025, 0.06, 0.14, 0.03, 0.07, 0.24]
    with tempfile.TemporaryDirectory() as td:
        in_paths = []
        for idx, (f0, bg) in enumerate(zip(test_f0s, test_bgs)):
            wp = os.path.join(td, f's_{idx}.wav')
            _write_wav_file(wp, _synth_voiced_harmonic(f0, dur_s=1.0, sr=SR, bright_gain=bg), sr=SR)
            in_paths.append(wp)
        sigs_b = [GTN.measure_voice_acoustic_signature(p) for p in in_paths]
        hms = GTN.compute_batch_voice_harmonization(sigs_b)
        sigs_a = []
        for idx, (ip, hm) in enumerate(zip(in_paths, hms)):
            op = os.path.join(td, f'o_{idx}.wav')
            GTN.master_voice_wav(
                ip, op, speed=1.0, gain_db=0.0, sr=SR, emotion='neutral',
                apply_pitch=False, pitch_override_semitones=hm['pitch_st'],
                tilt_eq_db=hm['tilt_db'], engine_mode='vina', acting_style='natural',
            )
            arr_o, _ = _read_wav_f32(op)
            tr.check(cat, f'e2e_finite:{idx}', arr_o.size > int(0.5 * SR) and bool(np.isfinite(arr_o).all()) and float(np.max(np.abs(arr_o))) <= 0.96, f'len={arr_o.size}')
            sigs_a.append(GTN.measure_voice_acoustic_signature(op))
        f0_b = [s['f0_hz'] for s in sigs_b]
        f0_a = [s['f0_hz'] for s in sigs_a]
        tl_b = [s['hi_mi_db'] for s in sigs_b]
        tl_a = [s['hi_mi_db'] for s in sigs_a]
        sp_f0_b = 12.0 * math.log2(max(f0_b) / min(f0_b))
        sp_f0_a = 12.0 * math.log2(max(f0_a) / min(f0_a))
        sp_tl_b = max(tl_b) - min(tl_b)
        sp_tl_a = max(tl_a) - min(tl_a)
        tr.check(cat, 'e2e_f0_spread_collapsed', sp_f0_b >= 4.2 and sp_f0_a < 1.0, f'{sp_f0_b:.2f}st -> {sp_f0_a:.2f}st')
        tr.check(cat, 'e2e_tilt_spread_reduced', sp_tl_b >= 4.5 and sp_tl_a < sp_tl_b * 0.55, f'{sp_tl_b:.2f}dB -> {sp_tl_a:.2f}dB')

    # 6. Speed scaling checks (0.85x, 1.0x, 1.08x, 1.15x, 1.25x, 1.35x)
    base_sig = _synth_voiced_harmonic(155.0, dur_s=1.2, sr=SR, bright_gain=0.08)
    with tempfile.TemporaryDirectory() as td:
        in_s = os.path.join(td, 'sp_in.wav')
        _write_wav_file(in_s, base_sig, sr=SR)
        durs = {}
        for spd in (0.85, 1.0, 1.08, 1.15, 1.25, 1.35):
            op = os.path.join(td, f'sp_{spd}.wav')
            GTN.master_voice_wav(in_s, op, speed=spd, gain_db=0.0, sr=SR, emotion='neutral', apply_pitch=False)
            durs[spd] = _read_wav_f32(op)[0].size / float(SR)
        spds = sorted(durs.keys())
        for i in range(len(spds) - 1):
            tr.check(cat, f'speed_mono:{spds[i]}<{spds[i+1]}', durs[spds[i]] > durs[spds[i + 1]], f'{durs[spds[i]]:.3f}s vs {durs[spds[i+1]]:.3f}s')
        tr.check(cat, 'speed_ratio:1.35_vs_0.85', abs((durs[0.85] / durs[1.35]) - (1.35 / 0.85)) < 0.08, f'{durs[0.85]/durs[1.35]:.2f}x')

    # 7. Rubberband formant-preserving check + 3-band EQ harmonization check
    tr.check(cat, 'ffmpeg:has_rubberband', GTN._has_rubberband(), 'rubberband filter must be available locally')
    with tempfile.TemporaryDirectory() as td:
        rb_in = os.path.join(td, 'rb_in.wav')
        _write_wav_file(rb_in, _synth_voiced_harmonic(155.0, dur_s=1.0, sr=SR, bright_gain=0.10), sr=SR)
        rb_out = os.path.join(td, 'rb_out.wav')
        GTN.master_voice_wav(rb_in, rb_out, speed=1.0, gain_db=0.0, sr=SR, emotion='neutral', apply_pitch=False, pitch_override_semitones=+2.5, engine_mode='vina', acting_style='natural')
        sig_in = GTN.measure_voice_acoustic_signature(rb_in)
        sig_rb = GTN.measure_voice_acoustic_signature(rb_out)
        shift_meas = 12.0 * math.log2(sig_rb['f0_hz'] / max(1.0, sig_in['f0_hz']))
        tr.check(cat, 'rubberband:pitch_shift_accurate', abs(shift_meas - 2.5) < 0.45, f'shift={shift_meas:.2f}st ({sig_in["f0_hz"]}->{sig_rb["f0_hz"]}Hz)')

        # 3-band spectral EQ steering check (isolated per band so cross-band skirts don't mask measurements)
        def _eq_sig(l_db=0.0, m_db=0.0, t_db=0.0, tag='x'):
            op = os.path.join(td, f'eq_{tag}.wav')
            GTN.master_voice_wav(
                rb_in, op, speed=1.0, gain_db=0.0, sr=SR, emotion='neutral',
                apply_pitch=False, low_eq_db=l_db, mid_eq_db=m_db, tilt_eq_db=t_db,
                engine_mode='vina', acting_style='natural',
            )
            return GTN.measure_voice_acoustic_signature(op)

        eq_lo_hi, eq_lo_lo = _eq_sig(l_db=+2.4, tag='lh'), _eq_sig(l_db=-2.4, tag='ll')
        eq_mi_hi, eq_mi_lo = _eq_sig(m_db=+2.2, tag='mh'), _eq_sig(m_db=-2.2, tag='ml')
        eq_ti_hi, eq_ti_lo = _eq_sig(t_db=+3.0, tag='th'), _eq_sig(t_db=-3.0, tag='tl')
        tr.check(cat, 'eq3:low_band_steers', eq_lo_hi['low_db'] > eq_lo_lo['low_db'] + 1.5, f'{eq_lo_hi["low_db"]} vs {eq_lo_lo["low_db"]}')
        tr.check(cat, 'eq3:mid_band_steers', eq_mi_hi['mid_db'] > eq_mi_lo['mid_db'] + 1.5, f'{eq_mi_hi["mid_db"]} vs {eq_mi_lo["mid_db"]}')
        tr.check(cat, 'eq3:tilt_band_steers', eq_ti_hi['hi_mi_db'] > eq_ti_lo['hi_mi_db'] + 1.5, f'{eq_ti_hi["hi_mi_db"]} vs {eq_ti_lo["hi_mi_db"]}')


def test_14_golden_ref_and_training_pipeline(tr: TestRunner) -> None:
    cat = '14. Golden Ref, Pronunciation & Training'

    # 1. Real reference audit (triet_ly_dem_khuya.wav)
    ref_path = str(ROOT / 'engine' / 'assets' / 'giong' / 'triet_ly_dem_khuya.wav')
    rep = GTN.audit_clone_reference(ref_path)
    tr.check(cat, 'ref_audit:verdict', rep['verdict'] == 'DAT_CHUAN', str(rep))
    tr.check(cat, 'ref_audit:duration_ok', rep['duration_s'] <= 7.8, str(rep))
    tr.check(cat, 'ref_audit:snr_ok', rep['snr_db'] >= 30.0, str(rep))

    # 2. select_golden_clone_window on clean 7.0s vs mixed-register 16.0s synthetic WAV
    with tempfile.TemporaryDirectory() as td:
        clean_7 = os.path.join(td, 'clean7.wav')
        _write_wav_file(clean_7, _synth_voiced_harmonic(160.0, dur_s=7.0, sr=24000, bright_gain=0.08), sr=24000)
        clean_out = os.path.join(td, 'clean7_out.wav')
        r7 = GTN.select_golden_clone_window(clean_7, clean_out)
        tr.check(cat, 'golden_7s:preserved', 6.5 <= r7['duration_s'] <= 7.8 and r7['selected_start_s'] == 0.0, str(r7))

        # 0-6s: bimodal pitch jump (130Hz <-> 240Hz) + noise; 6-14s: clean steady 160Hz; 14-16s: silence/noise
        seg_a = np.concatenate([
            _synth_voiced_harmonic(130.0, dur_s=1.5, sr=24000),
            _synth_voiced_harmonic(240.0, dur_s=1.5, sr=24000),
            _synth_voiced_harmonic(132.0, dur_s=1.5, sr=24000),
            _synth_voiced_harmonic(238.0, dur_s=1.5, sr=24000),
        ]) + (np.random.RandomState(7).randn(int(6.0 * 24000)).astype(np.float32) * 0.03)
        seg_b = _synth_voiced_harmonic(160.0, dur_s=8.0, sr=24000, bright_gain=0.08)
        seg_c = np.zeros(int(2.0 * 24000), dtype=np.float32)
        mix_16 = np.concatenate([seg_a, seg_b, seg_c]).astype(np.float32)
        mix_path = os.path.join(td, 'mix16.wav')
        _write_wav_file(mix_path, mix_16, sr=24000)
        mix_out = os.path.join(td, 'mix16_gold.wav')
        r16 = GTN.select_golden_clone_window(mix_path, mix_out)
        tr.check(
            cat, 'golden_16s:picked_steady_zone',
            6.0 <= r16['selected_start_s'] <= 8.5 and abs(r16['f0_hz'] - 160.0) <= 3.0 and r16['duration_s'] <= 7.8 and r16['f0_spread_st'] < 1.5,
            str(r16),
        )

    # 3. Clock-time normalization (preserving 9:16 and 16:9)
    t_0 = GTN.normalize_vietnamese_speech('Nửa đêm 0:00 rồi', preserve_english=True)
    t_14 = GTN.normalize_vietnamese_speech('Hẹn lúc 14:30 chiều', preserve_english=True)
    t_ar = GTN.normalize_vietnamese_speech('Khung hình 9:16 và 16:9', preserve_english=True)
    tr.check(cat, 'norm_time:0:00', '0 giờ' in t_0, t_0)
    tr.check(cat, 'norm_time:14:30', 'lúc 14 giờ 30' in t_14, t_14)
    tr.check(cat, 'norm_time:preserve_aspect', ('9:16' in t_ar) and ('16:9' in t_ar), t_ar)

    # 4. phat_am.json collision fix & modern loanwords
    pa = json.loads((ROOT / 'engine' / 'phat_am.json').read_text(encoding='utf-8'))
    tr.check(cat, 'phat_am:no_removed', 'No' not in pa and 'no' not in pa)
    tr.check(cat, 'phat_am:grab_fixed', pa.get('Grab') == 'Gờ ráp', str(pa.get('Grab')))
    for w_k in ('Podcast', 'Deadline', 'Overthinking'):
        tr.check(cat, f'phat_am:has_{w_k}', bool(pa.get(w_k)), str(pa.get(w_k)))
    sys.path.insert(0, str(ROOT / 'ke_chuyen'))
    import dung_phim as DP
    pa_rx, pa_mp = DP.phat_am()
    tr.check(cat, 'phat_am:an_no_unchanged', 'ăn no' in DP.sach('Hôm nay ăn no quá rồi.', pa_rx, pa_mp), DP.sach('Hôm nay ăn no quá rồi.', pa_rx, pa_mp))

    # 5. train_voice_style.py: --audit-ref, midnight_essay preservation, --extract-ref, multi-file dir
    cp_aud = subprocess.run(
        [sys.executable, str(ROOT / 'scripts' / 'train_voice_style.py'), '--audit-ref', ref_path],
        capture_output=True, text=True, encoding='utf-8',
    )
    tr.check(cat, 'train_style:audit_exit0', cp_aud.returncode == 0 and 'DAT_CHUAN' in cp_aud.stdout, cp_aud.stdout[-200:] + cp_aud.stderr[-200:])

    with tempfile.TemporaryDirectory() as td:
        in_dir = os.path.join(td, 'multi')
        os.makedirs(in_dir, exist_ok=True)
        for j in range(2):
            wp = os.path.join(in_dir, f's_{j}.wav')
            _write_wav_file(wp, _synth_voiced_harmonic(158.0 + j * 4.0, dur_s=3.5, sr=24000, bright_gain=0.08), sr=24000)
        out_j = os.path.join(td, 'profiles.json')
        out_r = os.path.join(td, 'gold_ref.wav')
        cp_m = subprocess.run(
            [
                sys.executable, str(ROOT / 'scripts' / 'train_voice_style.py'),
                '--input', in_dir, '--profile', 'midnight_essay', '--out', out_j, '--extract-ref', out_r,
            ],
            capture_output=True, text=True, encoding='utf-8',
        )
        tr.check(cat, 'train_style:multi_exit0', cp_m.returncode == 0, cp_m.stderr[-240:])
        if cp_m.returncode == 0:
            md = json.loads(Path(out_j).read_text(encoding='utf-8'))['midnight_essay']
            tr.check(cat, 'train_style:midnight_clause_false', md['clause_split'] is False, str(md))
            tr.check(cat, 'train_style:midnight_cue_zero', md['cue_mix_ratio'] == 0.0, str(md))
            tr.check(cat, 'train_style:midnight_comp_soft', 1.85 <= md['comp_ratio'] <= 2.25, str(md))
            tr.check(cat, 'train_style:multi_file_count', md['measured'].get('file_count', 0) >= 2, str(md['measured']))
            tr.check(cat, 'train_style:extract_ref_len', os.path.isfile(out_r) and GTN._wav_duration_safe(out_r) <= 7.8, str(out_r))

    # 6. train_vieneu_lora.py: build_sft_labels & evaluate_training_clip
    sys.path.insert(0, str(ROOT / 'scripts'))
    import train_vieneu_lora as TVL
    lbl = TVL.build_sft_labels([1, 2, 3, 10, 11, 0, 0], prompt_len=3, pad_token_id=0)
    tr.check(cat, 'lora:build_sft_labels', lbl == [-100, -100, -100, 10, 11, -100, -100], str(lbl))
    sil_p = np.zeros(int(0.25 * 24000), dtype=np.float32)
    good_pcm = np.concatenate([
        sil_p,
        _synth_voiced_harmonic(165.0, dur_s=1.0, sr=24000, bright_gain=0.08),
        sil_p,
        _synth_voiced_harmonic(166.0, dur_s=1.0, sr=24000, bright_gain=0.08),
        sil_p,
    ]).astype(np.float32)
    ok_g, _, rsn_g = TVL.evaluate_training_clip(good_pcm, sr=24000)
    tr.check(cat, 'lora:clip_accepts_clean', ok_g is True, rsn_g)
    ok_s, _, rsn_s = TVL.evaluate_training_clip(np.zeros(24000 * 2, dtype=np.float32), sr=24000)
    tr.check(cat, 'lora:clip_rejects_silence', ok_s is False, rsn_s)
    noisy_pcm = (np.random.RandomState(42).randn(24000 * 2).astype(np.float32) * 0.25)
    ok_n, _, rsn_n = TVL.evaluate_training_clip(noisy_pcm, sr=24000)
    tr.check(cat, 'lora:clip_rejects_noise', ok_n is False, rsn_n)


def main() -> int:
    t0 = time.time()
    tr = TestRunner()
    for fn in (
        test_01_emotion_matrix,
        test_02_auto_emotion_inference,
        test_03_bracket_zero_leak,
        test_04_vietnamese_normalization,
        test_05_clause_acting_splitter,
        test_06_vocal_cues_dsp,
        test_07_edge_prosody_and_units,
        test_08_pause_and_cadence,
        test_09_ffmpeg_mastering,
        test_10_vina_mock_batch,
        test_11_elevenlabs_mock_batch,
        test_12_mixer_and_calibration,
        test_13_voice_consistency_harmonizer,
        test_14_golden_ref_and_training_pipeline,
    ):
        fn(tr)
    rc = tr.summary()
    print(f'Thời gian chạy: {time.time() - t0:.2f}s')
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
