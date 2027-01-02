#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate synced Vietnamese catalogs for Cắt Giấy Studio (cat_giay).

Outputs:
  - engine/papercut_catalog.json
  - web/src/data/papercutCatalog.ts
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE_OUT = ROOT / "engine" / "papercut_catalog.json"
WEB_OUT = ROOT / "web" / "src" / "data" / "papercutCatalog.ts"

BACKDROPS = [
    # 16 Illustrated Ink-Hatched Interiors
    {
        "id": "xuong_in",
        "label": "Xưởng in cổ điển",
        "kind": "interior",
        "category": "Nghề nghiệp",
        "palette": ["#e6dcc2", "#a5794d", "#4b6a58", "#8e887f"],
        "keywords": ["xưởng in", "tiệm in", "chú thợ in", "máy in", "bàn làm việc"],
    },
    {
        "id": "tiem_may_lanh",
        "label": "Tiệm sửa máy lạnh",
        "kind": "interior",
        "category": "Nghề nghiệp",
        "palette": ["#d8e6e2", "#75654e", "#3d7ea6", "#b84f3b"],
        "keywords": ["máy lạnh", "điện lạnh", "tiệm sửa", "bảo trì", "gas"],
    },
    {
        "id": "quan_nuoc",
        "label": "Quán nước vỉa hè",
        "kind": "interior",
        "category": "Đời sống",
        "palette": ["#2f7f8a", "#c8483a", "#f4ecd8", "#d9a94b"],
        "keywords": ["quán nước", "nước mía", "trà đá", "vỉa hè", "cô bán nước"],
    },
    {
        "id": "van_phong_dev",
        "label": "Văn phòng công nghệ",
        "kind": "interior",
        "category": "Công sở",
        "palette": ["#d7e3eb", "#34495e", "#4b9d7e", "#f0b44c"],
        "keywords": ["văn phòng", "công nghệ", "lập trình", "dev", "startup", "máy tính"],
    },
    {
        "id": "quan_ca_phe",
        "label": "Quán cà phê ấm",
        "kind": "interior",
        "category": "Đời sống",
        "palette": ["#e8d8bd", "#6f4e37", "#3f6a58", "#d99b43"],
        "keywords": ["cà phê", "cafe", "quán coffee", "pha chế", "hẹn gặp"],
    },
    {
        "id": "lop_hoc",
        "label": "Lớp học bảng xanh",
        "kind": "interior",
        "category": "Giáo dục",
        "palette": ["#e7dfc7", "#345e4b", "#8a5a36", "#d9b45b"],
        "keywords": ["lớp học", "trường học", "bảng xanh", "giáo viên", "học sinh"],
    },
    {
        "id": "nha_sach",
        "label": "Nhà sách gỗ ấm",
        "kind": "interior",
        "category": "Giáo dục",
        "palette": ["#eadcc2", "#7c5233", "#b94a3e", "#3d6e8f"],
        "keywords": ["nhà sách", "thư viện", "kệ sách", "đọc sách", "sách cũ"],
    },
    {
        "id": "phong_kham",
        "label": "Phòng khám bác sĩ",
        "kind": "interior",
        "category": "Y tế",
        "palette": ["#dfece8", "#5ca39b", "#f8f5ec", "#c85a4a"],
        "keywords": ["phòng khám", "bệnh viện", "bác sĩ", "sức khỏe", "tư vấn y tế"],
    },
    {
        "id": "quay_ngan_hang",
        "label": "Quầy ngân hàng tài chính",
        "kind": "interior",
        "category": "Tài chính",
        "palette": ["#dce5ec", "#2e4b66", "#d3a13b", "#4e8064"],
        "keywords": ["ngân hàng", "tài chính", "tiết kiệm", "đầu tư", "tiền bạc"],
    },
    {
        "id": "studio_podcast",
        "label": "Studio Podcast âm thanh",
        "kind": "interior",
        "category": "Sáng tạo",
        "palette": ["#323b44", "#55606e", "#e29a3b", "#c94c3e"],
        "keywords": ["podcast", "thu âm", "studio", "livestream", "micro"],
    },
    {
        "id": "cua_hang_ban_le",
        "label": "Cửa hàng bán lẻ & thời trang",
        "kind": "interior",
        "category": "Kinh doanh",
        "palette": ["#f0e4ce", "#b54b3c", "#426a7d", "#d8b25c"],
        "keywords": ["cửa hàng", "shop", "bán lẻ", "thời trang", "khách mua"],
    },
    {
        "id": "nha_bep",
        "label": "Căn bếp gia đình",
        "kind": "interior",
        "category": "Đời sống",
        "palette": ["#efe2c9", "#9f6b43", "#4c806c", "#d6684f"],
        "keywords": ["nhà bếp", "nấu ăn", "bếp", "ẩm thực", "quán ăn"],
    },
    {
        "id": "phong_toa",
        "label": "Phòng xử án & luật",
        "kind": "interior",
        "category": "Pháp lý",
        "palette": ["#dfd1b8", "#6d482b", "#a33c32", "#c99b3b"],
        "keywords": ["tòa án", "luật sư", "hợp đồng", "pháp lý", "kiện tụng"],
    },
    {
        "id": "phong_gym",
        "label": "Phòng tập Gym",
        "kind": "interior",
        "category": "Thể thao",
        "palette": ["#d6dde0", "#454f57", "#d95d39", "#3c887e"],
        "keywords": ["gym", "tập luyện", "thể hình", "sức khỏe", "kỷ luật"],
    },
    {
        "id": "cho_viet",
        "label": "Chợ Việt truyền thống",
        "kind": "interior",
        "category": "Đời sống",
        "palette": ["#e6d4b3", "#b84336", "#3d7a5e", "#e0ab3c"],
        "keywords": ["chợ", "tiểu thương", "buôn bán", "chợ việt", "đặc sản"],
    },
    {
        "id": "san_thuong_dem",
        "label": "Sân thượng đêm thành phố",
        "kind": "interior",
        "category": "Tâm trạng",
        "palette": ["#1f2e3a", "#2f4758", "#f1c95f", "#c95843"],
        "keywords": ["sân thượng", "đêm khuya", "thành phố", "tâm sự", "suy ngẫm"],
    },
    # 16 Radial Sunburst / Textured Mood Papers
    {
        "id": "nang_am",
        "label": "Vàng nắng kể chuyện",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#dfa928", "#bf8b1d", "#f5d76e"],
        "keywords": ["vàng nắng", "năng lượng", "mở đầu", "tươi sáng", "kể chuyện"],
    },
    {
        "id": "do_khung_hoang",
        "label": "Đỏ thẫm khủng hoảng",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#be3328", "#8f2119", "#e05a47"],
        "keywords": ["đỏ thẫm", "hoảng loạn", "nguy hiểm", "khủng hoảng", "sốc"],
    },
    {
        "id": "xanh_giai_phap",
        "label": "Xanh rêu giải pháp",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#4a7f56", "#356040", "#76a87d"],
        "keywords": ["xanh rêu", "giải pháp", "thành công", "tích cực", "cách làm"],
    },
    {
        "id": "xanh_mang_xa_hoi",
        "label": "Xanh dương mạng xã hội",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#2d749c", "#1f5575", "#58a1c9"],
        "keywords": ["xanh dương", "mạng xã hội", "online", "bài đăng", "lan tỏa"],
    },
    {
        "id": "dem_tri_tue",
        "label": "Đêm sao bảng đen triết lý",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#24353c", "#182429", "#5c7a82"],
        "keywords": ["đêm sao", "bảng đen", "triết lý", "chiêm nghiệm", "sâu sắc"],
    },
    {
        "id": "cam_ap_luc",
        "label": "Cam cháy nóng bức áp lực",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#c75b2c", "#96401c", "#eb894f"],
        "keywords": ["cam cháy", "áp lực", "nóng bức", "gấp gáp", "đau đầu"],
    },
    {
        "id": "xanh_ngoc_diu",
        "label": "Xanh ngọc dịu mắt",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#338885", "#246664", "#66b5b0"],
        "keywords": ["xanh ngọc", "bình tĩnh", "nhẹ nhàng", "phân tích"],
    },
    {
        "id": "vang_phat_hien",
        "label": "Vàng nghệ phát hiện bất ngờ",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#d89726", "#ad7418", "#f4c452"],
        "keywords": ["vàng nghệ", "phát hiện", "bất ngờ", "ý tưởng"],
    },
    {
        "id": "tim_bi_an",
        "label": "Tím than bí ẩn",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#4d3d69", "#35284c", "#7a6699"],
        "keywords": ["tím than", "bí ẩn", "câu hỏi", "nghi vấn"],
    },
    {
        "id": "xam_giay_bao",
        "label": "Xám giấy báo cũ",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#737a7d", "#555b5e", "#9ca3a6"],
        "keywords": ["xám", "báo cũ", "thực tế", "khách quan", "dữ liệu"],
    },
    {
        "id": "hong_tam_su",
        "label": "Hồng đất tâm sự",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#b05c5c", "#854141", "#d48585"],
        "keywords": ["hồng đất", "tâm sự", "cảm động", "chia sẻ"],
    },
    {
        "id": "nau_co_dien",
        "label": "Nâu gỗ cổ điển",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#7b583d", "#593e29", "#a37c5b"],
        "keywords": ["nâu gỗ", "cổ điển", "kỷ niệm", "truyền thống"],
    },
    {
        "id": "xanh_la_tuoi",
        "label": "Xanh lá tươi mới",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#5f9154", "#446b3b", "#8bc07c"],
        "keywords": ["xanh lá", "bắt đầu", "hy vọng", "phát triển"],
    },
    {
        "id": "do_gach_bao",
        "label": "Đỏ gạch cảnh báo",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#b24432", "#872f20", "#d46a56"],
        "keywords": ["đỏ gạch", "cảnh báo", "sai lầm", "tránh"],
    },
    {
        "id": "xanh_bien_sau",
        "label": "Xanh biển sâu lắng",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#275478", "#1b3a54", "#4f81a8"],
        "keywords": ["xanh biển", "sâu lắng", "tập trung", "chiến lược"],
    },
    {
        "id": "kem_sang_tao",
        "label": "Kem giấy vẽ sáng tạo",
        "kind": "sunburst",
        "category": "Cảm xúc",
        "palette": ["#dfd2b5", "#c4b493", "#f2ead7"],
        "keywords": ["kem", "giấy vẽ", "sáng tạo", "tối giản"],
    },
]

