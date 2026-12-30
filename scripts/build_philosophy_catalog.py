# -*- coding: utf-8 -*-
"""Sinh & kiểm tra danh mục 3.600+ bối cảnh wireframe + 24 ẩn dụ neon cho Triết Lý Neon Studio.

Quy mô:
- 15 lĩnh vực đời sống & tâm lý (`DOMAINS`)
- 40 kiến trúc wireframe 1 điểm tụ gốc (`BASE_SCENES`)
- 15 biến thể không khí / ánh sáng / góc máy (`VARIANTS`)
- 6 bảng màu neon (`ACCENTS`)
=> 40 × 15 × 6 = 3.600 bối cảnh wireframe duy nhất!
- 24 đồ họa ẩn dụ neon chuyển động (`METAPHORS`)

Chạy:
  python scripts/build_philosophy_catalog.py          # tạo JSON + TS
  python scripts/build_philosophy_catalog.py --check  # xác minh đồng bộ, 0 CJK, 0 trùng lặp
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / 'engine' / 'neon_philosophy_catalog.json'
OUT_TS = ROOT / 'web' / 'src' / 'data' / 'philosophyCatalog.ts'
CJK_RE = re.compile(r'[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]')

DOMAINS: List[Dict[str, str]] = [
    {'id': 'tam_ly', 'label': 'Tâm lý & Cảm xúc'},
    {'id': 'dem_khuya', 'label': 'Suy ngẫm đêm khuya'},
    {'id': 'su_nghiep', 'label': 'Sự nghiệp & Áp lực'},
    {'id': 'tai_chinh', 'label': 'Tài chính & Giá trị'},
    {'id': 'gia_dinh', 'label': 'Gia đình & Kết nối'},
    {'id': 'triet_hoc', 'label': 'Triết học đời sống'},
    {'id': 'cong_nghe', 'label': 'Công nghệ & Cô đơn'},
    {'id': 'tuoi_tre', 'label': 'Tuổi trẻ & Lựa chọn'},
    {'id': 'chua_lanh', 'label': 'Chữa lành & Buông bỏ'},
    {'id': 'thanh_cong', 'label': 'Bản lĩnh & Thành công'},
    {'id': 'thoi_gian', 'label': 'Thời gian & Vô thường'},
    {'id': 'ranh_gioi', 'label': 'Ranh giới & Tự tôn'},
    {'id': 'sang_tao', 'label': 'Sáng tạo & Nghệ thuật'},
    {'id': 'ky_luat', 'label': 'Kỷ luật & Thói quen'},
    {'id': 'khoi_nghiep', 'label': 'Khởi nghiệp & Cô độc'},
]

# 40 kiến trúc wireframe 1 điểm tụ gốc
BASE_SCENES: List[Dict[str, Any]] = [
    {'id': 'hanh_lang_vo_tan', 'label': 'Hành lang vô tận', 'domain': 'tam_ly', 'arch': 'corridor', 'keywords': ['hành lang vô tận', 'vô tận', 'hành lang']},
    {'id': 'can_phong_trong', 'label': 'Căn phòng trống có cửa', 'domain': 'chua_lanh', 'arch': 'empty_room', 'keywords': ['căn phòng trống', 'phòng trống', 'giữ cửa']},
    {'id': 'phong_dem_suy_tu', 'label': 'Phòng đêm suy tư', 'domain': 'dem_khuya', 'arch': 'midnight_lounge', 'keywords': ['phòng đêm suy tư', 'phòng đêm', 'suy tư']},
    {'id': 'tram_xe_dem', 'label': 'Trạm xe đêm', 'domain': 'tuoi_tre', 'arch': 'bus_stop', 'keywords': ['trạm xe đêm', 'trạm xe buýt', 'bến xe']},
    {'id': 'san_thuong_dem', 'label': 'Sân thượng thành phố đêm', 'domain': 'thanh_cong', 'arch': 'rooftop', 'keywords': ['sân thượng đêm', 'sân thượng', 'skyline']},
    {'id': 'cau_thang_xoan', 'label': 'Cầu thang xoắn vô cực', 'domain': 'triet_hoc', 'arch': 'spiral_stairs', 'keywords': ['cầu thang xoắn', 'cầu thang', 'vô cực']},
    {'id': 'thu_vien_bong_toi', 'label': 'Thư viện bóng tối', 'domain': 'triet_hoc', 'arch': 'library', 'keywords': ['thư viện bóng tối', 'thư viện', 'kệ sách']},
    {'id': 'ga_tau_dem', 'label': 'Sân ga tàu đêm', 'domain': 'thoi_gian', 'arch': 'train_station', 'keywords': ['sân ga tàu đêm', 'ga tàu đêm', 'đường ray']},
    {'id': 'cua_so_mua', 'label': 'Cửa sổ đêm mưa', 'domain': 'dem_khuya', 'arch': 'rain_window', 'keywords': ['cửa sổ đêm mưa', 'cửa sổ mưa', 'mưa rơi']},
    {'id': 'con_duong_ngan_sao', 'label': 'Con đường ngàn sao', 'domain': 'thanh_cong', 'arch': 'star_road', 'keywords': ['con đường ngàn sao', 'con đường', 'ngàn sao']},
    {'id': 'san_khau_anh_sang', 'label': 'Sân khấu ánh sáng', 'domain': 'sang_tao', 'arch': 'stage_spotlight', 'keywords': ['sân khấu ánh sáng', 'sân khấu', 'ánh đèn']},
    {'id': 'ban_lam_viec_dem', 'label': 'Bàn làm việc nửa đêm', 'domain': 'su_nghiep', 'arch': 'midnight_desk', 'keywords': ['bàn làm việc nửa đêm', 'bàn làm việc', 'tăng ca']},
    {'id': 'phong_khach_dem', 'label': 'Phòng khách tĩnh lặng đêm', 'domain': 'gia_dinh', 'arch': 'midnight_lounge', 'keywords': ['phòng khách đêm', 'sofa đêm']},
    {'id': 'cau_vuot_anh_den', 'label': 'Cầu vượt ánh đèn', 'domain': 'tuoi_tre', 'arch': 'bridge_overpass', 'keywords': ['cầu vượt', 'ánh đèn đêm']},
    {'id': 'ben_cang_suong', 'label': 'Bến cảng mù sương', 'domain': 'chua_lanh', 'arch': 'pier_fog', 'keywords': ['bến cảng', 'mù sương', 'cầu tàu']},
    {'id': 'hanh_lang_guong', 'label': 'Hành lang gương phản chiếu', 'domain': 'tam_ly', 'arch': 'mirror_hall', 'keywords': ['hành lang gương', 'phản chiếu', 'soi mình']},
    {'id': 'san_ga_mua', 'label': 'Sân ga mưa bay', 'domain': 'thoi_gian', 'arch': 'train_station', 'keywords': ['sân ga mưa', 'chuyến tàu muộn']},
    {'id': 'cua_hang_0h', 'label': 'Cửa hàng tiện lợi 0 giờ', 'domain': 'dem_khuya', 'arch': 'street_corner', 'keywords': ['cửa hàng 0h', 'cửa hàng đêm', 'đèn huỳnh quang']},
    {'id': 'quan_ca_phe_khuya', 'label': 'Quán cà phê khuya', 'domain': 'dem_khuya', 'arch': 'cafe_night', 'keywords': ['cà phê khuya', 'quán cà phê đêm']},
    {'id': 'ban_cong_thanh_pho', 'label': 'Ban công nhìn ra phố đêm', 'domain': 'ranh_gioi', 'arch': 'balcony_city', 'keywords': ['ban công thành phố', 'ban công đêm']},
    {'id': 'phong_thu_am_dem', 'label': 'Phòng thu âm đêm', 'domain': 'sang_tao', 'arch': 'studio_mic', 'keywords': ['phòng thu âm', 'micro đêm']},
    {'id': 'rap_chieu_phim_trong', 'label': 'Rạp chiếu phim trống', 'domain': 'tam_ly', 'arch': 'cinema_empty', 'keywords': ['rạp chiếu phim', 'ghế trống']},
    {'id': 'hanh_lang_benh_vien_dem', 'label': 'Hành lang bệnh viện đêm', 'domain': 'gia_dinh', 'arch': 'hospital_corridor', 'keywords': ['hành lang bệnh viện', 'đèn trực đêm']},
    {'id': 'cong_vien_den_duong', 'label': 'Công viên đèn đường', 'domain': 'chua_lanh', 'arch': 'park_lamps', 'keywords': ['công viên đèn đường', 'ghế đá đêm']},
    {'id': 'cau_sat_qua_song', 'label': 'Cầu sắt qua sông đêm', 'domain': 'thoi_gian', 'arch': 'bridge_overpass', 'keywords': ['cầu sắt', 'qua sông đêm']},
    {'id': 'phong_hoc_trong', 'label': 'Phòng học trống chiều muộn', 'domain': 'tuoi_tre', 'arch': 'empty_room', 'keywords': ['phòng học trống', 'bàn ghế cũ']},
    {'id': 'phong_hop_khuya', 'label': 'Phòng họp khuya vắng người', 'domain': 'khoi_nghiep', 'arch': 'midnight_desk', 'keywords': ['phòng họp khuya', 'bàn họp dài']},
    {'id': 'goc_bep_khuya', 'label': 'Góc bếp ấm lúc nửa đêm', 'domain': 'gia_dinh', 'arch': 'cafe_night', 'keywords': ['góc bếp khuya', 'bếp đêm']},
    {'id': 'tram_xang_dem', 'label': 'Trạm xăng ven đường đêm', 'domain': 'ky_luat', 'arch': 'street_corner', 'keywords': ['trạm xăng đêm', 'đèn cao áp']},
    {'id': 'bai_do_xe_ngam', 'label': 'Bãi đỗ xe ngầm bê tông', 'domain': 'ranh_gioi', 'arch': 'underground_garage', 'keywords': ['bãi đỗ xe ngầm', 'hầm xe']},
    {'id': 'vuon_tre_gio', 'label': 'Vườn tre trong gió đêm', 'domain': 'triet_hoc', 'arch': 'bamboo_wind', 'keywords': ['vườn tre', 'gió đêm', 'rừng trúc']},
    {'id': 'dinh_doi_ngam_sao', 'label': 'Đỉnh đồi ngắm sao', 'domain': 'chua_lanh', 'arch': 'starlit_hill', 'keywords': ['đỉnh đồi', 'ngắm sao', 'bầu trời đêm']},
    {'id': 'bo_bien_dem', 'label': 'Bờ biển đêm tĩnh lặng', 'domain': 'chua_lanh', 'arch': 'night_beach', 'keywords': ['bờ biển đêm', 'sóng đêm']},
    {'id': 'nha_ga_metro', 'label': 'Đường hầm tàu điện ngầm', 'domain': 'cong_nghe', 'arch': 'metro_tunnel', 'keywords': ['nhà ga metro', 'đường hầm']},
    {'id': 'hanh_lang_chung_cu', 'label': 'Hành lang chung cư khuya', 'domain': 'cong_nghe', 'arch': 'corridor', 'keywords': ['hành lang chung cư', 'cửa đóng kín']},
    {'id': 'cua_kinh_toa_nha', 'label': 'Cửa kính tòa nhà cao tầng', 'domain': 'tai_chinh', 'arch': 'balcony_city', 'keywords': ['cửa kính tòa nhà', 'tầng cao']},
    {'id': 'goc_pho_den_vang', 'label': 'Góc phố đèn vàng', 'domain': 'ky_luat', 'arch': 'street_corner', 'keywords': ['góc phố đèn vàng', 'phố vắng']},
    {'id': 'thu_vien_co', 'label': 'Thư viện gỗ cổ điển', 'domain': 'tai_chinh', 'arch': 'library', 'keywords': ['thư viện cổ', 'tri thức']},
    {'id': 'phong_ve_tranh', 'label': 'Xưởng vẽ tĩnh lặng đêm', 'domain': 'sang_tao', 'arch': 'atelier_canvas', 'keywords': ['phòng vẽ tranh', 'giá vẽ']},
    {'id': 'san_khau_trong', 'label': 'Khán phòng trống sau giờ diễn', 'domain': 'khoi_nghiep', 'arch': 'stage_spotlight', 'keywords': ['sân khấu trống', 'sau giờ diễn']},
]

# 15 biến thể không khí / ánh sáng / góc máy có tham số render thực sự
VARIANTS: List[Dict[str, Any]] = [
    {'id': 'tinh_lang', 'label': 'Tĩnh lặng', 'depth': 1.00, 'rain': 0.0, 'stars': 0.45, 'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35},
    {'id': 'ho_phach', 'label': 'Ánh hổ phách', 'depth': 1.05, 'rain': 0.0, 'stars': 0.35, 'fog': 0.20, 'reflect': 0.1, 'grid': 0.9, 'spot': 0.65},
    {'id': 'trang_xanh', 'label': 'Trăng xanh lạnh', 'depth': 1.08, 'rain': 0.0, 'stars': 0.70, 'fog': 0.28, 'reflect': 0.2, 'grid': 0.8, 'spot': 0.45},
    {'id': 'mua_kinh', 'label': 'Mưa đêm rơi nhẹ', 'depth': 1.00, 'rain': 1.0, 'stars': 0.15, 'fog': 0.32, 'reflect': 0.35, 'grid': 0.95, 'spot': 0.40},
    {'id': 'suong_khuya', 'label': 'Sương mù dày', 'depth': 0.96, 'rain': 0.0, 'stars': 0.25, 'fog': 0.72, 'reflect': 0.15, 'grid': 0.70, 'spot': 0.50},
    {'id': 'goc_rong', 'label': 'Góc rộng sâu', 'depth': 1.32, 'rain': 0.0, 'stars': 0.50, 'fog': 0.22, 'reflect': 0.0, 'grid': 1.25, 'spot': 0.30},
    {'id': 'can_trung_tam', 'label': 'Cận trung tâm', 'depth': 0.78, 'rain': 0.0, 'stars': 0.40, 'fog': 0.18, 'reflect': 0.1, 'grid': 0.85, 'spot': 0.55},
    {'id': 'nguoc_sang', 'label': 'Ngược sáng viền', 'depth': 1.12, 'rain': 0.0, 'stars': 0.30, 'fog': 0.42, 'reflect': 0.25, 'grid': 0.75, 'spot': 0.90},
    {'id': 'bui_sao', 'label': 'Bụi sao dày đặc', 'depth': 1.04, 'rain': 0.0, 'stars': 1.00, 'fog': 0.18, 'reflect': 0.0, 'grid': 0.90, 'spot': 0.40},
    {'id': 'bong_dai', 'label': 'Bóng đổ dài', 'depth': 1.18, 'rain': 0.0, 'stars': 0.35, 'fog': 0.25, 'reflect': 0.45, 'grid': 1.05, 'spot': 0.70},
    {'id': 'nhip_neon', 'label': 'Nhịp neon mạch điện', 'depth': 1.06, 'rain': 0.25, 'stars': 0.40, 'fog': 0.20, 'reflect': 0.30, 'grid': 1.35, 'spot': 0.60},
    {'id': 'chan_troi', 'label': 'Chân trời tối giản', 'depth': 1.25, 'rain': 0.0, 'stars': 0.65, 'fog': 0.30, 'reflect': 0.15, 'grid': 0.60, 'spot': 0.45},
    {'id': 'phan_chieu', 'label': 'Sàn phản chiếu', 'depth': 1.02, 'rain': 0.15, 'stars': 0.45, 'fog': 0.24, 'reflect': 0.85, 'grid': 1.10, 'spot': 0.50},
    {'id': 'den_don_doc', 'label': 'Đèn đơn độc rọi đỉnh', 'depth': 0.94, 'rain': 0.0, 'stars': 0.20, 'fog': 0.36, 'reflect': 0.10, 'grid': 0.65, 'spot': 1.00},
    {'id': 'binh_minh', 'label': 'Ánh sáng cuối đêm', 'depth': 1.10, 'rain': 0.0, 'stars': 0.55, 'fog': 0.38, 'reflect': 0.20, 'grid': 0.85, 'spot': 0.80},
]

# 6 bảng màu neon
ACCENTS: List[Dict[str, str]] = [
    {'id': 'amber_cyan', 'name': 'Vàng Hổ Phách & Xanh Băng', 'bg': '#000000', 'wire': 'rgba(226,232,240,0.46)', 'wire_dim': 'rgba(148,163,184,0.22)', 'primary': '#eab308', 'secondary': '#38bdf8', 'pink': '#ec4899', 'danger': '#ef4444', 'glow': 'rgba(234,179,8,0.28)', 'text': '#f8fafc', 'muted': '#cbd5e1'},
    {'id': 'violet_ice', 'name': 'Tím Đêm & Xanh Băng', 'bg': '#03030a', 'wire': 'rgba(216,180,254,0.38)', 'wire_dim': 'rgba(167,139,250,0.18)', 'primary': '#a78bfa', 'secondary': '#67e8f9', 'pink': '#f472b6', 'danger': '#fb7185', 'glow': 'rgba(167,139,250,0.30)', 'text': '#f8fafc', 'muted': '#cbd5e1'},
    {'id': 'crimson_gold', 'name': 'Đỏ Điện Ảnh & Vàng Kim', 'bg': '#050204', 'wire': 'rgba(248,250,252,0.34)', 'wire_dim': 'rgba(244,63,94,0.16)', 'primary': '#f59e0b', 'secondary': '#fb7185', 'pink': '#f43f5e', 'danger': '#ef4444', 'glow': 'rgba(245,158,11,0.26)', 'text': '#fff7ed', 'muted': '#fed7aa'},
    {'id': 'emerald_mint', 'name': 'Xanh Ngọc & Bạc Hà', 'bg': '#010605', 'wire': 'rgba(209,250,229,0.36)', 'wire_dim': 'rgba(52,211,153,0.16)', 'primary': '#34d399', 'secondary': '#38bdf8', 'pink': '#fbbf24', 'danger': '#f87171', 'glow': 'rgba(52,211,153,0.26)', 'text': '#f0fdf4', 'muted': '#bbf7d0'},
    {'id': 'monochrome_gold', 'name': 'Tối Giản Trắng & Vàng Ấm', 'bg': '#000000', 'wire': 'rgba(255,255,255,0.44)', 'wire_dim': 'rgba(255,255,255,0.18)', 'primary': '#fde047', 'secondary': '#e2e8f0', 'pink': '#fbbf24', 'danger': '#ef4444', 'glow': 'rgba(253,224,71,0.24)', 'text': '#ffffff', 'muted': '#d4d4d8'},
    {'id': 'cobalt_rose', 'name': 'Xanh Coban & Hồng Sương', 'bg': '#02040a', 'wire': 'rgba(191,219,254,0.40)', 'wire_dim': 'rgba(96,165,250,0.18)', 'primary': '#60a5fa', 'secondary': '#f472b6', 'pink': '#fb7185', 'danger': '#ef4444', 'glow': 'rgba(96,165,250,0.28)', 'text': '#eff6ff', 'muted': '#bfdbfe'},
]

# 24 đồ họa ẩn dụ neon chuyển động
METAPHORS: List[Dict[str, str]] = [
    {'id': 'con_lac', 'label': 'Con lắc nhị nguyên'},
    {'id': 'dau_x', 'label': 'Dấu X gạch bỏ lý do'},
    {'id': 'thanh_nang_luong', 'label': 'Thanh năng lượng cạn dần'},
    {'id': 'so_sanh', 'label': 'So sánh đối chiếu 2 khái niệm'},
    {'id': 'dien_thoai_dem', 'label': 'Điện thoại sáng lúc 0:00'},
    {'id': 'ban_co', 'label': 'Bàn cờ bế tắc & thu hồi'},
    {'id': 'khoi_lap_phuong', 'label': 'Khối lập phương danh dự sống'},
    {'id': 'cua_anh_sang', 'label': 'Cánh cửa ánh sáng cuối hành lang'},
    {'id': 'can_bang', 'label': 'Cán cân tâm lý nghiêng lệch'},
    {'id': 'vong_lap', 'label': 'Vòng lặp thói quen vô tận'},
    {'id': 'do_thi_song', 'label': 'Đồ thị sóng cảm xúc'},
    {'id': 'la_ban', 'label': 'La bàn tìm lại phương hướng'},
    {'id': 'dong_ho_cat', 'label': 'Đồng hồ cát thời gian'},
    {'id': 'mat_na', 'label': 'Mặt nạ & bản thể thật'},
    {'id': 'cau_noi', 'label': 'Cây cầu nối bị đứt gãy'},
    {'id': 'nhiet_ke_cam_xuc', 'label': 'Nhiệt kế cảm xúc dâng cao'},
    {'id': 'ngon_nen', 'label': 'Ngọn nến nhỏ trong bóng đêm'},
    {'id': 'chiec_long', 'label': 'Chiếc lồng vô hình mở cửa'},
    {'id': 'tam_guong', 'label': 'Tấm gương đối thoại nội tâm'},
    {'id': 'cuon_so_thoi_gian', 'label': 'Cuốn sổ thời gian lật trang'},
    {'id': 'con_duong_re_nhanh', 'label': 'Ngã rẽ hai con đường'},
    {'id': 'vien_pin', 'label': 'Viên pin năng lượng cạn'},
    {'id': 'tin_nhan_chua_gui', 'label': 'Tin nhắn gõ rồi lại xóa'},
    {'id': 'ngoi_nha_noi_tam', 'label': 'Ngôi nhà nội tâm sáng đèn'},
]


def _check_unique(items: List[Dict[str, Any]], name: str) -> None:
    ids = [x['id'] for x in items]
    if len(ids) != len(set(ids)):
        raise AssertionError(f'Trùng ID trong {name}!')


def _build_payload() -> Dict[str, Any]:
    _check_unique(DOMAINS, 'DOMAINS')
    _check_unique(BASE_SCENES, 'BASE_SCENES')
    _check_unique(VARIANTS, 'VARIANTS')
    _check_unique(ACCENTS, 'ACCENTS')
    _check_unique(METAPHORS, 'METAPHORS')
    total = len(BASE_SCENES) * len(VARIANTS) * len(ACCENTS)
    return {
        'version': 1,
        'base_count': len(BASE_SCENES),
        'variant_count': len(VARIANTS),
        'accent_count': len(ACCENTS),
        'domain_count': len(DOMAINS),
        'metaphor_count': len(METAPHORS),
        'total_scenes': total,
        'domains': DOMAINS,
        'base_scenes': BASE_SCENES,
        'variants': VARIANTS,
        'accents': ACCENTS,
        'metaphors': METAPHORS,
    }


def _render_ts(data: Dict[str, Any]) -> str:
    return (
        '// AUTO-GENERATED by scripts/build_philosophy_catalog.py — DO NOT EDIT MANUALLY.\n'
        'export interface PhilosophyDomain { id: string; label: string; }\n'
        'export interface PhilosophyBaseScene { id: string; label: string; domain: string; arch: string; keywords: string[]; }\n'
        'export interface PhilosophyVariant { id: string; label: string; depth: number; rain: number; stars: number; fog: number; reflect: number; grid: number; spot: number; }\n'
        'export interface PhilosophyAccent { id: string; name: string; bg: string; wire: string; wire_dim: string; primary: string; secondary: string; pink: string; danger: string; glow: string; text: string; muted: string; }\n'
        'export interface PhilosophyMetaphor { id: string; label: string; }\n'
        'export interface ExpandedPhilosophyScene { id: string; baseId: string; variantId: string; accentId: string; label: string; domain: string; arch: string; variantLabel: string; accentName: string; accentPrimary: string; }\n\n'
        f"export const PHILOSOPHY_TOTAL_SCENES = {data['total_scenes']};\n"
        f"export const PHILOSOPHY_BASE_COUNT = {data['base_count']};\n"
        f"export const PHILOSOPHY_VARIANT_COUNT = {data['variant_count']};\n"
        f"export const PHILOSOPHY_ACCENT_COUNT = {data['accent_count']};\n"
        f"export const PHILOSOPHY_METAPHOR_COUNT = {data['metaphor_count']};\n\n"
        f"export const PHILOSOPHY_DOMAINS: PhilosophyDomain[] = {json.dumps(data['domains'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_BASE_SCENES: PhilosophyBaseScene[] = {json.dumps(data['base_scenes'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_VARIANTS: PhilosophyVariant[] = {json.dumps(data['variants'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_ACCENTS: PhilosophyAccent[] = {json.dumps(data['accents'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_METAPHORS: PhilosophyMetaphor[] = {json.dumps(data['metaphors'], ensure_ascii=False, indent=2)};\n\n"
        'export function expandPhilosophyScenes(): ExpandedPhilosophyScene[] {\n'
        '  const out: ExpandedPhilosophyScene[] = [];\n'
        '  for (const b of PHILOSOPHY_BASE_SCENES) {\n'
        '    for (const v of PHILOSOPHY_VARIANTS) {\n'
        '      for (const a of PHILOSOPHY_ACCENTS) {\n'
        '        out.push({\n'
        '          id: `${b.id}__${v.id}__${a.id}`,\n'
        '          baseId: b.id,\n'
        '          variantId: v.id,\n'
        '          accentId: a.id,\n'
        '          label: `${b.label} · ${v.label}`,\n'
        '          domain: b.domain,\n'
        '          arch: b.arch,\n'
        '          variantLabel: v.label,\n'
        '          accentName: a.name,\n'
        '          accentPrimary: a.primary,\n'
        '        });\n'
        '      }\n'
        '    }\n'
        '  }\n'
        '  return out;\n'
        '}\n'
    )


def main() -> int:
    check_mode = '--check' in sys.argv[1:]
    data = _build_payload()
    json_txt = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    ts_txt = _render_ts(data)

    if CJK_RE.search(json_txt) or CJK_RE.search(ts_txt):
        print('[FAIL] Phát hiện ký tự CJK trong philosophy catalog!', file=sys.stderr)
        return 1
    if data['total_scenes'] < 3600 or data['metaphor_count'] < 24:
        print(f'[FAIL] Catalog chưa đạt quy mô tối thiểu: {data}', file=sys.stderr)
        return 1

    if check_mode:
        if not OUT_JSON.is_file() or not OUT_TS.is_file():
            print('[FAIL] Thiếu file catalog Triết Lý Neon. Hãy chạy python scripts/build_philosophy_catalog.py', file=sys.stderr)
            return 1
        cur_j = OUT_JSON.read_text(encoding='utf-8')
        cur_t = OUT_TS.read_text(encoding='utf-8')
        if cur_j != json_txt or cur_t != ts_txt:
            print('[FAIL] Philosophy catalog lệch đồng bộ. Hãy chạy lại scripts/build_philosophy_catalog.py', file=sys.stderr)
            return 1
        print(f"[build_philosophy_catalog] OK: {data['total_scenes']} expanded scenes ({data['base_count']} base × {data['variant_count']} variants × {data['accent_count']} accents), {data['metaphor_count']} metaphors, {data['domain_count']} domains (0 CJK, 0 duplicates).")
        return 0

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_TS.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json_txt, encoding='utf-8')
    OUT_TS.write_text(ts_txt, encoding='utf-8')
    print(f"[OK] Đã xuất {data['total_scenes']} bối cảnh + {data['metaphor_count']} ẩn dụ -> {OUT_JSON} & {OUT_TS}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
