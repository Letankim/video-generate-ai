# -*- coding: utf-8 -*-
"""Đọc kịch bản và tự chọn hình trong kho.

Kịch bản (mỗi Ô cách nhau 1 dòng trống):

    TIÊU ĐỀ: Quy tắc 50/30/20 quản lý tiền lương
    NGUỒN: AI Video Studio Pro – Cẩm nang tài chính cá nhân

    Lương 15 triệu | vẫn hết cuối tháng?
    Tại sao lương 15 triệu mà cuối tháng vẫn rỗng túi?

    1. 50% Thiết yếu | ăn, ở, đi lại
    Một: dành 50 phần trăm thu nhập cho tiền nhà, ăn uống và đi lại.

Dòng đầu của Ô = chữ viết lên bảng ("chữ to | chữ nhỏ"). Các dòng sau = lời đọc.
Thêm @ten_hinh để tự chọn hình, @logo cho Ô kết (logo + lời kêu gọi).
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.join(HERE, 'assets', 'kho')

META = {'tieu de': 'title', 'nguon': 'source', 'giong': 'voice', 'truong': 'school'}
ITEM_RX = re.compile(r'^\s*(?:[-•✓✔+*●▪◦·]|\u2013)\s+')                # dòng liệt kê trong ô so sánh / các bước / danh sách
KIND = {'sosanh': 'sosanh', 'so_sanh': 'sosanh', 'cacbuoc': 'cacbuoc', 'cac_buoc': 'cacbuoc', 'timeline': 'cacbuoc',
        'danhsach': 'danhsach', 'danh_sach': 'danhsach', 'checklist': 'danhsach'}


def khong_dau(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


_BRACKET_TAG_RX = re.compile(r'\[[^\]\n]{1,48}\]')


def _strip_tags(s):
    t = _BRACKET_TAG_RX.sub(' ', str(s or ''))
    t = re.sub(r'\s+([,.;:!?…])', r'\1', t)
    return re.sub(r'\s+', ' ', t).strip()


def don_dep(text):
    """ChatGPT hay đổi "- " thành "* ", chèn dòng trống sau dòng @sosanh, bọc ``` và **đậm**: đưa về dạng chuẩn. (giống donDep trong page.html)"""
    text = re.sub(r'(?m)^[ \t]*```.*$', '', text).replace('**', '')
    text = re.sub(r'(?m)^[ \t]*[*●▪◦·][ \t]+', '- ', text)
    text = re.sub(r'(?im)^([^\n]*\|[^\n]*@(?:sosanh|so_sanh|cacbuoc|cac_buoc|timeline|danhsach|danh_sach|checklist)[ \t]*)\n(?:[ \t]*\n)+(?=[ \t]*[-•✓✔+–][ \t])', r'\1\n', text)
    return re.sub(r'(?m)^([ \t]*[-•✓✔+–][ \t][^\n]*)\n(?:[ \t]*\n)+(?=[ \t]*[-•✓✔+–][ \t])', r'\1\n', text)