PAPER_GRADES = [
    {"id": "giay_kraft", "label": "Giấy Kraft Cổ Điển", "tint": "rgba(182,135,76,0.10)", "grain": 0.17, "vignette": 0.24, "contrast": 1.03},
    {"id": "bao_cu_sai_gon", "label": "Báo Cũ Sài Gòn", "tint": "rgba(166,144,104,0.12)", "grain": 0.22, "vignette": 0.30, "contrast": 1.06},
    {"id": "muc_tau_am", "label": "Mực Tàu Ấm Áp", "tint": "rgba(92,72,54,0.08)", "grain": 0.15, "vignette": 0.28, "contrast": 1.08},
    {"id": "xanh_gach_vintage", "label": "Xanh Gạch Vintage", "tint": "rgba(48,108,118,0.09)", "grain": 0.16, "vignette": 0.24, "contrast": 1.04},
    {"id": "phim_nhua_70s", "label": "Phim Nhựa 70s", "tint": "rgba(218,164,86,0.11)", "grain": 0.19, "vignette": 0.34, "contrast": 1.07},
    {"id": "to_roi_in_luoi", "label": "Tờ Rơi In Lưới", "tint": "rgba(205,78,60,0.06)", "grain": 0.20, "vignette": 0.22, "contrast": 1.10},
    {"id": "giay_so_tay", "label": "Giấy Sổ Tay Kem", "tint": "rgba(232,216,182,0.09)", "grain": 0.13, "vignette": 0.18, "contrast": 1.02},
    {"id": "dem_bang_den", "label": "Đêm Bảng Đen", "tint": "rgba(26,40,48,0.14)", "grain": 0.18, "vignette": 0.36, "contrast": 1.06},
    {"id": "thu_cong_nhat", "label": "Thủ Công Washi", "tint": "rgba(220,210,192,0.08)", "grain": 0.23, "vignette": 0.20, "contrast": 1.01},
    {"id": "tap_chi_hien_dai", "label": "Tạp Chí Sắc Nét", "tint": "rgba(255,250,240,0.03)", "grain": 0.10, "vignette": 0.18, "contrast": 1.08},
]

COUNTERS = [
    {"id": "quay_xuong_in", "label": "Quầy xưởng in (thùng giấy + ghế đẩu xanh)", "wood": "#84552f", "woodDark": "#5f3b1f", "left": "boxes", "right": "stool"},
    {"id": "quay_tiem_tho", "label": "Quầy tiệm thợ (hộp đồ nghề + cuộn dây)", "wood": "#754c2e", "woodDark": "#53341d", "left": "toolbox", "right": "stool"},
    {"id": "quay_quan_nuoc", "label": "Quầy quán nước (hũ thủy tinh + xô đá)", "wood": "#8c5c34", "woodDark": "#613d20", "left": "jars", "right": "cups"},
    {"id": "ban_dev_tech", "label": "Bàn lập trình viên (bàn phím + ly cà phê)", "wood": "#6e4b32", "woodDark": "#4d3320", "left": "laptop_box", "right": "mug_stack"},
    {"id": "ban_van_phong", "label": "Bàn văn phòng (chồng hồ sơ + ống bút)", "wood": "#8d633b", "woodDark": "#634427", "left": "folders", "right": "pen_cup"},
    {"id": "ban_giao_vien", "label": "Bàn giáo viên (sách giáo án + quả địa cầu)", "wood": "#805232", "woodDark": "#593822", "left": "books", "right": "globe"},
    {"id": "quay_nha_sach", "label": "Quầy nhà sách (chồng sách + đèn bàn)", "wood": "#7a4d2c", "woodDark": "#55341c", "left": "books", "right": "lamp"},
    {"id": "ban_bac_si", "label": "Bàn bác sĩ (hộp thuốc + kẹp bệnh án)", "wood": "#a18162", "woodDark": "#735941", "left": "medkit", "right": "folders"},
    {"id": "quay_tai_chinh", "label": "Quầy tài chính (máy tính bỏ túi + két nhỏ)", "wood": "#69452c", "woodDark": "#492e1c", "left": "cashbox", "right": "folders"},
    {"id": "ban_podcast", "label": "Bàn Podcast (tai nghe + đèn thu âm)", "wood": "#5d3f2a", "woodDark": "#3f291a", "left": "headphones", "right": "lamp"},
    {"id": "quay_thu_ngan", "label": "Quầy thu ngân (máy in hóa đơn + túi giấy)", "wood": "#8a5a34", "woodDark": "#5e3c21", "left": "paper_bags", "right": "cashbox"},
    {"id": "ban_bep_go", "label": "Bàn bếp gỗ (lọ gia vị + thớt tròn)", "wood": "#96653a", "woodDark": "#6b4626", "left": "jars", "right": "board"},
]

