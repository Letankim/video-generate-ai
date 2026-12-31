# -*- coding: utf-8 -*-
"""Sinh & kiểm tra danh mục 14.400+ bối cảnh wireframe, 48 ẩn dụ × 6 kiểu, 24 nhân vật × 12 phụ kiện × 16 tư thế × 12 vị trí cho Triết Lý Studio.

Quy mô:
- 20 lĩnh vực đời sống & tâm lý (`DOMAINS`)
- 100 kiến trúc wireframe 1 điểm tụ gốc thuộc 44 họ hình học vẽ riêng (`BASE_SCENES`)
- 18 biến thể khí quyển / ánh sáng / góc máy (`VARIANTS`)
- 8 bảng màu chủ đạo (`ACCENTS`)
=> 100 × 18 × 8 = 14.400 bối cảnh wireframe duy nhất!
- 48 đồ họa ẩn dụ chuyển động (`METAPHORS`) × 6 kiểu hiển thị (`METAPHOR_STYLES`) × 8 màu = 2.304 biến thể
- 24 nhân vật (`OUTFITS`) × 12 phụ kiện (`ACCESSORIES`) × 16 tư thế (`POSES`) = 4.608 cấu hình nhân vật (× 12 vị trí dàn dựng `POSITIONS` = 55.296 bố cục!)
=> Tổng tổ hợp thành phần hình ảnh: 21.312+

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
    {'id': 'tinh_yeu', 'label': 'Tình yêu & Gắn bó'},
    {'id': 'du_lich', 'label': 'Hành trình & Khám phá'},
    {'id': 'thien_nhien', 'label': 'Thiên nhiên & Tĩnh lặng'},
    {'id': 'do_thi', 'label': 'Đô thị & Nhịp sống'},
    {'id': 'van_hoa', 'label': 'Văn hóa & Di sản Việt'},
]

# 100 kiến trúc wireframe 1 điểm tụ gốc (44 họ hình học `arch` vẽ riêng biệt)
BASE_SCENES: List[Dict[str, Any]] = [
    # --- 40 bối cảnh gốc (giữ nguyên 100% ID để tương thích ngược) ---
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

    # --- 60 bối cảnh mở rộng (16 họ kiến trúc mới + đa dạng góc máy Việt Nam) ---
    {'id': 'hai_dang_vach_da', 'label': 'Hải đăng trên vách đá đêm', 'domain': 'thien_nhien', 'arch': 'lighthouse_cliff', 'keywords': ['hải đăng', 'vách đá', 'ánh đèn biển']},
    {'id': 'hai_dang_mua_bao', 'label': 'Hải đăng giữa màn sương mù', 'domain': 'thanh_cong', 'arch': 'lighthouse_cliff', 'keywords': ['hải đăng sương', 'dẫn đường']},
    {'id': 'deo_nui_sang_som', 'label': 'Đèo núi sương mờ bình minh', 'domain': 'du_lich', 'arch': 'mountain_pass', 'keywords': ['đèo núi', 'cung đèo', 'sương núi']},
    {'id': 'deo_nui_hoang_hon', 'label': 'Đường đèo Tây Bắc chiều buông', 'domain': 'thien_nhien', 'arch': 'mountain_pass', 'keywords': ['đèo tây bắc', 'núi rừng']},
    {'id': 'thap_dong_ho_co', 'label': 'Tháp đồng hồ cổ lúc nửa đêm', 'domain': 'thoi_gian', 'arch': 'clock_tower', 'keywords': ['tháp đồng hồ', 'mặt đồng hồ lớn']},
    {'id': 'quang_truong_dong_ho', 'label': 'Quảng trường dưới tháp thời gian', 'domain': 'triet_hoc', 'arch': 'clock_tower', 'keywords': ['quảng trường đồng hồ', 'chờ đợi']},
    {'id': 'vom_nha_tho_co', 'label': 'Vòm đá cổ đón tia sáng', 'domain': 'van_hoa', 'arch': 'cathedral_arch', 'keywords': ['vòm đá', 'cửa vòm cao', 'thánh đường']},
    {'id': 'hanh_lang_vom_sang', 'label': 'Hành lang vòm đá tĩnh mịch', 'domain': 'tam_ly', 'arch': 'cathedral_arch', 'keywords': ['hành lang vòm', 'cột đá']},
    {'id': 'con_hem_mua_dem', 'label': 'Con hẻm nhỏ Sài Gòn đêm mưa', 'domain': 'do_thi', 'arch': 'rain_alley', 'keywords': ['con hẻm mưa', 'hẻm nhỏ', 'đêm sài gòn']},
    {'id': 'ngo_nho_ha_noi_khuya', 'label': 'Ngõ nhỏ Hà Nội khuya vắng', 'domain': 'van_hoa', 'arch': 'rain_alley', 'keywords': ['ngõ nhỏ hà nội', 'ngõ khuya']},
    {'id': 'cua_khoi_hanh_san_bay', 'label': 'Cửa khởi hành sân bay đêm', 'domain': 'du_lich', 'arch': 'airport_gate', 'keywords': ['sân bay đêm', 'cửa khởi hành', 'chuyến bay']},
    {'id': 'sanh_cho_chuyen_bay', 'label': 'Sảnh chờ chuyến bay muộn', 'domain': 'tinh_yeu', 'arch': 'airport_gate', 'keywords': ['sảnh chờ', 'chia tay sân bay']},
    {'id': 'vong_quay_dem_vang', 'label': 'Vòng quay mặt trời đêm vắng', 'domain': 'tuoi_tre', 'arch': 'ferris_wheel', 'keywords': ['vòng quay', 'công viên đêm']},
    {'id': 'vong_quay_ben_song', 'label': 'Vòng quay ánh sáng ven sông', 'domain': 'tinh_yeu', 'arch': 'ferris_wheel', 'keywords': ['vòng quay ven sông', 'hoài niệm']},
    {'id': 'cau_kinh_tren_may', 'label': 'Cầu kính nối hai tòa tháp', 'domain': 'tai_chinh', 'arch': 'sky_bridge', 'keywords': ['cầu kính', 'nối hai tòa nhà']},
    {'id': 'cau_treo_thanh_pho', 'label': 'Cầu đi bộ trên cao ban đêm', 'domain': 'do_thi', 'arch': 'sky_bridge', 'keywords': ['cầu đi bộ', 'trên cao']},
    {'id': 'doi_cat_dem_sao', 'label': 'Đồi cát lặng dưới bầu trời sao', 'domain': 'thien_nhien', 'arch': 'desert_dunes', 'keywords': ['đồi cát', 'sa mạc đêm', 'gió cát']},
    {'id': 'trien_cat_hoang_hon', 'label': 'Triền cát vàng mênh mông', 'domain': 'du_lich', 'arch': 'desert_dunes', 'keywords': ['triền cát', 'cô đơn giữa trời']},
    {'id': 'duong_mon_rung_thong', 'label': 'Đường mòn rừng thông Đà Lạt', 'domain': 'thien_nhien', 'arch': 'forest_path', 'keywords': ['rừng thông', 'đà lạt', 'đường mòn']},
    {'id': 'rung_thong_suong_som', 'label': 'Rừng thông chìm trong sương sớm', 'domain': 'chua_lanh', 'arch': 'forest_path', 'keywords': ['thông reo', 'sương sớm']},
    {'id': 'cau_go_ben_ho', 'label': 'Cầu gỗ nhô ra mặt hồ đêm', 'domain': 'chua_lanh', 'arch': 'lake_dock', 'keywords': ['cầu gỗ', 'mặt hồ tĩnh', 'bến hồ']},
    {'id': 'ben_thuyen_ho_tinh', 'label': 'Bến thuyền mặt hồ lặng sóng', 'domain': 'thien_nhien', 'arch': 'lake_dock', 'keywords': ['bến thuyền', 'hồ sương']},
    {'id': 'san_chua_tinh_tam', 'label': 'Sân chùa cổ dưới bóng trăng', 'domain': 'van_hoa', 'arch': 'pagoda_courtyard', 'keywords': ['sân chùa', 'mái cong', 'tĩnh tâm']},
    {'id': 'cong_tam_quan_dem', 'label': 'Cổng tam quan lặng gió khuya', 'domain': 'van_hoa', 'arch': 'pagoda_courtyard', 'keywords': ['tam quan', 'di sản việt']},
    {'id': 'dai_thien_van_dem', 'label': 'Đài thiên văn mở mái vòm', 'domain': 'cong_nghe', 'arch': 'observatory_dome', 'keywords': ['đài thiên văn', 'mái vòm sao', 'vũ trụ']},
    {'id': 'vom_kinh_ngam_thien_ha', 'label': 'Vòm kính quan sát bầu trời', 'domain': 'triet_hoc', 'arch': 'observatory_dome', 'keywords': ['thiên hà', 'kính thiên văn']},
    {'id': 'nha_kinh_uon_cay', 'label': 'Nhà kính trồng cây ban đêm', 'domain': 'chua_lanh', 'arch': 'greenhouse_glass', 'keywords': ['nhà kính', 'vườn ươm', 'chậm rãi']},
    {'id': 'vuon_kinh_mua_roi', 'label': 'Vườn kính nghe tiếng mưa rơi', 'domain': 'tinh_yeu', 'arch': 'greenhouse_glass', 'keywords': ['vườn kính', 'hơi ấm']},
    {'id': 'thang_may_kinh_dem', 'label': 'Thang máy kính lên tầng cao', 'domain': 'su_nghiep', 'arch': 'elevator_glass', 'keywords': ['thang máy kính', 'đi lên', 'tầng 40']},
    {'id': 'cabin_kinh_giua_pho', 'label': 'Khoang kính nhìn xuống thành phố', 'domain': 'khoi_nghiep', 'arch': 'elevator_glass', 'keywords': ['khoang kính', 'nhìn xuống phố']},
    {'id': 'pho_den_long_hoi_an', 'label': 'Phố đèn lồng Hội An tĩnh lặng', 'domain': 'van_hoa', 'arch': 'lantern_street', 'keywords': ['đèn lồng', 'hội an', 'phố cổ']},
    {'id': 'con_pho_long_den_dem', 'label': 'Con phố lồng đèn sau cơn mưa', 'domain': 'tinh_yeu', 'arch': 'lantern_street', 'keywords': ['lồng đèn đêm', 'phố xưa']},
    {'id': 'san_khau_nhac_acoustic', 'label': 'Sân khấu nhạc mộc một chiếc ghế', 'domain': 'sang_tao', 'arch': 'stage_spotlight', 'keywords': ['acoustic', 'ghế đơn', 'ánh rọi']},
    {'id': 'hanh_lang_bao_tang', 'label': 'Hành lang bảo tàng tĩnh lặng', 'domain': 'van_hoa', 'arch': 'mirror_hall', 'keywords': ['bảo tàng', 'khung tranh', 'ký ức']},
    {'id': 'duong_ham_anh_sang', 'label': 'Đường hầm dẫn tới ánh sáng', 'domain': 'thanh_cong', 'arch': 'metro_tunnel', 'keywords': ['đường hầm ánh sáng', 'thoát ra']},
    {'id': 'quan_tra_cua_kinh', 'label': 'Quán trà nhìn qua khung kính', 'domain': 'gia_dinh', 'arch': 'cafe_night', 'keywords': ['quán trà', 'khung kính', 'tâm sự']},
    {'id': 'ban_cong_chung_cu_mua', 'label': 'Ban công chung cư đêm mưa', 'domain': 'tinh_yeu', 'arch': 'balcony_city', 'keywords': ['ban công mưa', 'nhìn mưa']},
    {'id': 'goc_nha_tro_nho', 'label': 'Căn phòng trọ đèn vàng nhỏ', 'domain': 'tuoi_tre', 'arch': 'empty_room', 'keywords': ['phòng trọ', 'tuổi hai mươi']},
    {'id': 'ban_soan_nhac_khuya', 'label': 'Góc bàn sáng tác nửa đêm', 'domain': 'sang_tao', 'arch': 'midnight_desk', 'keywords': ['bàn sáng tác', 'bản thảo']},
    {'id': 'cua_so_tau_hoa', 'label': 'Ô cửa sổ tàu hỏa chạy đêm', 'domain': 'du_lich', 'arch': 'rain_window', 'keywords': ['cửa sổ tàu hỏa', 'đi xa']},
    {'id': 'dai_lo_den_duong_dai', 'label': 'Đại lộ đêm dài vắng xe', 'domain': 'do_thi', 'arch': 'star_road', 'keywords': ['đại lộ đêm', 'đèn vàng dài']},
    {'id': 'ben_pha_cuoi_ngay', 'label': 'Bến phà sông lớn cuối chiều', 'domain': 'du_lich', 'arch': 'pier_fog', 'keywords': ['bến phà', 'qua sông']},
    {'id': 'khu_tu_hoc_dem', 'label': 'Góc thư viện tự học lúc 23h', 'domain': 'ky_luat', 'arch': 'library', 'keywords': ['tự học đêm', 'giữ kỷ luật']},
    {'id': 'phong_tu_van_tam_ly', 'label': 'Căn phòng tĩnh để lắng nghe', 'domain': 'tam_ly', 'arch': 'midnight_lounge', 'keywords': ['lắng nghe', 'phòng đối thoại']},
    {'id': 'cong_truong_ban_dem', 'label': 'Khung nhà thép dưới đèn công trường', 'domain': 'khoi_nghiep', 'arch': 'bridge_overpass', 'keywords': ['công trường đêm', 'xây nền móng']},
    {'id': 'ham_xe_vang_lang', 'label': 'Góc hầm xe trước giờ về nhà', 'domain': 'su_nghiep', 'arch': 'underground_garage', 'keywords': ['về nhà muộn', 'ngồi yên trong xe']},
    {'id': 'vuon_cay_san_thuong', 'label': 'Góc sân thượng gió lùa', 'domain': 'ranh_gioi', 'arch': 'rooftop', 'keywords': ['gió sân thượng', 'thở dài']},
    {'id': 'phong_podcast_mot_minh', 'label': 'Phòng ghi âm podcast một mình', 'domain': 'cong_nghe', 'arch': 'studio_mic', 'keywords': ['ghi âm một mình', 'podcast đêm']},
    {'id': 'dong_co_may_tinh_dem', 'label': 'Bàn lập trình viên rạng sáng', 'domain': 'cong_nghe', 'arch': 'midnight_desk', 'keywords': ['rạng sáng', 'màn hình sáng']},
    {'id': 'rap_hat_cu_vang', 'label': 'Hàng ghế gỗ khán phòng xưa', 'domain': 'van_hoa', 'arch': 'cinema_empty', 'keywords': ['rạp hát xưa', 'ghế gỗ']},
    {'id': 'hanh_lang_khach_san', 'label': 'Hành lang dài khách sạn đêm', 'domain': 'du_lich', 'arch': 'corridor', 'keywords': ['hành lang khách sạn', 'chuyến công tác']},
    {'id': 'bien_chieu_thuy_trieu', 'label': 'Bờ biển thủy triều xuống thấp', 'domain': 'thien_nhien', 'arch': 'night_beach', 'keywords': ['thủy triều', 'dấu chân cát']},
    {'id': 'con_duong_doc_suong', 'label': 'Con đường dốc giữa đồi mù sương', 'domain': 'ky_luat', 'arch': 'mountain_pass', 'keywords': ['con đường dốc', 'leo từng bước']},
    {'id': 'san_ga_cuoi_tuyen', 'label': 'Sân ga cuối tuyến lúc rạng đông', 'domain': 'thoi_gian', 'arch': 'train_station', 'keywords': ['cuối tuyến', 'rạng đông']},
    {'id': 'goc_pho_mua_roi', 'label': 'Góc phố đèn giao thông nhấp nháy', 'domain': 'do_thi', 'arch': 'street_corner', 'keywords': ['đèn giao thông', 'phố khuya']},
    {'id': 'khoang_phong_ho_so', 'label': 'Phòng lưu trữ hồ sơ cũ', 'domain': 'tai_chinh', 'arch': 'hospital_corridor', 'keywords': ['hồ sơ cũ', 'nhìn lại']},
    {'id': 'xuong_gom_tinh_lang', 'label': 'Xưởng gốm tĩnh lặng ánh trăng', 'domain': 'sang_tao', 'arch': 'atelier_canvas', 'keywords': ['xưởng gốm', 'chậm rãi tạo hình']},
    {'id': 'doi_co_ngam_may', 'label': 'Đỉnh đồi cỏ nghe gió đêm', 'domain': 'tinh_yeu', 'arch': 'starlit_hill', 'keywords': ['đồi cỏ', 'bầu trời rộng']},
    {'id': 'loi_vao_rung_truc', 'label': 'Lối đi giữa hai hàng trúc cao', 'domain': 'triet_hoc', 'arch': 'bamboo_wind', 'keywords': ['lối đi rừng trúc', 'an yên']},
    {'id': 'cong_vien_sang_muon', 'label': 'Lối đi công viên lá rụng đêm', 'domain': 'chua_lanh', 'arch': 'park_lamps', 'keywords': ['lối đi công viên', 'ghế trống']},
]

# 18 biến thể không khí / ánh sáng / góc máy có tham số render thực sự
VARIANTS: List[Dict[str, Any]] = [
    {'id': 'tinh_lang', 'label': 'Tĩnh lặng', 'depth': 1.00, 'rain': 0.0, 'stars': 0.45, 'fog': 0.15, 'reflect': 0.0, 'grid': 1.0, 'spot': 0.35, 'snow': 0.0, 'wind': 0.0},
    {'id': 'ho_phach', 'label': 'Ánh hổ phách', 'depth': 1.05, 'rain': 0.0, 'stars': 0.35, 'fog': 0.20, 'reflect': 0.1, 'grid': 0.9, 'spot': 0.65, 'snow': 0.0, 'wind': 0.0},
    {'id': 'trang_xanh', 'label': 'Trăng xanh lạnh', 'depth': 1.08, 'rain': 0.0, 'stars': 0.70, 'fog': 0.28, 'reflect': 0.2, 'grid': 0.8, 'spot': 0.45, 'snow': 0.0, 'wind': 0.0},
    {'id': 'mua_kinh', 'label': 'Mưa đêm rơi nhẹ', 'depth': 1.00, 'rain': 1.0, 'stars': 0.15, 'fog': 0.32, 'reflect': 0.35, 'grid': 0.95, 'spot': 0.40, 'snow': 0.0, 'wind': 0.2},
    {'id': 'suong_khuya', 'label': 'Sương mù dày', 'depth': 0.96, 'rain': 0.0, 'stars': 0.25, 'fog': 0.72, 'reflect': 0.15, 'grid': 0.70, 'spot': 0.50, 'snow': 0.0, 'wind': 0.15},
    {'id': 'goc_rong', 'label': 'Góc rộng sâu', 'depth': 1.32, 'rain': 0.0, 'stars': 0.50, 'fog': 0.22, 'reflect': 0.0, 'grid': 1.25, 'spot': 0.30, 'snow': 0.0, 'wind': 0.0},
    {'id': 'can_trung_tam', 'label': 'Cận trung tâm', 'depth': 0.78, 'rain': 0.0, 'stars': 0.40, 'fog': 0.18, 'reflect': 0.1, 'grid': 0.85, 'spot': 0.55, 'snow': 0.0, 'wind': 0.0},
    {'id': 'nguoc_sang', 'label': 'Ngược sáng viền', 'depth': 1.12, 'rain': 0.0, 'stars': 0.30, 'fog': 0.42, 'reflect': 0.25, 'grid': 0.75, 'spot': 0.90, 'snow': 0.0, 'wind': 0.0},
    {'id': 'bui_sao', 'label': 'Bụi sao dày đặc', 'depth': 1.04, 'rain': 0.0, 'stars': 1.00, 'fog': 0.18, 'reflect': 0.0, 'grid': 0.90, 'spot': 0.40, 'snow': 0.0, 'wind': 0.0},
    {'id': 'bong_dai', 'label': 'Bóng đổ dài', 'depth': 1.18, 'rain': 0.0, 'stars': 0.35, 'fog': 0.25, 'reflect': 0.45, 'grid': 1.05, 'spot': 0.70, 'snow': 0.0, 'wind': 0.0},
    {'id': 'nhip_neon', 'label': 'Nhịp mạch ánh sáng', 'depth': 1.06, 'rain': 0.25, 'stars': 0.40, 'fog': 0.20, 'reflect': 0.30, 'grid': 1.35, 'spot': 0.60, 'snow': 0.0, 'wind': 0.1},
    {'id': 'chan_troi', 'label': 'Chân trời tối giản', 'depth': 1.25, 'rain': 0.0, 'stars': 0.65, 'fog': 0.30, 'reflect': 0.15, 'grid': 0.60, 'spot': 0.45, 'snow': 0.0, 'wind': 0.2},
    {'id': 'phan_chieu', 'label': 'Sàn phản chiếu', 'depth': 1.02, 'rain': 0.15, 'stars': 0.45, 'fog': 0.24, 'reflect': 0.85, 'grid': 1.10, 'spot': 0.50, 'snow': 0.0, 'wind': 0.0},
    {'id': 'den_don_doc', 'label': 'Đèn đơn độc rọi đỉnh', 'depth': 0.94, 'rain': 0.0, 'stars': 0.20, 'fog': 0.36, 'reflect': 0.10, 'grid': 0.65, 'spot': 1.00, 'snow': 0.0, 'wind': 0.0},
    {'id': 'binh_minh', 'label': 'Ánh sáng cuối đêm', 'depth': 1.10, 'rain': 0.0, 'stars': 0.55, 'fog': 0.38, 'reflect': 0.20, 'grid': 0.85, 'spot': 0.80, 'snow': 0.0, 'wind': 0.1},
    {'id': 'tuyet_roi', 'label': 'Tuyết nhẹ rơi khuya', 'depth': 1.06, 'rain': 0.0, 'stars': 0.50, 'fog': 0.34, 'reflect': 0.22, 'grid': 0.82, 'spot': 0.48, 'snow': 1.0, 'wind': 0.25},
    {'id': 'gio_cuon', 'label': 'Gió đêm lùa ngang', 'depth': 1.14, 'rain': 0.10, 'stars': 0.42, 'fog': 0.28, 'reflect': 0.12, 'grid': 0.92, 'spot': 0.44, 'snow': 0.0, 'wind': 1.0},
    {'id': 'hoang_hon_tim', 'label': 'Chạng vạng tím sẫm', 'depth': 1.20, 'rain': 0.0, 'stars': 0.62, 'fog': 0.46, 'reflect': 0.32, 'grid': 0.78, 'spot': 0.74, 'snow': 0.0, 'wind': 0.2},
]

# 8 bảng màu chủ đạo
ACCENTS: List[Dict[str, str]] = [
    {'id': 'amber_cyan', 'name': 'Vàng Hổ Phách & Xanh Băng', 'bg': '#000000', 'wire': 'rgba(226,232,240,0.46)', 'wire_dim': 'rgba(148,163,184,0.22)', 'primary': '#eab308', 'secondary': '#38bdf8', 'pink': '#ec4899', 'danger': '#ef4444', 'glow': 'rgba(234,179,8,0.28)', 'text': '#f8fafc', 'muted': '#cbd5e1'},
    {'id': 'violet_ice', 'name': 'Tím Đêm & Xanh Băng', 'bg': '#03030a', 'wire': 'rgba(216,180,254,0.38)', 'wire_dim': 'rgba(167,139,250,0.18)', 'primary': '#a78bfa', 'secondary': '#67e8f9', 'pink': '#f472b6', 'danger': '#fb7185', 'glow': 'rgba(167,139,250,0.30)', 'text': '#f8fafc', 'muted': '#cbd5e1'},
    {'id': 'crimson_gold', 'name': 'Đỏ Điện Ảnh & Vàng Kim', 'bg': '#050204', 'wire': 'rgba(248,250,252,0.34)', 'wire_dim': 'rgba(244,63,94,0.16)', 'primary': '#f59e0b', 'secondary': '#fb7185', 'pink': '#f43f5e', 'danger': '#ef4444', 'glow': 'rgba(245,158,11,0.26)', 'text': '#fff7ed', 'muted': '#fed7aa'},
    {'id': 'emerald_mint', 'name': 'Xanh Ngọc & Bạc Hà', 'bg': '#010605', 'wire': 'rgba(209,250,229,0.36)', 'wire_dim': 'rgba(52,211,153,0.16)', 'primary': '#34d399', 'secondary': '#38bdf8', 'pink': '#fbbf24', 'danger': '#f87171', 'glow': 'rgba(52,211,153,0.26)', 'text': '#f0fdf4', 'muted': '#bbf7d0'},
    {'id': 'monochrome_gold', 'name': 'Tối Giản Trắng & Vàng Ấm', 'bg': '#000000', 'wire': 'rgba(255,255,255,0.44)', 'wire_dim': 'rgba(255,255,255,0.18)', 'primary': '#fde047', 'secondary': '#e2e8f0', 'pink': '#fbbf24', 'danger': '#ef4444', 'glow': 'rgba(253,224,71,0.24)', 'text': '#ffffff', 'muted': '#d4d4d8'},
    {'id': 'cobalt_rose', 'name': 'Xanh Coban & Hồng Sương', 'bg': '#02040a', 'wire': 'rgba(191,219,254,0.40)', 'wire_dim': 'rgba(96,165,250,0.18)', 'primary': '#60a5fa', 'secondary': '#f472b6', 'pink': '#fb7185', 'danger': '#ef4444', 'glow': 'rgba(96,165,250,0.28)', 'text': '#eff6ff', 'muted': '#bfdbfe'},
    {'id': 'sunset_copper', 'name': 'Đồng Hoàng Hôn & Xanh Đá', 'bg': '#070302', 'wire': 'rgba(254,215,170,0.36)', 'wire_dim': 'rgba(234,88,12,0.16)', 'primary': '#fb923c', 'secondary': '#7dd3fc', 'pink': '#f472b6', 'danger': '#ef4444', 'glow': 'rgba(251,146,60,0.28)', 'text': '#fff7ed', 'muted': '#fed7aa'},
    {'id': 'jade_ivory', 'name': 'Ngọc Bích & Trắng Ngà', 'bg': '#020606', 'wire': 'rgba(241,245,249,0.38)', 'wire_dim': 'rgba(45,212,191,0.16)', 'primary': '#2dd4bf', 'secondary': '#fef3c7', 'pink': '#fda4af', 'danger': '#fb7185', 'glow': 'rgba(45,212,191,0.25)', 'text': '#f8fafc', 'muted': '#ccfbf1'},
]

# 48 đồ họa ẩn dụ chuyển động (giữ nguyên 24 gốc + 24 mới)
METAPHORS: List[Dict[str, str]] = [
    {'id': 'con_lac', 'label': 'Con lắc nhị nguyên', 'group': 'Tâm lý'},
    {'id': 'dau_x', 'label': 'Dấu X gạch bỏ lý do', 'group': 'Tâm lý'},
    {'id': 'thanh_nang_luong', 'label': 'Thanh năng lượng cạn dần', 'group': 'Năng lượng'},
    {'id': 'so_sanh', 'label': 'So sánh đối chiếu 2 khái niệm', 'group': 'Tư duy'},
    {'id': 'dien_thoai_dem', 'label': 'Điện thoại sáng lúc 0:00', 'group': 'Đêm khuya'},
    {'id': 'ban_co', 'label': 'Bàn cờ bế tắc & thu hồi', 'group': 'Chiến lược'},
    {'id': 'khoi_lap_phuong', 'label': 'Khối lập phương danh dự sống', 'group': 'Triết học'},
    {'id': 'cua_anh_sang', 'label': 'Cánh cửa ánh sáng cuối hành lang', 'group': 'Chữa lành'},
    {'id': 'can_bang', 'label': 'Cán cân tâm lý nghiêng lệch', 'group': 'Tư duy'},
    {'id': 'vong_lap', 'label': 'Vòng lặp thói quen vô tận', 'group': 'Kỷ luật'},
    {'id': 'do_thi_song', 'label': 'Đồ thị sóng cảm xúc', 'group': 'Tâm lý'},
    {'id': 'la_ban', 'label': 'La bàn tìm lại phương hướng', 'group': 'Hành trình'},
    {'id': 'dong_ho_cat', 'label': 'Đồng hồ cát thời gian', 'group': 'Thời gian'},
    {'id': 'mat_na', 'label': 'Mặt nạ & bản thể thật', 'group': 'Tâm lý'},
    {'id': 'cau_noi', 'label': 'Cây cầu nối bị đứt gãy', 'group': 'Kết nối'},
    {'id': 'nhiet_ke_cam_xuc', 'label': 'Nhiệt kế cảm xúc dâng cao', 'group': 'Năng lượng'},
    {'id': 'ngon_nen', 'label': 'Ngọn nến nhỏ trong bóng đêm', 'group': 'Chữa lành'},
    {'id': 'chiec_long', 'label': 'Chiếc lồng vô hình mở cửa', 'group': 'Tự do'},
    {'id': 'tam_guong', 'label': 'Tấm gương đối thoại nội tâm', 'group': 'Tâm lý'},
    {'id': 'cuon_so_thoi_gian', 'label': 'Cuốn sổ thời gian lật trang', 'group': 'Thời gian'},
    {'id': 'con_duong_re_nhanh', 'label': 'Ngã rẽ hai con đường', 'group': 'Hành trình'},
    {'id': 'vien_pin', 'label': 'Viên pin năng lượng cạn', 'group': 'Năng lượng'},
    {'id': 'tin_nhan_chua_gui', 'label': 'Tin nhắn gõ rồi lại xóa', 'group': 'Đêm khuya'},
    {'id': 'ngoi_nha_noi_tam', 'label': 'Ngôi nhà nội tâm sáng đèn', 'group': 'Chữa lành'},

    # --- 24 ẩn dụ mới vẽ chuyển động thật ---
    {'id': 'canh_chim', 'label': 'Đôi cánh chim sải bay', 'group': 'Tự do'},
    {'id': 'chiec_thuyen', 'label': 'Chiếc thuyền giấy giữa sóng', 'group': 'Hành trình'},
    {'id': 'ngon_hai_dang', 'label': 'Ngọn hải đăng quét ánh sáng', 'group': 'Hành trình'},
    {'id': 'trai_tim_han_gan', 'label': 'Trái tim rạn nứt hàn gắn', 'group': 'Chữa lành'},
    {'id': 'chiec_chia_khoa', 'label': 'Chiếc chìa khóa mở khóa lòng', 'group': 'Tự do'},
    {'id': 'chiec_o_mua', 'label': 'Chiếc ô che cơn mưa đêm', 'group': 'Chữa lành'},
    {'id': 'banh_rang', 'label': 'Bánh răng vận hành chậm lại', 'group': 'Kỷ luật'},
    {'id': 'dam_may_mua', 'label': 'Đám mây mưa tan dần', 'group': 'Tâm lý'},
    {'id': 'mat_troi_moc', 'label': 'Mặt trời nhô khỏi đường chân trời', 'group': 'Hy vọng'},
    {'id': 'bong_den_sang', 'label': 'Bóng đèn bừng sáng ý tưởng', 'group': 'Tư duy'},
    {'id': 'chiec_ghe_trong', 'label': 'Chiếc ghế trống dưới đèn rọi', 'group': 'Kết nối'},
    {'id': 'con_duong_doc', 'label': 'Bậc thang dốc đi lên từng bước', 'group': 'Kỷ luật'},
    {'id': 'vong_tron_an_toan', 'label': 'Bước ra khỏi vùng an toàn', 'group': 'Tự do'},
    {'id': 'giot_nuoc_tran', 'label': 'Giọt nước tràn khỏi ly đầy', 'group': 'Tâm lý'},
    {'id': 'canh_cua_xoay', 'label': 'Cánh cửa xoay quay lại điểm cũ', 'group': 'Chiến lược'},
    {'id': 'chiec_la_roi', 'label': 'Chiếc lá chao nghiêng rơi chậm', 'group': 'Thời gian'},
    {'id': 'ngon_nui', 'label': 'Đỉnh núi phía sau màn sương', 'group': 'Hành trình'},
    {'id': 'chiec_neo', 'label': 'Chiếc mỏ neo giữ bình tĩnh', 'group': 'Chữa lành'},
    {'id': 'day_dan', 'label': 'Dây đàn rung ngân theo nhịp', 'group': 'Sáng tạo'},
    {'id': 'khung_anh_cu', 'label': 'Khung ảnh ký ức phai màu', 'group': 'Thời gian'},
    {'id': 'dong_ho_kim', 'label': 'Đồng hồ kim chạy ngược chậm', 'group': 'Thời gian'},
    {'id': 'to_giay_trang', 'label': 'Tờ giấy trắng gấp máy bay', 'group': 'Hy vọng'},
    {'id': 'ban_tay_buong', 'label': 'Bàn tay mở ra buông nhẹ', 'group': 'Chữa lành'},
    {'id': 'ngoi_sao_bang', 'label': 'Ngôi sao băng lướt ngang trời', 'group': 'Hy vọng'},
]

# 6 kiểu hiệu ứng hiển thị ẩn dụ
METAPHOR_STYLES: List[Dict[str, str]] = [
    {'id': 'co_dien', 'label': 'Cổ điển sắc nét'},
    {'id': 'hologram', 'label': 'Lưới chiếu quang học'},
    {'id': 'vong_song', 'label': 'Vòng sóng lan tỏa'},
    {'id': 'toi_gian', 'label': 'Đường nét tối giản'},
    {'id': 'hat_sang', 'label': 'Hạt sáng quay quanh'},
    {'id': 'khung_kinh', 'label': 'Khung kính chiều sâu'},
]

# 24 nhân vật / trang phục Việt Nam & hiện đại (nhúng trực tiếp thông số vẽ Canvas)
OUTFITS: List[Dict[str, Any]] = [
    # 4 nhân vật gốc (giữ nguyên 100% ID)
    {'id': 'nam_hoodie', 'label': 'Nam áo khoác hoodie', 'group': 'Nam', 'coat': '#4b5563', 'inner': '#9a5b32', 'pants': '#1e2d4d', 'hair': '#2b1e16', 'skin': '#f2c8a8', 'fem': False, 'hairStyle': 'short', 'garment': 'hoodie'},
    {'id': 'nam_ao_choang', 'label': 'Nam áo choàng tối giản', 'group': 'Nam', 'coat': '#1e293b', 'inner': '#e2e8f0', 'pants': '#0f172a', 'hair': '#271e19', 'skin': '#f1c7a6', 'fem': False, 'hairStyle': 'parted', 'garment': 'coat'},
    {'id': 'nu_ao_choang', 'label': 'Nữ áo choàng thanh lịch', 'group': 'Nữ', 'coat': '#475569', 'inner': '#f1f5f9', 'pants': '#1e293b', 'hair': '#2a1d17', 'skin': '#f6d1b6', 'fem': True, 'hairStyle': 'long', 'garment': 'coat'},
    {'id': 'nu_len', 'label': 'Nữ áo len ấm áp', 'group': 'Nữ', 'coat': '#9a6b52', 'inner': '#fef3c7', 'pants': '#334155', 'hair': '#231814', 'skin': '#f5d0b5', 'fem': True, 'hairStyle': 'wavy', 'garment': 'cardigan'},

    # 20 nhân vật mở rộng
    {'id': 'nam_vest_dem', 'label': 'Nam vest đen tối giản', 'group': 'Nam', 'coat': '#0f172a', 'inner': '#f8fafc', 'pants': '#090d16', 'hair': '#1e1612', 'skin': '#f0c4a3', 'fem': False, 'hairStyle': 'slick', 'garment': 'suit', 'tieColor': '#d97706'},
    {'id': 'nam_so_mi_trang', 'label': 'Nam sơ mi trắng tinh giản', 'group': 'Nam', 'coat': '#e2e8f0', 'inner': '#cbd5e1', 'pants': '#1e293b', 'hair': '#261c16', 'skin': '#f2c8a8', 'fem': False, 'hairStyle': 'parted', 'garment': 'shirt', 'tieColor': '#334155'},
    {'id': 'nam_jacket_da', 'label': 'Nam áo khoác da đêm', 'group': 'Nam', 'coat': '#27272a', 'inner': '#3f3f46', 'pants': '#18181b', 'hair': '#1c1512', 'skin': '#e9bfa0', 'fem': False, 'hairStyle': 'messy', 'garment': 'jacket'},
    {'id': 'nam_cardigan', 'label': 'Nam áo len cardigan nâu', 'group': 'Nam', 'coat': '#785a46', 'inner': '#f5f0e6', 'pants': '#29303c', 'hair': '#2b1e16', 'skin': '#f3cab0', 'fem': False, 'hairStyle': 'short', 'garment': 'cardigan'},
    {'id': 'nam_sinh_vien', 'label': 'Nam sinh viên trẻ', 'group': 'Nam', 'coat': '#2563eb', 'inner': '#f8fafc', 'pants': '#1e293b', 'hair': '#201813', 'skin': '#f4cca9', 'fem': False, 'hairStyle': 'messy', 'garment': 'hoodie'},
    {'id': 'nam_lu_khach', 'label': 'Nam lữ khách áo khoác rêu', 'group': 'Nam', 'coat': '#3f5a4a', 'inner': '#d6d3d1', 'pants': '#292524', 'hair': '#291d16', 'skin': '#ebc09e', 'fem': False, 'hairStyle': 'messy', 'garment': 'coat'},
    {'id': 'nam_nghe_si', 'label': 'Nam nghệ sĩ cổ lọ đen', 'group': 'Nam', 'coat': '#334155', 'inner': '#111827', 'pants': '#1f2937', 'hair': '#2a1f19', 'skin': '#f0c5a6', 'fem': False, 'hairStyle': 'wavy', 'garment': 'cardigan'},
    {'id': 'nam_ky_su', 'label': 'Nam kỹ sư áo khoác xanh xám', 'group': 'Nam', 'coat': '#335c67', 'inner': '#e2e8f0', 'pants': '#1e293b', 'hair': '#1f1814', 'skin': '#f1c7a6', 'fem': False, 'hairStyle': 'short', 'garment': 'jacket'},
    {'id': 'nam_triet_gia', 'label': 'Nam triết gia áo dạ trầm', 'group': 'Nam', 'coat': '#3b322c', 'inner': '#d4c5b2', 'pants': '#1c1917', 'hair': '#57534e', 'skin': '#e8be9e', 'fem': False, 'hairStyle': 'parted', 'garment': 'coat'},
    {'id': 'nu_vest_cong_so', 'label': 'Nữ vest công sở hiện đại', 'group': 'Nữ', 'coat': '#1f2937', 'inner': '#f8fafc', 'pants': '#111827', 'hair': '#231713', 'skin': '#f7d2b8', 'fem': True, 'hairStyle': 'bob', 'garment': 'suit', 'tieColor': '#fb7185'},
    {'id': 'nu_vay_dai', 'label': 'Nữ váy dài thanh nhã', 'group': 'Nữ', 'coat': '#64748b', 'inner': '#e2e8f0', 'pants': '#475569', 'hair': '#281b15', 'skin': '#f8d5bc', 'fem': True, 'hairStyle': 'long', 'garment': 'dress'},
    {'id': 'nu_hoodie', 'label': 'Nữ áo hoodie đêm khuya', 'group': 'Nữ', 'coat': '#52525b', 'inner': '#fde68a', 'pants': '#1f2937', 'hair': '#231814', 'skin': '#f6d1b6', 'fem': True, 'hairStyle': 'ponytail', 'garment': 'hoodie'},
    {'id': 'nu_so_mi_den', 'label': 'Nữ sơ mi đen tối giản', 'group': 'Nữ', 'coat': '#1e293b', 'inner': '#94a3b8', 'pants': '#0f172a', 'hair': '#261a15', 'skin': '#f7d3b9', 'fem': True, 'hairStyle': 'bun', 'garment': 'shirt'},
    {'id': 'nu_sinh_vien', 'label': 'Nữ sinh viên năng động', 'group': 'Nữ', 'coat': '#0284c7', 'inner': '#f8fafc', 'pants': '#1e293b', 'hair': '#241914', 'skin': '#f7d2b8', 'fem': True, 'hairStyle': 'ponytail', 'garment': 'cardigan'},
    {'id': 'nu_nghe_si', 'label': 'Nữ nghệ sĩ áo khoác kem', 'group': 'Nữ', 'coat': '#d6c7b2', 'inner': '#44403c', 'pants': '#292524', 'hair': '#2b1c16', 'skin': '#f8d6be', 'fem': True, 'hairStyle': 'bob', 'garment': 'coat'},
    {'id': 'nu_lu_khach', 'label': 'Nữ lữ khách áo khoác xanh đậm', 'group': 'Nữ', 'coat': '#334e68', 'inner': '#f1f5f9', 'pants': '#1e293b', 'hair': '#261b15', 'skin': '#f5cfb4', 'fem': True, 'hairStyle': 'wavy', 'garment': 'jacket'},
    {'id': 'nu_ca_phe', 'label': 'Nữ pha chế tạp dề ấm', 'group': 'Nữ', 'coat': '#7c4d32', 'inner': '#f8fafc', 'pants': '#1f2937', 'hair': '#221712', 'skin': '#f6d1b6', 'fem': True, 'hairStyle': 'bun', 'garment': 'apron'},
    {'id': 'nu_bac_si', 'label': 'Nữ bác sĩ áo blouse trắng', 'group': 'Nữ', 'coat': '#f1f5f9', 'inner': '#38bdf8', 'pants': '#1e293b', 'hair': '#241914', 'skin': '#f7d2b8', 'fem': True, 'hairStyle': 'bun', 'garment': 'blouse'},
    {'id': 'nam_ao_dai', 'label': 'Nam áo dài gấm Việt Nam', 'group': 'Truyền thống', 'coat': '#1e3a5f', 'inner': '#fbbf24', 'pants': '#f8fafc', 'hair': '#1d1612', 'skin': '#f1c7a6', 'fem': False, 'hairStyle': 'parted', 'garment': 'aodai'},
    {'id': 'nu_ao_dai_trang', 'label': 'Nữ áo dài trắng Việt Nam', 'group': 'Truyền thống', 'coat': '#f8fafc', 'inner': '#e2e8f0', 'pants': '#cbd5e1', 'hair': '#1e1612', 'skin': '#f7d4bb', 'fem': True, 'hairStyle': 'long', 'garment': 'aodai'},
]

# 12 phụ kiện & đạo cụ cầm tay vẽ thật trên nhân vật
ACCESSORIES: List[Dict[str, str]] = [
    {'id': 'khong', 'label': 'Không phụ kiện'},
    {'id': 'kinh_tron', 'label': 'Kính tròn trí thức'},
    {'id': 'kinh_vuong', 'label': 'Kính vuông hiện đại'},
    {'id': 'khan_choang', 'label': 'Khăn choàng cổ ấm'},
    {'id': 'tai_nghe', 'label': 'Tai nghe chụp tai'},
    {'id': 'mu_len', 'label': 'Mũ len đêm lạnh'},
    {'id': 'mu_noi', 'label': 'Mũ nồi nghệ sĩ'},
    {'id': 'o_trong_suot', 'label': 'Ô trong suốt che mưa'},
    {'id': 'ly_ca_phe', 'label': 'Ly cà phê nóng bốc khói'},
    {'id': 'cuon_sach', 'label': 'Cuốn sách ôm trước ngực'},
    {'id': 'den_long', 'label': 'Đèn lồng giấy ấm áp'},
    {'id': 'tui_cheo', 'label': 'Túi đeo chéo vải'},
]

# 16 tư thế chuyển động (giữ nguyên 6 gốc + 10 mới)
POSES: List[Dict[str, str]] = [
    {'id': 'dung', 'label': 'Đứng tĩnh lặng'},
    {'id': 'suy_ngam', 'label': 'Chống cằm suy ngẫm'},
    {'id': 'chi_tay', 'label': 'Chỉ tay phân tích'},
    {'id': 'mo_cua', 'label': 'Đưa tay mở cửa'},
    {'id': 'quay_lung', 'label': 'Quay lưng nhìn xa'},
    {'id': 'hai_nguoi', 'label': 'Hai người đối diện'},
    {'id': 'ngoi_tram_tu', 'label': 'Ngồi trầm tư'},
    {'id': 'buoc_di', 'label': 'Chậm rãi bước đi'},
    {'id': 'nhin_len', 'label': 'Ngước nhìn bầu trời'},
    {'id': 'khoanh_tay', 'label': 'Khoanh tay bình thản'},
    {'id': 'om_nguc', 'label': 'Đặt tay lên ngực'},
    {'id': 'cam_dien_thoai', 'label': 'Cầm điện thoại sáng'},
    {'id': 'cam_ly_ca_phe', 'label': 'Nâng ly cà phê ấm'},
    {'id': 'gio_tay_don_gio', 'label': 'Dang tay đón gió'},
    {'id': 'cui_dau', 'label': 'Cúi đầu lắng nghe'},
    {'id': 'quay_nghieng', 'label': 'Quay nghiêng chiêm nghiệm'},
]

# 12 vị trí dàn dựng & góc máy (tự động tránh đè chữ & ẩn dụ ở cả 16:9 và 9:16)
POSITIONS: List[Dict[str, str]] = [
    {'id': 'tu_dong', 'label': 'Tự động luân phiên góc máy', 'desc': 'Hệ thống tự đổi vị trí thông minh theo từng cảnh'},
    {'id': 'trai', 'label': 'Đứng bên trái', 'desc': 'Nhân vật ở 1/3 trái, ẩn dụ dịch phải thoáng mắt'},
    {'id': 'phai', 'label': 'Đứng bên phải', 'desc': 'Nhân vật ở 1/3 phải, ẩn dụ dịch trái cân đối'},
    {'id': 'giua_duoi', 'label': 'Chính giữa thấp', 'desc': 'Nhân vật đứng giữa phía dưới, ẩn dụ nổi bật ở trung tâm trên'},
    {'id': 'goc_trai_sau', 'label': 'Xa góc trái', 'desc': 'Toàn cảnh sâu, nhân vật nhỏ đứng bên trái'},
    {'id': 'goc_phai_sau', 'label': 'Xa góc phải', 'desc': 'Toàn cảnh sâu, nhân vật nhỏ đứng bên phải'},
    {'id': 'can_trai', 'label': 'Cận cảnh trái', 'desc': 'Khung gần tập trung biểu cảm bên trái'},
    {'id': 'can_phai', 'label': 'Cận cảnh phải', 'desc': 'Khung gần tập trung biểu cảm bên phải'},
    {'id': 'doi_dien', 'label': 'Hai bên đối diện', 'desc': 'Nhân vật chính và bóng người đối diện hai bên'},
    {'id': 'cung_huong', 'label': 'Nhìn cùng một hướng', 'desc': 'Hai nhân vật đứng gần hướng về phía trước'},
    {'id': 'xa_trung_tam', 'label': 'Bóng nhỏ giữa không gian', 'desc': 'Nhấn mạnh sự rộng lớn của kiến trúc & cô đơn'},
    {'id': 'an_nhan_vat', 'label': 'Ẩn nhân vật', 'desc': 'Chỉ hiện hậu cảnh chiều sâu & đồ họa ẩn dụ'},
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
    _check_unique(METAPHOR_STYLES, 'METAPHOR_STYLES')
    _check_unique(OUTFITS, 'OUTFITS')
    _check_unique(ACCESSORIES, 'ACCESSORIES')
    _check_unique(POSES, 'POSES')
    _check_unique(POSITIONS, 'POSITIONS')

    total_scenes = len(BASE_SCENES) * len(VARIANTS) * len(ACCENTS)
    total_metaphor_variants = len(METAPHORS) * len(METAPHOR_STYLES) * len(ACCENTS)
    total_character_combos = len(OUTFITS) * len(ACCESSORIES) * len(POSES)
    total_visual_elements = total_scenes + total_metaphor_variants + total_character_combos
    arch_count = len({b['arch'] for b in BASE_SCENES})

    return {
        'version': 2,
        'base_count': len(BASE_SCENES),
        'arch_count': arch_count,
        'variant_count': len(VARIANTS),
        'accent_count': len(ACCENTS),
        'domain_count': len(DOMAINS),
        'metaphor_count': len(METAPHORS),
        'metaphor_style_count': len(METAPHOR_STYLES),
        'outfit_count': len(OUTFITS),
        'accessory_count': len(ACCESSORIES),
        'pose_count': len(POSES),
        'position_count': len(POSITIONS),
        'total_scenes': total_scenes,
        'total_visual_elements': total_visual_elements,
        'domains': DOMAINS,
        'base_scenes': BASE_SCENES,
        'variants': VARIANTS,
        'accents': ACCENTS,
        'metaphors': METAPHORS,
        'metaphor_styles': METAPHOR_STYLES,
        'outfits': OUTFITS,
        'accessories': ACCESSORIES,
        'poses': POSES,
        'positions': POSITIONS,
    }


def _render_ts(data: Dict[str, Any]) -> str:
    return (
        '// AUTO-GENERATED by scripts/build_philosophy_catalog.py — DO NOT EDIT MANUALLY.\n'
        'export interface PhilosophyDomain { id: string; label: string; }\n'
        'export interface PhilosophyBaseScene { id: string; label: string; domain: string; arch: string; keywords: string[]; }\n'
        'export interface PhilosophyVariant { id: string; label: string; depth: number; rain: number; stars: number; fog: number; reflect: number; grid: number; spot: number; snow: number; wind: number; }\n'
        'export interface PhilosophyAccent { id: string; name: string; bg: string; wire: string; wire_dim: string; primary: string; secondary: string; pink: string; danger: string; glow: string; text: string; muted: string; }\n'
        'export interface PhilosophyMetaphor { id: string; label: string; group: string; }\n'
        'export interface PhilosophyMetaphorStyle { id: string; label: string; }\n'
        'export interface PhilosophyOutfit { id: string; label: string; group: string; coat: string; inner: string; pants: string; hair: string; skin: string; fem: boolean; hairStyle: string; garment: string; tieColor?: string; }\n'
        'export interface PhilosophyAccessory { id: string; label: string; }\n'
        'export interface PhilosophyPose { id: string; label: string; }\n'
        'export interface PhilosophyPosition { id: string; label: string; desc: string; }\n'
        'export interface ExpandedPhilosophyScene { id: string; baseId: string; variantId: string; accentId: string; label: string; domain: string; arch: string; variantLabel: string; accentName: string; accentPrimary: string; }\n\n'
        f"export const PHILOSOPHY_TOTAL_SCENES = {data['total_scenes']};\n"
        f"export const PHILOSOPHY_TOTAL_ELEMENTS = {data['total_visual_elements']};\n"
        f"export const PHILOSOPHY_BASE_COUNT = {data['base_count']};\n"
        f"export const PHILOSOPHY_ARCH_COUNT = {data['arch_count']};\n"
        f"export const PHILOSOPHY_VARIANT_COUNT = {data['variant_count']};\n"
        f"export const PHILOSOPHY_ACCENT_COUNT = {data['accent_count']};\n"
        f"export const PHILOSOPHY_METAPHOR_COUNT = {data['metaphor_count']};\n"
        f"export const PHILOSOPHY_METAPHOR_STYLE_COUNT = {data['metaphor_style_count']};\n"
        f"export const PHILOSOPHY_OUTFIT_COUNT = {data['outfit_count']};\n"
        f"export const PHILOSOPHY_ACCESSORY_COUNT = {data['accessory_count']};\n"
        f"export const PHILOSOPHY_POSE_COUNT = {data['pose_count']};\n"
        f"export const PHILOSOPHY_POSITION_COUNT = {data['position_count']};\n\n"
        f"export const PHILOSOPHY_DOMAINS: PhilosophyDomain[] = {json.dumps(data['domains'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_BASE_SCENES: PhilosophyBaseScene[] = {json.dumps(data['base_scenes'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_VARIANTS: PhilosophyVariant[] = {json.dumps(data['variants'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_ACCENTS: PhilosophyAccent[] = {json.dumps(data['accents'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_METAPHORS: PhilosophyMetaphor[] = {json.dumps(data['metaphors'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_METAPHOR_STYLES: PhilosophyMetaphorStyle[] = {json.dumps(data['metaphor_styles'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_OUTFITS: PhilosophyOutfit[] = {json.dumps(data['outfits'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_ACCESSORIES: PhilosophyAccessory[] = {json.dumps(data['accessories'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_POSES: PhilosophyPose[] = {json.dumps(data['poses'], ensure_ascii=False, indent=2)};\n\n"
        f"export const PHILOSOPHY_POSITIONS: PhilosophyPosition[] = {json.dumps(data['positions'], ensure_ascii=False, indent=2)};\n\n"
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
    if (
        data['total_scenes'] < 14400
        or data['metaphor_count'] < 48
        or data['outfit_count'] < 24
        or data['accessory_count'] < 12
        or data['pose_count'] < 16
        or data['position_count'] < 12
    ):
        print(f'[FAIL] Catalog chưa đạt quy mô tối thiểu: {data}', file=sys.stderr)
        return 1

    if check_mode:
        if not OUT_JSON.is_file() or not OUT_TS.is_file():
            print('[FAIL] Thiếu file catalog Triết Lý. Hãy chạy python scripts/build_philosophy_catalog.py', file=sys.stderr)
            return 1
        cur_j = OUT_JSON.read_text(encoding='utf-8')
        cur_t = OUT_TS.read_text(encoding='utf-8')
        if cur_j != json_txt or cur_t != ts_txt:
            print('[FAIL] Philosophy catalog lệch đồng bộ. Hãy chạy lại scripts/build_philosophy_catalog.py', file=sys.stderr)
            return 1
        print(
            f"[build_philosophy_catalog] OK: {data['total_scenes']} scenes "
            f"({data['base_count']} base / {data['arch_count']} arches × {data['variant_count']} variants × {data['accent_count']} accents), "
            f"{data['metaphor_count']} metaphors × {data['metaphor_style_count']} styles, "
            f"{data['outfit_count']} outfits × {data['accessory_count']} accessories × {data['pose_count']} poses × {data['position_count']} positions, "
            f"{data['total_visual_elements']} total elements (0 CJK, 0 duplicates)."
        )
        return 0

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_TS.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json_txt, encoding='utf-8')
    OUT_TS.write_text(ts_txt, encoding='utf-8')
    print(
        f"[OK] Đã xuất {data['total_scenes']} bối cảnh ({data['arch_count']} họ kiến trúc) + "
        f"{data['metaphor_count']} ẩn dụ × {data['metaphor_style_count']} kiểu + "
        f"{data['outfit_count']} nhân vật × {data['accessory_count']} phụ kiện × {data['pose_count']} tư thế × {data['position_count']} vị trí "
        f"({data['total_visual_elements']} tổ hợp thành phần) -> {OUT_JSON} & {OUT_TS}"
    )
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