def parse(text):
    """Trả về dict: title, source, voice, blocks[], warnings[]."""
    text = (text or '').replace('\r\n', '\n').replace('\r', '\n')
    text = don_dep(re.sub(r'[\u2060\ufffc\u200b\ufeff]', '', text))          # ký tự rác khi chép link từ ChatGPT
    # "TIÊU ĐỀ: ... NGUỒN: ..." dính chung một dòng -> tách ra
    text = re.sub(r'(?im)^((?:TIÊU ĐỀ|TIEU DE|NGUỒN|NGUON|GIỌNG|GIONG|TRƯỜNG|TRUONG)\s*:[^\n|]*?)\s+((?:NGUỒN|NGUON|GIỌNG|GIONG|TRƯỜNG|TRUONG)\s*:)', r'\1\n\2', text)
    out = {'title': '', 'source': '', 'voice': '', 'school': '', 'blocks': [], 'warnings': []}
    groups, cur = [], []
    last_meta = None
    for raw in text.split('\n'):
        line = raw.strip()
        if '|' not in line and re.match(r'^(KIỂM TRA|KIEM TRA)\b', line):   # phần soát nguồn của AI (viết HOA): không đưa vào video
            break
        m = re.match(r'^([^:|@]{2,12}):\s*(.*)$', line)
        if m and khong_dau(m.group(1)).strip() in META:
            last_meta = META[khong_dau(m.group(1)).strip()]
            out[last_meta] = m.group(2).strip()
            continue
        if line and last_meta and not cur and '|' not in line:   # dòng nối tiếp của NGUỒN / TIÊU ĐỀ
            out[last_meta] = (out[last_meta] + ' ; ' + line).strip(' ;')
            continue
        last_meta = None
        if not line or re.fullmatch(r'-{3,}', line):
            if cur:
                groups.append(cur); cur = []
            continue
        if '|' in line and cur and not ITEM_RX.match(line):   # dòng có "|" luôn là Ô mới (trừ dòng liệt kê "- ")
            groups.append(cur); cur = []
        cur.append(line)
    if cur:
        groups.append(cur)
    for gi, g in enumerate(groups):
        head = g[0]
        g = list(g)
        mi = re.match(r'^(.*?@[A-Za-z0-9_./-]+)\s+([^@].*)$', head)   # "CHỮ TO | chữ nhỏ @hinh Lời đọc..." viết liền một dòng
        if mi and '|' not in mi.group(2):
            head = mi.group(1)
            g = [head, mi.group(2)] + g[1:]
        imgs = re.findall(r'@([A-Za-z0-9_./-]+)', head)
        head = re.sub(r'\s*@[A-Za-z0-9_./-]+', '', head).strip()
        num = None
        m = re.match(r'^(\d{1,2})[.)]\s+(.*)$', head)
        if m:
            num, head = m.group(1), m.group(2)
        parts = [p.strip() for p in head.split('|')]
        big = _strip_tags(parts[0]) if parts else ''
        small = _strip_tags(' '.join(p for p in parts[1:] if p))
        if not big:                                            # "@logo | chữ" -> lấy chữ nhỏ làm chữ to
            big, small = small, ''
        if not big and imgs and imgs[0].lower() == 'logo':
            big = 'Inbox ngay nhé!'
        items = [_strip_tags(ITEM_RX.sub('', l)) for l in g[1:] if ITEM_RX.match(l)]
        says = [l for l in g[1:] if not ITEM_RX.match(l)]
        kind = KIND.get((imgs[0] if imgs else '').lower())
        say = ' '.join(says).strip() or ' '.join(p for p in parts if p)
        b = {'big': big, 'small': small, 'say': say, 'num': num,
             'img': None if kind else (imgs[0] if imgs else None), 'cta': bool(imgs and imgs[0].lower() == 'logo')}
        if kind:
            ok = len(items) >= (3 if kind == 'sosanh' else 2)
            if ok:
                b['kind'], b['items'] = kind, items[:6]
            else:
                out['warnings'].append(f'Ô {gi + 1}: @{imgs[0]} cần các dòng bắt đầu bằng "- " (so sánh: dòng đầu là 2 cột, sau đó ít nhất 2 dòng).')
        if len(big) > 26:
            out['warnings'].append(f'Ô {gi + 1}: chữ to dài {len(big)} ký tự, nên dưới 20 để bảng đẹp.')
        if len(small) > 34:
            out['warnings'].append(f'Ô {gi + 1}: chữ nhỏ dài, nên dưới 30 ký tự.')
        if not g[1:]:
            out['warnings'].append(f'Ô {gi + 1}: chưa có lời đọc, máy sẽ đọc chữ trên bảng.')
        out['blocks'].append(b)
    if not out['source']:
        out['warnings'].append('Chưa có dòng NGUỒN: nên ghi nguồn chính thức để nội dung đáng tin.')
    out['title'] = _strip_tags(out['title'])
    out['source'] = _strip_tags(out['source'])
    if not out['blocks']:
        out['warnings'].append('Kịch bản trống.')
    return out


def estimate_seconds(blocks):
    """Ước lượng thời lượng: giọng đọc ~ 4,2 tiếng/giây (đo từ video thật) + nghỉ giữa các ô + mở/kết."""
    words = sum(len(b['say'].split()) for b in blocks)
    return round(words / 4.2 + len(blocks) * 0.35 + 4)