CHARACTERS = [
    {"id": "dev_tre", "label": "Dev trẻ tóc xoăn (hoodie + tai nghe)", "gender": "m", "skin": "#f0cca8", "hairStyle": "curly_messy", "hairCol": "#1e1c1a", "shirtCol": "#458565", "accentCol": "#343b40", "glasses": "round", "accessory": "headphones", "facialHair": "none", "hat": "none", "outfit": "hoodie", "defaultVoiceHint": "male_young", "keywords": ["dev", "cháu", "bình", "tôi", "em", "lập trình", "nam trẻ"]},
    {"id": "chu_tho_in", "label": "Chú thợ in tóc bạc (bút đỏ gài tai)", "gender": "m", "skin": "#e8bd95", "hairStyle": "silver_combed", "hairCol": "#9a9994", "shirtCol": "#787570", "accentCol": "#f0e7d5", "glasses": "round", "accessory": "red_pencil", "facialHair": "mustache", "hat": "none", "outfit": "cardigan", "defaultVoiceHint": "male_old", "keywords": ["chú", "thợ in", "sư phụ", "ông", "cố vấn", "bác"]},
    {"id": "tho_may_lanh", "label": "Anh thợ máy lạnh (áo bảo hộ xanh)", "gender": "m", "skin": "#e2b287", "hairStyle": "short_flat", "hairCol": "#23201d", "shirtCol": "#397da8", "accentCol": "#235370", "glasses": "none", "accessory": "none", "facialHair": "none", "hat": "none", "outfit": "work_shirt", "defaultVoiceHint": "male_mid", "keywords": ["toàn", "thợ", "anh toàn", "sửa chữa", "máy lạnh", "kỹ thuật"]},
    {"id": "co_ban_nuoc", "label": "Cô bán nước (nón lá + áo bà ba)", "gender": "f", "skin": "#f2cfab", "hairStyle": "bun", "hairCol": "#1d1a18", "shirtCol": "#d46a3f", "accentCol": "#f4ead2", "glasses": "none", "accessory": "none", "facialHair": "none", "hat": "non_la", "outfit": "ao_ba_ba", "defaultVoiceHint": "female_warm", "keywords": ["cô", "cô bán nước", "nón lá", "chị", "bán nước"]},
    {"id": "nu_marketer", "label": "Nữ marketer năng động", "gender": "f", "skin": "#f3d1b2", "hairStyle": "bob", "hairCol": "#2c221e", "shirtCol": "#c85244", "accentCol": "#f5ebd8", "glasses": "none", "accessory": "necklace", "facialHair": "none", "hat": "none", "outfit": "blazer", "defaultVoiceHint": "female_bright", "keywords": ["lan", "linh", "marketer", "nữ trẻ", "content"]},
    {"id": "ceo_nam", "label": "CEO nam vest lịch lãm", "gender": "m", "skin": "#e8bf98", "hairStyle": "side_part", "hairCol": "#26221f", "shirtCol": "#31475c", "accentCol": "#c79a38", "glasses": "square", "accessory": "tie", "facialHair": "none", "hat": "none", "outfit": "suit", "defaultVoiceHint": "male_deep", "keywords": ["sếp", "ceo", "giám đốc", "chủ tịch"]},
    {"id": "nu_ceo", "label": "Nữ CEO sắc sảo", "gender": "f", "skin": "#f4d3b6", "hairStyle": "long_wave", "hairCol": "#1f1a18", "shirtCol": "#4a3d5c", "accentCol": "#e3b34c", "glasses": "square", "accessory": "necklace", "facialHair": "none", "hat": "none", "outfit": "blazer", "defaultVoiceHint": "female_pro", "keywords": ["nữ sếp", "nữ ceo", "chị sếp"]},
    {"id": "bac_si", "label": "Bác sĩ áo blouse trắng", "gender": "m", "skin": "#ebcaa5", "hairStyle": "side_part", "hairCol": "#2f2c29", "shirtCol": "#f5f1e6", "accentCol": "#3b8075", "glasses": "round", "accessory": "stethoscope", "facialHair": "none", "hat": "none", "outfit": "lab_coat", "defaultVoiceHint": "male_calm", "keywords": ["bác sĩ", "thầy thuốc", "y tế"]},
    {"id": "luat_su", "label": "Luật sư nghiêm nghị", "gender": "m", "skin": "#e5bd96", "hairStyle": "slick_back", "hairCol": "#24211f", "shirtCol": "#2f353b", "accentCol": "#a8382d", "glasses": "square", "accessory": "tie", "facialHair": "none", "hat": "none", "outfit": "suit", "defaultVoiceHint": "male_deep", "keywords": ["luật sư", "thẩm phán", "pháp lý"]},
    {"id": "barista", "label": "Barista tạp dề nâu", "gender": "m", "skin": "#edc7a2", "hairStyle": "short_wave", "hairCol": "#2f241e", "shirtCol": "#e9dfd0", "accentCol": "#6c482c", "glasses": "none", "accessory": "apron", "facialHair": "none", "hat": "cap", "outfit": "apron", "defaultVoiceHint": "male_young", "keywords": ["barista", "pha chế", "quán cà phê"]},
    {"id": "sinh_vien_nam", "label": "Sinh viên nam áo sơ mi", "gender": "m", "skin": "#f0cca8", "hairStyle": "short_flat", "hairCol": "#1f1d1b", "shirtCol": "#e8eff2", "accentCol": "#3b658a", "glasses": "none", "accessory": "lanyard", "facialHair": "none", "hat": "none", "outfit": "work_shirt", "defaultVoiceHint": "male_young", "keywords": ["sinh viên", "học sinh nam", "bạn nam"]},
    {"id": "sinh_vien_nu", "label": "Sinh viên nữ tóc đuôi ngựa", "gender": "f", "skin": "#f4d4b7", "hairStyle": "ponytail", "hairCol": "#241d19", "shirtCol": "#f0eee6", "accentCol": "#d46a6a", "glasses": "round", "accessory": "lanyard", "facialHair": "none", "hat": "none", "outfit": "ao_ba_ba", "defaultVoiceHint": "female_young", "keywords": ["sinh viên nữ", "bạn nữ", "em gái"]},
    {"id": "co_giao", "label": "Cô giáo áo dài thanh lịch", "gender": "f", "skin": "#f2cfaf", "hairStyle": "bun", "hairCol": "#241e1b", "shirtCol": "#3b758c", "accentCol": "#f5ebd6", "glasses": "round", "accessory": "red_pencil", "facialHair": "none", "hat": "none", "outfit": "ao_dai", "defaultVoiceHint": "female_warm", "keywords": ["cô giáo", "giáo viên", "thầy cô"]},
    {"id": "chu_shop", "label": "Chủ shop thời trang", "gender": "f", "skin": "#f3d1b2", "hairStyle": "bob", "hairCol": "#3b261e", "shirtCol": "#d99238", "accentCol": "#2c3e45", "glasses": "none", "accessory": "necklace", "facialHair": "none", "hat": "none", "outfit": "blazer", "defaultVoiceHint": "female_bright", "keywords": ["chủ shop", "bán hàng", "tiểu thương"]},
    {"id": "tai_xe", "label": "Tài xế công nghệ áo xanh", "gender": "m", "skin": "#e1b085", "hairStyle": "short_flat", "hairCol": "#22201d", "shirtCol": "#3a8f5a", "accentCol": "#f0c94f", "glasses": "none", "accessory": "none", "facialHair": "none", "hat": "cap", "outfit": "hoodie", "defaultVoiceHint": "male_mid", "keywords": ["tài xế", "shipper", "giao hàng"]},
    {"id": "nong_dan", "label": "Bác nông dân hiền hậu", "gender": "m", "skin": "#d6a073", "hairStyle": "short_flat", "hairCol": "#595550", "shirtCol": "#6c553b", "accentCol": "#e3d6be", "glasses": "none", "accessory": "none", "facialHair": "mustache", "hat": "non_la", "outfit": "ao_ba_ba", "defaultVoiceHint": "male_old", "keywords": ["nông dân", "bác hai", "làm vườn"]},
    {"id": "streamer", "label": "Streamer / Reviewer", "gender": "m", "skin": "#f2ceb0", "hairStyle": "curly_messy", "hairCol": "#3a281e", "shirtCol": "#b9463c", "accentCol": "#24292e", "glasses": "square", "accessory": "headphones", "facialHair": "none", "hat": "none", "outfit": "hoodie", "defaultVoiceHint": "male_young", "keywords": ["streamer", "reviewer", "creator", "tiktoker"]},
    {"id": "chuyen_gia_tai_chinh", "label": "Chuyên gia tài chính", "gender": "m", "skin": "#e8c09a", "hairStyle": "side_part", "hairCol": "#3b3835", "shirtCol": "#2d5a4c", "accentCol": "#e3b64f", "glasses": "square", "accessory": "tie", "facialHair": "none", "hat": "none", "outfit": "suit", "defaultVoiceHint": "male_calm", "keywords": ["tài chính", "đầu tư", "cố vấn tiền"]},
    {"id": "dau_bep", "label": "Đầu bếp trưởng mũ trắng", "gender": "m", "skin": "#e7bb93", "hairStyle": "short_flat", "hairCol": "#241f1c", "shirtCol": "#f5f2e9", "accentCol": "#b83a2d", "glasses": "none", "accessory": "apron", "facialHair": "mustache", "hat": "chef", "outfit": "lab_coat", "defaultVoiceHint": "male_mid", "keywords": ["đầu bếp", "bếp trưởng", "nấu ăn"]},
    {"id": "ky_su_xay_dung", "label": "Kỹ sư công trình mũ vàng", "gender": "m", "skin": "#e1b288", "hairStyle": "short_flat", "hairCol": "#201e1c", "shirtCol": "#d97a2e", "accentCol": "#f0c946", "glasses": "none", "accessory": "lanyard", "facialHair": "none", "hat": "hardhat", "outfit": "work_shirt", "defaultVoiceHint": "male_mid", "keywords": ["kỹ sư", "xây dựng", "công trình"]},
    {"id": "nha_thiet_ke", "label": "Nhà thiết kế sáng tạo", "gender": "f", "skin": "#f3d3b6", "hairStyle": "long_wave", "hairCol": "#38241e", "shirtCol": "#4e7a8a", "accentCol": "#e8b44c", "glasses": "round", "accessory": "red_pencil", "facialHair": "none", "hat": "beret", "outfit": "cardigan", "defaultVoiceHint": "female_bright", "keywords": ["thiết kế", "designer", "nghệ sĩ"]},
    {"id": "co_hang_xom", "label": "Cô hàng xóm vui tính", "gender": "f", "skin": "#eac09a", "hairStyle": "bun", "hairCol": "#3d3733", "shirtCol": "#7e5d82", "accentCol": "#f2e7d5", "glasses": "round", "accessory": "none", "facialHair": "none", "hat": "none", "outfit": "ao_ba_ba", "defaultVoiceHint": "female_warm", "keywords": ["hàng xóm", "mẹ", "dì", "cô"]},
    {"id": "ong_chu_kho_tinh", "label": "Ông chủ khó tính", "gender": "m", "skin": "#e0b38d", "hairStyle": "silver_combed", "hairCol": "#87847f", "shirtCol": "#4f463f", "accentCol": "#c84638", "glasses": "square", "accessory": "tie", "facialHair": "goatee", "hat": "none", "outfit": "suit", "defaultVoiceHint": "male_old", "keywords": ["ông chủ", "chủ trọ", "bố"]},
    {"id": "be_thong_minh", "label": "Bạn nhỏ thông minh", "gender": "m", "skin": "#f4d5b8", "hairStyle": "short_wave", "hairCol": "#1e1b18", "shirtCol": "#e6a938", "accentCol": "#3e7094", "glasses": "none", "accessory": "none", "facialHair": "none", "hat": "cap", "outfit": "hoodie", "defaultVoiceHint": "female_young", "keywords": ["bé", "con", "đứa trẻ", "tiểu đệ"]},
]

EXPRESSIONS = [
    {"id": "binh_thuong", "label": "Bình thường", "keywords": ["bình thường", "điềm tĩnh", "ổn"]},
    {"id": "vui", "label": "Vui vẻ", "keywords": ["vui", "cười", "phấn khởi", "hào hứng"]},
    {"id": "hoang_loan", "label": "Hoảng loạn", "keywords": ["hoảng", "cuống", "sợ", "chết rồi"]},
    {"id": "soc", "label": "Sốc / Há hốc", "keywords": ["sốc", "bàng hoàng", "choáng", "há hốc"]},
    {"id": "nghi_ngo", "label": "Nghi ngờ", "keywords": ["nghi", "hoài nghi", "khó hiểu", "lạ"]},
    {"id": "gian", "label": "Giận / Căng", "keywords": ["giận", "bực", "tức", "cáu"]},
    {"id": "do_mo_hoi", "label": "Đổ mồ hôi", "keywords": ["mồ hôi", "lo", "áp lực", "nóng"]},
    {"id": "suy_ngam", "label": "Suy ngẫm", "keywords": ["suy nghĩ", "trầm ngâm", "ngẫm", "thở dài"]},
    {"id": "tu_tin", "label": "Tự tin", "keywords": ["tự tin", "vênh", "chắc chắn", "kiêu"]},
    {"id": "buon", "label": "Buồn bã", "keywords": ["buồn", "tiếc", "chán", "thất vọng"]},
    {"id": "giai_thich", "label": "Giải thích", "keywords": ["giải thích", "nói", "kể", "phân tích"]},
    {"id": "ngac_nhien", "label": "Ngạc nhiên", "keywords": ["ngạc nhiên", "ồ", "bất ngờ", "ngớ người"]},
]

POSES = [
    {"id": "mac_dinh", "label": "Mặc định đứng quầy", "keywords": ["mặc định", "đứng", "bình thường"]},
    {"id": "om_dau", "label": "Ôm đầu hoảng loạn", "keywords": ["ôm đầu", "vò đầu", "cuống"]},
    {"id": "nhun_vai", "label": "Nhún vai mở 2 tay", "keywords": ["nhún vai", "mở tay", "bất lực"]},
    {"id": "chi_tay", "label": "Giơ ngón chỉ điểm", "keywords": ["chỉ tay", "nhắc nhở", "giơ tay", "lưu ý"]},
    {"id": "cam_dien_thoai", "label": "Cầm điện thoại", "keywords": ["cầm điện thoại", "điện thoại", "gọi điện", "nhắn tin"]},
    {"id": "cam_danh_thiep", "label": "Cầm danh thiếp", "keywords": ["danh thiếp", "đưa thẻ", "cầm thẻ"]},
    {"id": "cam_vi_tien", "label": "Rút ví tiền", "keywords": ["rút ví", "ví tiền", "trả tiền", "tiền"]},
    {"id": "cam_but_do", "label": "Cầm bút đỏ", "keywords": ["bút đỏ", "khoanh đỏ", "sửa bài"]},
    {"id": "cam_sach", "label": "Cầm cuốn sách", "keywords": ["cầm sách", "sách", "tài liệu"]},
    {"id": "cam_ly_ca_phe", "label": "Cầm ly cà phê", "keywords": ["cà phê", "ly nước", "uống nước"]},
    {"id": "xua_tay", "label": "Xua tay từ chối", "keywords": ["xua tay", "từ chối", "ngại", "không lấy"]},
    {"id": "chong_cam", "label": "Chống cằm suy tư", "keywords": ["chống cằm", "nghiền ngẫm", "suy tư"]},
]

RIBBON_STYLES = [
    {"id": "do", "label": "Đỏ son nổi bật", "bg": "#c6392c", "fg": "#fff8e8"},
    {"id": "den", "label": "Đen báo in", "bg": "#211f1d", "fg": "#fff8e8"},
    {"id": "vang", "label": "Vàng nghệ nhấn", "bg": "#e6b332", "fg": "#1e1b18"},
    {"id": "kem", "label": "Kem giấy cổ", "bg": "#efe5cc", "fg": "#b23225"},
    {"id": "xanh_la", "label": "Xanh lá giải pháp", "bg": "#3c7c52", "fg": "#fff8e8"},
    {"id": "xanh_duong", "label": "Xanh dương tin tức", "bg": "#2b6f99", "fg": "#fff8e8"},
    {"id": "cam", "label": "Cam đất cảnh báo", "bg": "#cf672f", "fg": "#fff8e8"},
    {"id": "tim", "label": "Tím than nhấn mạnh", "bg": "#4d3c6b", "fg": "#fff8e8"},
]