# ---------------- chọn hình ----------------
_INDEX = None


def kho_index():
    global _INDEX
    if _INDEX is not None:
        return _INDEX
    try:
        meta = json.load(open(os.path.join(KHO, '_tu_khoa.json'), encoding='utf-8'))
    except Exception:
        meta = {}
    idx = {}
    for f in sorted(os.listdir(KHO)):
        if not f.endswith('.png'):
            continue
        name = f[:-4]
        m = meta.get(name, {})
        kws = [k.lower().strip() for k in m.get('tu_khoa', []) if len(k.strip()) >= 2]
        ten = khong_dau(m.get('ten', ''))
        idx[name] = {'kws': kws, 'ten': ten, 'words': set(name.split('_')) | set(re.findall(r'\w+', ten))}
    df = {}
    for it in idx.values():
        for k in set(it['kws']):
            df[k] = df.get(k, 0) + 1
    for it in idx.values():                       # từ khoá phổ biến (du học, Hàn Quốc...) ít giá trị
        it['w'] = {k: (0.35 if k in CHUNG else 1.0) / (1.0 + df[k] / 14.0) for k in it['kws']}
    _INDEX = idx
    return idx


CHUNG = {'du học', 'hàn quốc', 'đài loan', 'học sinh', 'sinh viên', 'du học sinh', 'nhật bản', 'trung quốc'}
STOP = set('va la co cho cua the nhung mot cac nhieu khi thi se da duoc de den tu voi trong ban minh nay do ra vao len'.split())


TRUONG = os.path.join(HERE, 'assets', 'truong')


def school_photos(school):
    """Ảnh thật của trường: {tên: {'file':..., 'kws': [...]}} (logo để riêng)."""
    d = os.path.join(TRUONG, school or '')
    if not school or not os.path.isdir(d):
        return {}
    try:
        meta = json.load(open(os.path.join(d, '_anh.json'), encoding='utf-8'))
    except Exception:
        meta = {}
    out = {}
    for f in sorted(os.listdir(d)):
        name, ext = os.path.splitext(f)
        if ext.lower() not in ('.jpg', '.jpeg', '.png', '.webp'):
            continue
        m = meta.get(name, {})
        kws = [k.lower() for k in m.get('tu_khoa', [])] + [w for w in name.split('_') if len(w) > 2 and w != 'anh']
        out[name] = {'file': f'truong/{school}/{f}', 'kws': kws, 'logo': 'logo' in name}
    return out


LEGACY_ABROAD_TOKENS = {
    'du học', 'hàn quốc', 'đài loan', 'nhật bản', 'trung quốc', 'seoul', 'busan', 'visa',
    'xuất cảnh', 'tuyển sinh', 'học bổng', 'khách sạn', 'quản trị khách sạn', 'topik', 'tocfl',
}


def _get_sc():
    try:
        if HERE not in sys.path:
            sys.path.insert(0, HERE)
        import sketch_components as SC
        return SC
    except Exception:
        return None