INSERTS = [
    {"id": "none", "label": "Không đạo cụ phụ", "desc": "Tập trung nhân vật & tiêu đề xé giấy", "snippet": "dao_cu: none"},
    {"id": "speech_bubble", "label": "Bong bóng thoại comic", "desc": "Khung thoại tròn trắng viền mực đậm", "snippet": "bong_bong: CÂU THOẠI NỔI BẬT!"},
    {"id": "phone_app", "label": "Điện thoại App / Xác nhận", "desc": "Khung điện thoại màn giấy với trạng thái/nút xanh", "snippet": "dao_cu: phone_app | noi_dung: APP TỰ LÀM; 1 TỐI LÀ XONG; CHẠY NGON"},
    {"id": "social_post", "label": "Bài đăng mạng xã hội", "desc": "Thẻ bài đăng kèm tim & bộ đếm nhảy số", "snippet": "dao_cu: social_post | noi_dung: TOÀN ĐIỆN LẠNH; TỰ LÀM APP BẰNG AI!; 512; 0->200 NGƯỜI"},
    {"id": "business_card", "label": "Danh thiếp & Bút đỏ khoanh", "desc": "Zoom danh thiếp + bút đỏ tự khoanh lỗi sai", "snippet": "dao_cu: business_card | noi_dung: BÌNH; LÀM APP CHO TIỆM NHỎ; 0900 123 45; THIẾU 1 SỐ!"},
    {"id": "calendar", "label": "Lịch tuần & Dấu đỏ", "desc": "Lịch T2-CN giấy xé kèm tem chốt lớn", "snippet": "dao_cu: calendar | noi_dung: LỊCH HẸN TUẦN NÀY; 0 KHÁCH"},
    {"id": "book_cover", "label": "Bìa sách nổi bật", "desc": "Sách bìa cứng nghiêng kèm tác giả", "snippet": "dao_cu: book_cover | noi_dung: LỜI NGUYỀN KIẾN THỨC; CHIP & DAN HEATH"},
    {"id": "diagram_callout", "label": "Sơ đồ & Kính lúp zoom", "desc": "Minh họa thiết bị + mũi tên đỏ + vòng phóng to", "snippet": "dao_cu: diagram_callout | noi_dung: MÁY LẠNH; MÃ MÁY: NL-09X24"},
    {"id": "buttons_stack", "label": "Điện thoại 3 nút chọn", "desc": "3 nút màu hiện lần lượt bên trong màn hình", "snippet": "dao_cu: buttons_stack | noi_dung: MÁY LẠNH BỊ LÀM SAO?; KHÔNG MÁT; CHẢY NƯỚC; KÊU TO"},
    {"id": "split_debate", "label": "Chia đôi tranh luận xé giấy", "desc": "2 nửa Đỏ / Xanh rách dọc, 2 nhân vật đối lập", "snippet": "dao_cu: split_debate | doi: dev_tre | noi_dung: LẤY TIỀN?; LÀM GIÚP?"},
    {"id": "metaphor_icon", "label": "Biểu tượng ẩn dụ cắt giấy", "desc": "Đôi mắt / bóng đèn / đồng hồ cắt giấy khổng lồ", "snippet": "dao_cu: metaphor_icon | noi_dung: doi_mat"},
    {"id": "stat_counter", "label": "Thẻ số liệu bật nhảy", "desc": "Thẻ kraft lớn hiển thị con số nhấn mạnh", "snippet": "dao_cu: stat_counter | noi_dung: 10X; NHANH HƠN MỖI NGÀY"},
    {"id": "ribbon_stack", "label": "Chồng băng rôn xé giấy", "desc": "3 tầng băng rôn nhấn ý chốt liên tiếp", "snippet": "dao_cu: ribbon_stack | noi_dung: BƯỚC 1: HIỂU ĐÚNG; BƯỚC 2: THỬ NGAY; BƯỚC 3: TỐI ƯU"},
    {"id": "cta_outro", "label": "Kết kêu gọi 2 nhân vật", "desc": "2 nhân vật mỉm cười + băng rôn chốt thương hiệu", "snippet": "dao_cu: cta_outro | doi: chu_tho_in | noi_dung: XÉ CÁCH NGHĨ CŨ; VIẾT LẠI CÁCH LÀM MỚI!"},
    {"id": "newspaper_clip", "label": "Cắt báo in & Dấu đỏ", "desc": "Mảnh báo rách răng cưa, vệt bút dạ quang vàng & con dấu sự thật", "snippet": "dao_cu: newspaper_clip | noi_dung: TIÊU ĐỀ BÁO CHÍ GÂY SỐC; SỰ THẬT"},
    {"id": "sticky_board", "label": "Bảng ghim giấy nhớ", "desc": "3–4 tờ ghi chú màu nghiêng có băng keo & đinh ghim đỏ", "snippet": "dao_cu: sticky_board | noi_dung: Ý CHÍNH 1; Ý CHÍNH 2; Ý CHÍNH 3"},
    {"id": "before_after", "label": "So sánh Trước / Sau", "desc": "2 thẻ giấy xé đối lập + mũi tên mực đỏ vẽ dần", "snippet": "dao_cu: before_after | noi_dung: Làm tay 3 tiếng; Tự động 5 phút"},
    {"id": "bar_chart", "label": "Biểu đồ cột vẽ mực", "desc": "Biểu đồ ô ly mọc cột mượt từ thấp tới cao nổi đỏ son", "snippet": "dao_cu: bar_chart | noi_dung: Cũ: 20; Thử: 45; Mới: 85; Tối ưu: 120"},
    {"id": "timeline_steps", "label": "Lộ trình dấu sáp", "desc": "3–4 mốc hành động nối đường đứt nét xen kẽ trái phải", "snippet": "dao_cu: timeline_steps | noi_dung: Khởi động; Thử nghiệm; Tối ưu; Bứt phá"},
    {"id": "receipt_bill", "label": "Cuộn hóa đơn giấy xé", "desc": "Hóa đơn trượt xuống, liệt kê khoản mục & đóng khung tổng đỏ", "snippet": "dao_cu: receipt_bill | noi_dung: Trà sữa = 45K; Ăn vặt = 60K; Phí ship = 25K; TỔNG = 130K"},
    {"id": "polaroid_collage", "label": "Ảnh Polaroid dán keo", "desc": "2–3 tấm ảnh Polaroid nghiêng nối sợi chỉ đỏ chữ viết tay", "snippet": "dao_cu: polaroid_collage | noi_dung: Khoảnh khắc 1; Bước ngoặt; Thành quả"},
    {"id": "checklist_pad", "label": "Bảng kẹp Checklist", "desc": "Clipboard tích xanh ✓ / gạch đỏ ✗ từng dòng theo nhịp đọc", "snippet": "dao_cu: checklist_pad | noi_dung: Không thức khuya; Ngủ đủ 7 tiếng; Tắt điện thoại sớm"},
]

METAPHOR_ICONS = [
    {"id": "doi_mat", "label": "Đôi mắt quan sát"},
    {"id": "bong_den", "label": "Bóng đèn ý tưởng"},
    {"id": "dong_ho_cat", "label": "Đồng hồ cát thời gian"},
    {"id": "kinh_lup", "label": "Kính lúp kiểm tra"},
    {"id": "to_tien", "label": "Tờ tiền giá trị"},
    {"id": "banh_rang", "label": "Bánh răng vận hành"},
    {"id": "ten_lua", "label": "Tên lửa tăng tốc"},
    {"id": "nao_bo", "label": "Bộ não tư duy"},
    {"id": "loa", "label": "Loa thông báo"},
    {"id": "khien", "label": "Khiên bảo vệ"},
    {"id": "chia_khoa", "label": "Chìa khóa giải pháp"},
    {"id": "mui_ten", "label": "Mũi tên đột phá"},
]

TEMPLATES = [
    {
        "id": "khach_tu_lam_app",
        "title": "Khách Tự Làm App & Lời Nguyền Kiến Thức",
        "desc": "Câu chuyện đối thoại hài hước 2 chú cháu thợ in với đủ băng rôn xé, đếm số, bút đỏ khoanh thẻ, 3 nút bấm và chia đôi tranh luận.",
        "music": "hai_huoc",
        "counter": "quay_xuong_in",
        "grade": "giay_kraft",
        "script": """TIÊU ĐỀ: Khách Tự Làm App & Lời Nguyền Kiến Thức
BÀN QUẦY: quay_xuong_in
BẢNG MÀU: giay_kraft
NHẠC: hai_huoc
VAI: Bình = dev_tre; Chú = chu_tho_in; Toàn = tho_may_lanh; Cô = co_ban_nuoc

CẢNH: nang_am | nhan: KHÁCH TỰ LÀM APP! | mau_nhan: do
Bình (hoang_loan, om_dau): Chú ơi, chết cháu rồi!

CẢNH: nang_am | nhan: VIBE CODE | nhan2: 1 TỐI LÀ XONG! | mau_nhan: den | dao_cu: phone_app | noi_dung: APP TỰ LÀM; 1 TỐI LÀ XONG; CHẠY NGON
Bình (hoang_loan, om_dau): Khách tự làm cái app một tối là xong.

CẢNH: do_khung_hoang | nhan: KHỎI THUÊ MÌNH! | mau_nhan: vang
Bình (soc, om_dau): Giờ họ khỏi thuê cháu nữa!

CẢNH: xuong_in | nhan: 1 NGƯỜI THÔI MÀ? | mau_nhan: den
Chú (nghi_ngo, mac_dinh): Có một người, làm gì mà cuống lên thế?

CẢNH: xanh_mang_xa_hoi | nhan: 200 NGƯỜI XIN CÁCH LÀM | mau_nhan: vang | dao_cu: social_post | noi_dung: TOÀN ĐIỆN LẠNH; TỰ LÀM APP BẰNG AI!; 512; 0->200 NGƯỜI
KỂ: Anh ấy khoe lên mạng, hai trăm người vào xin cách làm.

CẢNH: tiem_may_lanh | nhan: TIỆM MÁY LẠNH | mau_nhan: do | doi: Toàn
KỂ: Chú lôi em tới tiệm sửa máy lạnh của anh Toàn.

CẢNH: dem_tri_tue | nhan: MÀ CẢ TUẦN... | mau_nhan: kem | dao_cu: calendar | noi_dung: LỊCH HẸN TUẦN NÀY; 0 KHÁCH
Toàn (suy_ngam, mac_dinh): App chạy ngon thật, mà cả tuần chưa ai đặt lịch.

CẢNH: quan_nuoc | nhan: NHỜ CÔ BÁN NƯỚC BẤM THỬ | mau_nhan: kem
KỂ: Em nhờ cô bán nước bên cạnh bấm thử.

CẢNH: xanh_ngoc_diu | bong_bong: MÃ MÁY LÀ CÁI GÌ HẢ CON?
Cô (ngac_nhien, chi_tay): Mới ô đầu tiên cô đã dừng lại hỏi mã máy là gì.

CẢNH: xanh_giai_phap | nhan: ĐỔI THÀNH 3 CÁI NÚT | mau_nhan: den | dao_cu: buttons_stack | noi_dung: MÁY LẠNH BỊ LÀM SAO?; KHÔNG MÁT; CHẢY NƯỚC; KÊU TO
KỂ: Em đổi ô đấy thành ba cái nút: không mát, chảy nước, kêu to.

CẢNH: dem_tri_tue | nhan: CÂY BÚT ĐỎ | nhan2: THIẾU 1 SỐ! | mau_nhan: vang | chuyen: paper_rip | dao_cu: business_card | noi_dung: BÌNH; LÀM APP CHO TIỆM NHỎ; 0900 123 45; THIẾU 1 SỐ!
Chú (giai_thich, cam_but_do): Chú rút cây bút đỏ khoanh một cái. Số điện thoại thiếu mất một số!

CẢNH: do_khung_hoang | nhan: LỜI NGUYỀN KIẾN THỨC | mau_nhan: vang | dao_cu: book_cover | noi_dung: LỜI NGUYỀN KIẾN THỨC; CHIP & DAN HEATH
Chú (giai_thich, mac_dinh): Trong sách gọi là lời nguyền kiến thức. Biết rồi thì quên mất lúc chưa biết.

CẢNH: dem_tri_tue | nhan: THÊM 1 ĐÔI MẮT KHÁC | mau_nhan: vang | dao_cu: metaphor_icon | noi_dung: doi_mat
Bình (vui, mac_dinh): Người ta thuê mình đâu chỉ để làm app, mà để có thêm một đôi mắt khác!

CẢNH: do_khung_hoang | nhan: SỬA 1 Ô, 10 PHÚT | nhan2: BÌNH LUẬN NHÉ! | mau_nhan: den | chuyen: paper_rip | doi: Chú | dao_cu: split_debate | noi_dung: LẤY TIỀN?; LÀM GIÚP?
KỂ: Sửa một ô mười phút, anh em lấy tiền hay làm giúp? Bình luận cho em biết nhé!

CẢNH: do_khung_hoang | nhan: XÉ CÁCH NGHĨ CŨ | nhan2: VIẾT LẠI CÁCH LÀM MỚI! | mau_nhan: den | doi: Chú | dao_cu: cta_outro
Bình (vui, nhun_vai): Theo dõi kênh để xem thêm chuyện nghề thú vị nha!""",
    },
    {
        "id": "bay_tai_chinh_tuoi_25",
        "title": "Bẫy Tài Chính Tuổi 25",
        "desc": "Giải thích bẫy chi tiêu âm thầm bằng ngôn ngữ cắt giấy hài hước, có số liệu nhảy, thẻ sách và câu hỏi tranh luận cuối video.",
        "music": "cong_nghe",
        "counter": "quay_tai_chinh",
        "grade": "bao_cu_sai_gon",
        "script": """TIÊU ĐỀ: Bẫy Tài Chính Tuổi 25
BÀN QUẦY: quay_tai_chinh
BẢNG MÀU: bao_cu_sai_gon
NHẠC: cong_nghe
VAI: Minh = sinh_vien_nam; Thầy = chuyen_gia_tai_chinh; Lan = nu_marketer

CẢNH: do_khung_hoang | nhan: LƯƠNG 15 TRIỆU VẪN HẾT! | mau_nhan: vang
Minh (hoang_loan, om_dau): Tháng nào em cũng cố làm mà cuối tháng vẫn sạch túi!

CẢNH: quay_ngan_hang | nhan: KIỂM TRA LỊCH CHI TIÊU | mau_nhan: den
Thầy (nghi_ngo, cam_vi_tien): Khoan đã, để xem tiền em thật sự chạy đi đâu.

CẢNH: cam_ap_luc | nhan: 35 CỐC TRÀ SỮA? | mau_nhan: do | dao_cu: stat_counter | noi_dung: 3.5TR; CHI VẶT MỖI THÁNG
KỂ: Những khoản nhỏ cộng lại còn đau hơn một khoản lớn.

CẢNH: quan_ca_phe | bong_bong: MỘT CỐC CÓ 50K THÔI MÀ!
Lan (ngac_nhien, cam_ly_ca_phe): Em tưởng mỗi ngày có mấy chục nghìn thì đâu đáng kể.

CẢNH: xanh_giai_phap | nhan: QUY TẮC 50-30-20 | mau_nhan: den | chuyen: paper_rip | dao_cu: ribbon_stack | noi_dung: 50% THIẾT YẾU; 30% TẬN HƯỞNG; 20% TIẾT KIỆM
Thầy (giai_thich, chi_tay): Chia tiền trước khi tiêu, đừng đợi cuối tháng mới cất.

CẢNH: dem_tri_tue | nhan: TIỀN ĐỂ PHỤC VỤ MÌNH | mau_nhan: vang | dao_cu: metaphor_icon | noi_dung: to_tien
Minh (vui, nhun_vai): Hóa ra giàu không chỉ ở lương cao mà ở thói quen giữ tiền.

CẢNH: do_khung_hoang | nhan: LƯƠNG VỀ BẠN LÀM GÌ? | mau_nhan: den | doi: Minh | dao_cu: split_debate | noi_dung: TIÊU TRƯỚC; CẤT TRƯỚC
KỂ: Còn bạn thì sao? Bình luận ngay nhé!""",
    },
    {
        "id": "meo_chot_don_tu_nhien",
        "title": "Vì Sao Khách Hỏi Giá Xong Im Lặng?",
        "desc": "Tình huống bán hàng online gần gũi: tin nhắn khách hỏi giá, cách đổi câu trả lời thành 3 lựa chọn rõ ràng.",
        "music": "hai_huoc",
        "counter": "quay_thu_ngan",
        "grade": "phim_nhua_70s",
        "script": """TIÊU ĐỀ: Vì Sao Khách Hỏi Giá Xong Im Lặng?
BÀN QUẦY: quay_thu_ngan
BẢNG MÀU: phim_nhua_70s
NHẠC: hai_huoc
VAI: Hà = chu_shop; Anh = ceo_nam; Khách = sinh_vien_nu

CẢNH: cua_hang_ban_le | nhan: HỎI GIÁ XONG... IM RE! | mau_nhan: do
Hà (buon, nhun_vai): Một ngày hai chục khách nhắn hỏi giá xong biến mất luôn anh ơi.

CẢNH: xanh_mang_xa_hoi | nhan: BÀI HỌC BÁN HÀNG | mau_nhan: vang | dao_cu: social_post | noi_dung: SHOP CỦA HÀ; ÁO ĐẸP GIÁ TỐT!; 128; 0->42 TIN NHẮN
KỂ: Hộp thư đầy ắp nhưng đơn chẳng nhảy.

CẢNH: xanh_ngoc_diu | bong_bong: BÁO GIÁ XONG KHÔNG GỢI Ý GÌ!
Anh (giai_thich, chi_tay): Khách không ngại giá, khách ngại phải tự nghĩ câu trả lời tiếp theo.

CẢNH: xanh_giai_phap | nhan: ĐƯA 3 LỰA CHỌN NGAY | mau_nhan: den | chuyen: paper_rip | dao_cu: buttons_stack | noi_dung: BẠN CẦN MẪU NÀO?; ĐI LÀM; ĐI CHƠI; LÀM QUÀ TẶNG
KỂ: Hỏi một câu dễ chọn, tỷ lệ khách nhắn lại tăng vọt!

CẢNH: nang_am | nhan: CHỐT ĐƠN DỄ HƠN | mau_nhan: den | dao_cu: phone_app | noi_dung: TỶ LỆ PHẢN HỒI; TĂNG GẤP 3 LẦN; ÁP DỤNG NGAY
Khách (vui, cam_dien_thoai): Đúng kiểu mình cần luôn, gói giúp mình một bộ nhé!

CẢNH: do_khung_hoang | nhan: BẠN THẤY ĐÚNG KHÔNG? | mau_nhan: den | doi: Hà | dao_cu: split_debate | noi_dung: BÁO GIÁ NGẮN; GỢI Ý 3 MẪU
KỂ: Bạn hay trả lời khách theo cách nào? Chia sẻ ở bình luận nha!""",
    },
    {
        "id": "bai_hoc_lam_viec_thong_minh",
        "title": "Làm 12 Tiếng Mà Vẫn Chưa Xong Việc",
        "desc": "Chủ đề năng suất & tư duy hệ thống với bố cục giấy cắt hiện đại, phòng công nghệ và kính lúp phóng to điểm nghẽn.",
        "music": "cong_nghe",
        "counter": "ban_dev_tech",
        "grade": "tap_chi_hien_dai",
        "script": """TIÊU ĐỀ: Làm 12 Tiếng Mà Vẫn Chưa Xong Việc
BÀN QUẦY: ban_dev_tech
BẢNG MÀU: tap_chi_hien_dai
NHẠC: cong_nghe
VAI: Hùng = streamer; Thảo = nha_thiet_ke

CẢNH: van_phong_dev | nhan: CÀY 12 TIẾNG MỖI NGÀY | mau_nhan: do | bo_cuc: left_spotlight | goc_may: ken_in
Hùng (do_mo_hoi, om_dau): Sáng mở máy tới tối mịt mà việc vẫn chất thành núi.

CẢNH: cam_ap_luc | nhan: LỊCH KÍN MÍT | mau_nhan: den | ban: low_ledge | dao_cu: bar_chart | noi_dung: Họp vặt: 4; Lướt web: 3; Tin nhắn: 2; Việc thật: 1.5
KỂ: Bóc tách một ngày mới giật mình: việc thật chỉ chiếm chưa tới hai tiếng!

CẢNH: xanh_ngoc_diu | nhan: SO SÁNH 2 KIỂU LÀM | mau_nhan: vang | ban: floating_collage | dao_cu: before_after | noi_dung: Đa nhiệm 12 tiếng; Tập trung 90 phút
Thảo (giai_thich, chi_tay): Đừng cố chạy nhanh hơn khi chưa cắt bỏ việc ngốn giờ nhất.

CẢNH: xanh_giai_phap | nhan: LỘ TRÌNH 4 BƯỚC | mau_nhan: den | chuyen: page_curl | ban: low_ledge | dao_cu: timeline_steps | noi_dung: Tắt thông báo; Chặn lịch 90p; Gom việc nhỏ; Tổng kết cuối ngày
KỂ: Chọn đúng ba việc tạo kết quả thật, phần còn lại xử lý sau.

CẢNH: san_thuong_dem | nhan: NHẸ ĐẦU MÀ HIỆU QUẢ | mau_nhan: vang | chuyen: zoom_rip | doi: Hùng | dao_cu: cta_outro
Thảo (vui, cam_ly_ca_phe): Bớt bận vô ích để còn thời gian sống vui hơn nhé!""",
    },
    {
        "id": "bi_mat_chim_moi_hoa_don",
        "title": "Hóa Đơn Cà Phê & Chiêu Chim Mồi",
        "desc": "Cấu trúc Báo chí điều tra → Hóa đơn xé giấy → Bảng ghim ý tưởng → Ảnh Polaroid kỷ niệm cực cuốn.",
        "music": "hai_huoc",
        "counter": "quay_quan_nuoc",
        "grade": "bao_cu_sai_gon",
        "script": """TIÊU ĐỀ: Hóa Đơn Cà Phê & Chiêu Chim Mồi
BÀN QUẦY: quay_quan_nuoc
BẢNG MÀU: bao_cu_sai_gon
NHẠC: hai_huoc
VAI: Minh = ceo_nam; Trang = nu_marketer

CẢNH: xam_giay_bao | nhan: BÁO CÁO GIÁ BÁN | mau_nhan: den | ban: spotlight_no_desk | dao_cu: newspaper_clip | noi_dung: VÌ SAO BẠN LUÔN CHỌN LY LỚN?; MỒI NHỬ
KỂ: Không ai tự nhiên chọn ly lớn nhất nếu quán không đặt một chiếc bẫy ngay ở giữa!

CẢNH: quan_ca_phe | nhan: TỜ HÓA ĐƠN GÂY LÚ | mau_nhan: vang | chuyen: paper_drop | ban: low_ledge | dao_cu: receipt_bill | noi_dung: Size Nhỏ = 39K; Size Vừa = 49K; Size Lớn = 55K; CHÊNH LỆCH = +6K
Trang (ngac_nhien, cam_ly_ca_phe): Nhìn size vừa bốn chín nghìn rồi size lớn chỉ năm lăm nghìn, ai mà không nâng cấp?

CẢNH: vang_phat_hien | nhan: 3 CHIÊU TÂM LÝ | mau_nhan: do | chuyen: paper_rip_diag | ban: floating_collage | dao_cu: sticky_board | noi_dung: Mỏ neo giá; Chim mồi ở giữa; Ảo giác lời to
Minh (giai_thich, chi_tay): Quán không mong bán ly vừa. Ly vừa sinh ra chỉ để làm nền cho ly lớn.

CẢNH: tim_bi_an | nhan: HỒ SƠ THỰC TẾ | mau_nhan: kem | chuyen: page_curl | ban: low_ledge | dao_cu: polaroid_collage | noi_dung: Chụp menu; So giá từng ml; Mua đúng nhu cầu
KỂ: Lần tới cầm menu, thử che size vừa đi là bạn sẽ thấy giá thật ngay!

CẢNH: xanh_la_tuoi | nhan: TỈNH TÁO CHỐT ĐƠN | mau_nhan: den | bo_cuc: closeup_dramatic
Trang (vui, nhun_vai): Uống ngon mà ví vẫn dày, chia sẻ ngay cho hội bạn mê cà phê nhé!""",
    },
    {
        "id": "thoi_quen_ngu_ngon_checklist",
        "title": "Thức Khuya & Checklist Ngủ Sâu",
        "desc": "Cấu trúc Sức khỏe nhẹ nhàng: Bảng kẹp Checklist → Biểu đồ năng lượng → Bàn khám bác sĩ.",
        "music": "nhe_nhang",
        "counter": "ban_bac_si",
        "grade": "xanh_gach_vintage",
        "script": """TIÊU ĐỀ: Thức Khuya & Checklist Ngủ Sâu
BÀN QUẦY: ban_bac_si
BẢNG MÀU: xanh_gach_vintage
NHẠC: nhe_nhang
VAI: BS = bac_si; An = sinh_vien_nu

CẢNH: san_thuong_dem | nhan: 2 GIỜ SÁNG VẪN LƯỚT | mau_nhan: cam | bo_cuc: right_spotlight | goc_may: ken_out
An (do_mo_hoi, cam_dien_thoai): Nằm nhắm mắt cả tiếng mà đầu cứ tua đủ thứ chuyện chẳng ngủ được.

CẢNH: phong_kham | nhan: KIỂM TRA 4 THÓI QUEN | mau_nhan: do | chuyen: page_curl | ban: low_ledge | dao_cu: checklist_pad | noi_dung: x Lướt điện thoại trên giường; x Uống trà sau 4 giờ chiều; Hạ nhiệt độ phòng mát; Tắt đèn vàng sớm
BS (giai_thich, chi_tay): Chỉ cần dính hai gạch đỏ thôi là não bạn đã tưởng vẫn đang ban ngày rồi!

CẢNH: xanh_ngoc_diu | nhan: NĂNG LƯỢNG HÔM SAU | mau_nhan: vang | chuyen: paper_rip_diag | ban: floating_collage | dao_cu: bar_chart | noi_dung: Ngủ 4h: 30; Ngủ 5h: 48; Ngủ 7h: 88; Ngủ 8h: 96
KỂ: Thêm đúng hai tiếng ngủ sâu, sự tập trung sáng hôm sau tăng gấp ba lần.

CẢNH: kem_sang_tao | nhan: BÍ KÍP 10 PHÚT | mau_nhan: xanh_la | chuyen: paper_drop | ban: low_ledge | dao_cu: timeline_steps | noi_dung: Cất máy xa giường; Thở chậm 4 nhịp; Ghi 3 việc mai làm
BS (vui, chong_cam): Áp dụng tối nay thôi, sáng mai tỉnh dậy bạn sẽ biết ơn chính mình.

CẢNH: nang_am | nhan: NGỦ NGON NHÉ! | mau_nhan: den | chuyen: zoom_rip | bo_cuc: hero_center
An (vui, nhun_vai): Bạn thường ngủ lúc mấy giờ? Bình luận thú nhận đi nha!""",
    },
]