def pick_image(block, used=(), school=None, used_motifs=None):
    idx = kho_index()
    sc_mod = _get_sc()
    def _record_comp(cid):
        if sc_mod is not None and used_motifs is not None and hasattr(used_motifs, 'add'):
            m = sc_mod.get_component_motif(cid)
            if m:
                used_motifs.add(m)
        return 'comp/' + (cid[5:] if cid.startswith(('comp:', 'comp/')) else cid)
    img = block.get('img')
    if img and '/' in img:
        if img.startswith('comp/'):
            return _record_comp(img)
        return img if img.startswith('truong/') else 'truong/' + img
    if img and sc_mod and sc_mod.has_component(img):
        return _record_comp(img)
    photos = school_photos(school)
    if img and img in photos:
        return photos[img]['file']
    if img and img in idx:
        return img
    if photos:                                                  # video về trường: ưu tiên ảnh thật khớp nội dung
        text = (block['big'] + ' ' + block['small'] + ' ' + block['say']).lower()
        best, sc0 = None, 0
        for name, ph in photos.items():
            if ph['file'] in used or ph['logo']:                # logo trường chỉ dùng khi ghi rõ @anh_logo_truong
                continue
            sc = sum(1 for k in ph['kws'] if k and k in text)
            if sc > sc0:
                best, sc0 = ph['file'], sc
        if best:
            return best
    big = (block['big'] + ' ' + block['small']).lower()
    say = block['say'].lower()
    full_low = f'{big} {say}'
    is_abroad_topic = any(t in full_low for t in LEGACY_ABROAD_TOKENS)
    words = [w for w in re.findall(r'\w+', khong_dau(big + ' ' + say)) if w not in STOP and len(w) > 2]

    # 1. Điểm khớp từ kho thành phần vẽ tay đa lĩnh vực (chống lặp motif)
    comp_id, comp_sc = (None, 0.0)
    if sc_mod is not None:
        comp_id, comp_sc = sc_mod.match_component(big, say, used, used_motifs=used_motifs or ())

    # 2. Điểm khớp kho PNG cũ (chỉ ưu tiên khi thực sự khớp chủ đề, phạt ảnh du học lạc quẻ)
    best, score = None, 0.0
    best_unused, score_unused = None, 0.0
    for name, it in idx.items():
        sc = 0.0
        for kw in it['kws']:
            if not kw or not re.search(r'\b' + re.escape(kw) + r'\b', big + ' | ' + say):
                continue
            w = it['w'][kw] * (1 + min(len(kw.split()), 3) * 0.4)
            sc += (4.0 if re.search(r'\b' + re.escape(kw) + r'\b', big) else 1.6) * w
        sc += 0.25 * sum(1 for w in words if w in it['words'])
        if not is_abroad_topic:
            name_has_abroad = any(t.replace(' ', '_') in name for t in ('du_hoc', 'han_quoc', 'dai_loan', 'nhat_ban', 'khach_san', 'visa', 'topik', 'tocfl', 'seoul', 'busan'))
            kw_has_abroad = any(any(t in kw for t in ('du học', 'hàn quốc', 'đài loan', 'nhật bản', 'visa', 'topik', 'tocfl')) for kw in it['kws'])
            if name_has_abroad or kw_has_abroad:
                sc *= 0.20
        if name not in used and sc > score_unused:
            best_unused, score_unused = name, sc
        if name in used:
            sc *= 0.001
        if sc > score:
            best, score = name, sc

    # Ưu tiên kho 1.344 thành phần đa lĩnh vực khi có độ khớp rõ ràng (tránh ảnh du học/khách sạn lạc đề)
    if comp_id is not None and (
        (not is_abroad_topic and comp_sc >= 4.0)
        or comp_sc >= score_unused * 1.4
        or score_unused < 2.2
    ):
        return _record_comp(comp_id)

    # Ưu tiên tuyệt đối ảnh chưa từng dùng nếu có độ khớp > 0 để tránh lặp hình trong cùng video
    if best_unused is not None and score_unused > 0:
        return best_unused
    if comp_id is not None:
        return _record_comp(comp_id)
    if best is None or best in used:
        unused_pool = [n for n in idx.keys() if n not in used]
        if unused_pool:
            preferred = [n for n in (
                'tu_van_giai_thich', 'ke_hoach_muc_tieu', 'tien_tiet_kiem', 'dong_ho_thoi_gian',
                'ho_so_giay_to', 'lap_top_hoc_tap', 'hop_dong_ky_ket', 'dien_thoai_goi',
            ) if n in unused_pool]
            pool = preferred or unused_pool
            h = sum(ord(c) * (i + 1) for i, c in enumerate(big + say))
            return pool[h % len(pool)]
        return best or next(iter(idx))
    return best


if __name__ == '__main__':
    import sys
    d = parse(open(sys.argv[1], encoding='utf-8').read())
    used = []
    used_motifs = set()
    for b in d['blocks']:
        im = 'logo' if b['cta'] else pick_image(b, used, d['school'], used_motifs=used_motifs)
        used.append(im)
        print(f"[{im}] {b['num'] or ''} {b['big']} | {b['small']}  ->  {b['say'][:60]}")
    print('Ước lượng', estimate_seconds(d['blocks']), 'giây'); print('\n'.join(d['warnings']))