TOTAL_COMBINATIONS = len(BACKDROPS) * len(PAPER_GRADES) * len(COUNTERS) * len(INSERTS) * len(CHARACTERS)
TOTAL_BACKDROP_PAPER = len(BACKDROPS) * len(PAPER_GRADES)
TOTAL_CHAR_STATES = len(CHARACTERS) * len(EXPRESSIONS) * len(POSES)
TOTAL_INSERT_RIBBONS = len(INSERTS) * len(RIBBON_STYLES)
TOTAL_COMPONENTS = TOTAL_BACKDROP_PAPER + TOTAL_CHAR_STATES + TOTAL_INSERT_RIBBONS + len(COUNTERS) + len(METAPHOR_ICONS)

CATALOG = {
    "version": 1,
    "engine": "cat_giay",
    "totals": {
        "backdrops": len(BACKDROPS),
        "interiors": sum(1 for b in BACKDROPS if b["kind"] == "interior"),
        "sunbursts": sum(1 for b in BACKDROPS if b["kind"] == "sunburst"),
        "paper_grades": len(PAPER_GRADES),
        "counters": len(COUNTERS),
        "characters": len(CHARACTERS),
        "expressions": len(EXPRESSIONS),
        "poses": len(POSES),
        "inserts": len(INSERTS),
        "ribbon_styles": len(RIBBON_STYLES),
        "metaphor_icons": len(METAPHOR_ICONS),
        "combinations": TOTAL_COMBINATIONS,
        "backdrop_paper_combos": TOTAL_BACKDROP_PAPER,
        "character_states": TOTAL_CHAR_STATES,
        "insert_ribbon_combos": TOTAL_INSERT_RIBBONS,
        "components": TOTAL_COMPONENTS,
    },
    "backdrops": BACKDROPS,
    "paper_grades": PAPER_GRADES,
    "counters": COUNTERS,
    "characters": CHARACTERS,
    "expressions": EXPRESSIONS,
    "poses": POSES,
    "ribbon_styles": RIBBON_STYLES,
    "inserts": INSERTS,
    "metaphor_icons": METAPHOR_ICONS,
    "templates": TEMPLATES,
}


def write_outputs() -> None:
    ENGINE_OUT.parent.mkdir(parents=True, exist_ok=True)
    WEB_OUT.parent.mkdir(parents=True, exist_ok=True)

    ENGINE_OUT.write_text(json.dumps(CATALOG, ensure_ascii=False, indent=2), encoding="utf-8")

    ts = f"""// Auto-generated by scripts/build_papercut_catalog.py — DO NOT EDIT MANUALLY.
export interface PaperCutBackdrop {{
  id: string;
  label: string;
  kind: 'interior' | 'sunburst';
  category: string;
  palette: string[];
  keywords: string[];
}}

export interface PaperCutGrade {{
  id: string;
  label: string;
  tint: string;
  grain: number;
  vignette: number;
  contrast: number;
}}

export interface PaperCutCounter {{
  id: string;
  label: string;
  wood: string;
  woodDark: string;
  left: string;
  right: string;
}}

export interface PaperCutCharacter {{
  id: string;
  label: string;
  gender: 'm' | 'f';
  skin: string;
  hairStyle: string;
  hairCol: string;
  shirtCol: string;
  accentCol: string;
  glasses: string;
  accessory: string;
  facialHair: string;
  hat: string;
  outfit: string;
  defaultVoiceHint: string;
  keywords: string[];
}}

export interface PaperCutSimpleItem {{
  id: string;
  label: string;
  keywords?: string[];
}}

export interface PaperCutRibbonStyle {{
  id: string;
  label: string;
  bg: string;
  fg: string;
}}

export interface PaperCutInsert {{
  id: string;
  label: string;
  desc: string;
  snippet: string;
}}

export interface PaperCutTemplate {{
  id: string;
  title: string;
  desc: string;
  music: string;
  counter: string;
  grade: string;
  script: string;
}}

export const PAPERCUT_TOTAL_COMBINATIONS = {TOTAL_COMBINATIONS};
export const PAPERCUT_TOTAL_COMPONENTS = {TOTAL_COMPONENTS};
export const PAPERCUT_BACKDROP_PAPER_COUNT = {TOTAL_BACKDROP_PAPER};
export const PAPERCUT_CHAR_STATE_COUNT = {TOTAL_CHAR_STATES};
export const PAPERCUT_INSERT_RIBBON_COUNT = {TOTAL_INSERT_RIBBONS};

export const PAPERCUT_BACKDROPS: PaperCutBackdrop[] = {json.dumps(BACKDROPS, ensure_ascii=False, indent=2)};

export const PAPERCUT_PAPER_GRADES: PaperCutGrade[] = {json.dumps(PAPER_GRADES, ensure_ascii=False, indent=2)};

export const PAPERCUT_COUNTERS: PaperCutCounter[] = {json.dumps(COUNTERS, ensure_ascii=False, indent=2)};

export const PAPERCUT_CHARACTERS: PaperCutCharacter[] = {json.dumps(CHARACTERS, ensure_ascii=False, indent=2)};

export const PAPERCUT_EXPRESSIONS: PaperCutSimpleItem[] = {json.dumps(EXPRESSIONS, ensure_ascii=False, indent=2)};

export const PAPERCUT_POSES: PaperCutSimpleItem[] = {json.dumps(POSES, ensure_ascii=False, indent=2)};

export const PAPERCUT_RIBBON_STYLES: PaperCutRibbonStyle[] = {json.dumps(RIBBON_STYLES, ensure_ascii=False, indent=2)};

export const PAPERCUT_INSERTS: PaperCutInsert[] = {json.dumps(INSERTS, ensure_ascii=False, indent=2)};

export const PAPERCUT_METAPHOR_ICONS: PaperCutSimpleItem[] = {json.dumps(METAPHOR_ICONS, ensure_ascii=False, indent=2)};

export const PAPERCUT_TEMPLATES: PaperCutTemplate[] = {json.dumps(TEMPLATES, ensure_ascii=False, indent=2)};

export const PAPERCUT_TRANSITIONS = [
  {{ id: 'auto', label: 'Tự động xoay đa dạng (Khuyên dùng)' }},
  {{ id: 'paper_rip', label: 'Xé giấy dọc' }},
  {{ id: 'paper_rip_diag', label: 'Xé giấy chéo năng động' }},
  {{ id: 'page_curl', label: 'Lật trang giấy cổ' }},
  {{ id: 'paper_drop', label: 'Thả tờ giấy nảy' }},
  {{ id: 'zoom_rip', label: 'Phóng xuyên lỗ rách' }},
  {{ id: 'paper_slide', label: 'Trượt tờ giấy' }},
  {{ id: 'snap_cut', label: 'Cắt nhanh sắc nét' }},
];
"""
    WEB_OUT.write_text(ts, encoding="utf-8")
    print(f"PAPERCUT_CATALOG_OK combos={TOTAL_COMBINATIONS:,} components={TOTAL_COMPONENTS:,} backdrops={len(BACKDROPS)} chars={len(CHARACTERS)}")


if __name__ == "__main__":
    write_outputs()
