# -*- coding: utf-8 -*-
"""Mở rộng shared/scene_catalog.json từ 20 ngách (320 cảnh) lên 32 ngách × 20 cảnh = 640 cảnh procedural.
100% tiếng Việt, 0 CJK, tái sử dụng đúng bộ props/arch/enum đã được scene_engine.js hỗ trợ.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT_PATH = os.path.join(ROOT, 'shared', 'scene_catalog.json')

TIMES = ('sang', 'chieu', 'hoang_hon', 'dem', 'mua')
ANGLES = ('wide', 'left', 'right', 'corner', 'hallway', 'balcony', 'counter', 'exterior')
ANGLE_LABELS = {
    'wide': 'toàn cảnh',
    'left': 'góc trái',
    'right': 'góc phải',
    'corner': 'góc sâu',
    'hallway': 'hành lang',
    'balcony': 'ban công',
    'counter': 'quầy trực',
    'exterior': 'mặt tiền',
}
TIME_LABELS = {
    'sang': 'sáng',
    'chieu': 'chiều',
    'hoang_hon': 'hoàng hôn',
    'dem': 'đêm',
    'mua': 'ngày mưa',
}

TIME_PALS = {
    'sang':      ['#f8fafc', '#e2e8f0', '#2563eb'],
    'chieu':     ['#fef3c7', '#fde68a', '#b45309'],
    'hoang_hon': ['#fed7aa', '#fdba74', '#c2410c'],
    'dem':       ['#1e293b', '#0f172a', '#38bdf8'],
    'mua':       ['#cbd5e1', '#94a3b8', '#334155'],
}


def slug(s: str) -> str:
    x = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    x = ''.join(c for c in x if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '_', x).strip('_')


# 12 ngách đời sống mới (mỗi ngách 20 cảnh đa góc/thời điểm/bối cảnh)
NEW_NICHES = [
    ('chung_khoan', 'ck', 'Chứng khoán & Tài sản số', '📈', 'phong', 'finance_banking', 'carpet',
     ['stock_screens', 'chart_wall', 'exec_desk', 'conference_table', 'city_window', 'pendant_lights', 'reception_desk'],
     ['Sàn giao dịch cổ phiếu', 'Phòng phân tích kỹ thuật', 'Quầy tư vấn đầu tư', 'Phòng họp chiến lược quỹ', 'Sảnh trung tâm tài chính']),
    ('bat_dong_san', 'bd', 'Bất động sản & Nhà mẫu', '🏢', 'phong', 'office_suite', 'marble',
     ['model_building', 'reception_desk', 'city_window', 'sofa_lounge', 'glass_partition', 'potted_plant', 'crane_site'],
     ['Sa bàn dự án căn hộ', 'Nhà mẫu penthouse', 'Văn phòng sàn giao dịch', 'Công trường đang thi công', 'Phòng ký kết đặt cọc']),
    ('y_khoa_tham_my', 'yt', 'Nha khoa & Thẩm mỹ viện', '✨', 'phong', 'health_medical', 'marble',
     ['dental_chair', 'spa_bed', 'vanity_mirror', 'reception_desk', 'potted_plant', 'pendant_lights', 'salon_mirrors'],
     ['Phòng khám nha khoa', 'Phòng chăm sóc da chuyên sâu', 'Sảnh tư vấn thẩm mỹ', 'Khu soi da công nghệ cao', 'Phòng phục hồi thư giãn']),
    ('san_khau_giai_tri', 'sk', 'Sân khấu & Studio Âm nhạc', '🎤', 'hoi_truong', 'tech_media_stage', 'stage',
     ['stage_led', 'camera_rig', 'podcast_desk', 'stream_ringlight', 'pendant_lights', 'cinema_screen', 'sofa_lounge'],
     ['Sân khấu đêm nhạc', 'Phòng thu âm thanh', 'Hậu trường nghệ sĩ', 'Phòng quay talkshow', 'Phòng dựng phim hậu kỳ']),
    ('hang_khong_bien', 'hb', 'Hàng không, Du thuyền & Cảng', '🚢', 'san_bay', 'transport_travel', 'marble',
     ['airplane_seats', 'cockpit_panel', 'city_window', 'pool_infinity', 'palm_beach', 'reception_desk', 'boats_river'],
     ['Buồng lái cơ trưởng', 'Phòng chờ thương gia', 'Boong du thuyền ngắm biển', 'Cầu cảng đón tàu', 'Sảnh check-in quốc tế']),
    ('van_hoa_di_san', 'vd', 'Di sản Việt & Đền Chùa Cổ', '🏯', 'que', 'nature_rural_vn', 'tile',
     ['pagoda_roof', 'village_gate', 'lotus_pond', 'lantern_row', 'altar_decor', 'tet_blossom', 'flower_stand'],
     ['Cổng đình làng cổ kính', 'Sân chùa thanh tịnh', 'Phố đèn lồng cổ xưa', 'Hồ sen trước đền', 'Không gian bảo tồn di sản']),
    ('an_ninh_cuu_ho', 'an', 'An ninh & Phản ứng nhanh', '🚨', 'phong', 'law_public', 'concrete',
     ['evidence_board', 'interrogation_table', 'stock_screens', 'city_window', 'glass_partition', 'pendant_lights', 'street_lamp'],
     ['Trung tâm điều phối an ninh', 'Phòng họp khẩn cấp', 'Khu trực ban đêm', 'Hành lang kiểm soát', 'Bãi tập kết xe tuần tra']),
    ('khoi_nghiep_so', 'kn', 'Coworking, Lab AI & Livestream', '💻', 'phong', 'tech_media_stage', 'wood',
     ['open_desks', 'server_racks', 'esports_desks', 'stream_ringlight', 'whiteboard', 'coffee_machine', 'potted_plant'],
     ['Không gian làm việc chung', 'Phòng thí nghiệm AI', 'Phòng livestream bán hàng', 'Phòng họp ý tưởng nhanh', 'Khu máy chủ dữ liệu']),
    ('thuong_mai_dt', 'tm', 'Kho vận & Đóng gói TMĐT', '📦', 'xuong', 'industry_logistics', 'concrete',
     ['warehouse_racks', 'factory_belt', 'reception_desk', 'pendant_lights', 'supermarket_aisle', 'phone_counter', 'flag_banner'],
     ['Khu đóng gói đơn hàng', 'Kho kệ hàng trung tâm', 'Băng chuyền phân loại', 'Quầy giao nhận nhanh', 'Phòng điều phối vận đơn']),
    ('dao_tao_ky_nang', 'dt', 'Hội thảo & Workshop Thực chiến', '🎓', 'hoi_truong', 'education_campus', 'carpet',
     ['conference_table', 'whiteboard', 'stage_led', 'bookshelf', 'potted_plant', 'pendant_lights', 'sofa_lounge'],
     ['Hội trường diễn thuyết', 'Lớp học workshop nhóm', 'Phòng cố vấn 1 kèm 1', 'Khu đọc sách tự học', 'Sảnh đón học viên']),
    ('thu_cung_doi_song', 'tc', 'Làm vườn, Thủ công & Đời sống', '🪴', 'que', 'sports_wellness', 'grass',
     ['greenhouse_rows', 'flower_stand', 'potted_plant', 'cafe_tables', 'kitchen_island', 'washer_row', 'tents_camp'],
     ['Vườn ươm cây cảnh', 'Xưởng gốm thủ công', 'Tiệm hoa tươi góc phố', 'Sân cắm trại cuối tuần', 'Góc chăm sóc thú cưng']),
    ('to_am_hien_dai', 'ta', 'Biệt thự, Chung cư & Rooftop', '🌇', 'phong', 'home_living', 'wood',
     ['tv_console', 'sofa_lounge', 'kitchen_island', 'balcony_rail', 'pool_infinity', 'bed_modern', 'wardrobe'],
     ['Phòng khách chung cư cao cấp', 'Ban công view thành phố', 'Bếp đảo hiện đại', 'Sân thượng hồ bơi vô cực', 'Phòng ngủ tối giản']),
]

# Bổ sung 4 cảnh mới cho mỗi ngách cũ (16 -> 20 cảnh)
EXISTING_EXTRAS = {
    'van_phong': ('office_suite', 'wood', ['open_desks', 'glass_partition', 'whiteboard', 'coffee_machine', 'city_window', 'pendant_lights'], 'Góc làm việc sáng tạo'),
    'am_thuc': ('cafe_dining', 'tile', ['pho_stall', 'coffee_machine', 'bakery_case', 'cafe_tables', 'lantern_string', 'street_tables'], 'Góc ẩm thực đặc sản Việt'),
    'nha_o': ('home_living', 'wood', ['sofa_lounge', 'dining_table', 'tv_console', 'kitchen_island', 'potted_plant', 'balcony_rail'], 'Góc sinh hoạt gia đình'),
    'y_te': ('health_medical', 'marble', ['hospital_bed', 'iv_monitor', 'pharmacy_shelf', 'reception_desk', 'potted_plant', 'glass_partition'], 'Khu chăm sóc sức khỏe'),
    'giao_duc': ('education_campus', 'tile', ['bookshelf', 'whiteboard', 'conference_table', 'kids_shelves', 'potted_plant', 'city_window'], 'Góc tự học và nghiên cứu'),
    'phap_ly': ('law_public', 'marble', ['gavel_bench', 'evidence_board', 'exec_desk', 'bookshelf', 'flag_banner', 'glass_partition'], 'Phòng hồ sơ pháp lý'),
    'tai_chinh': ('finance_banking', 'marble', ['bank_counter', 'atm_kiosk', 'stock_screens', 'chart_wall', 'exec_desk', 'gold_counter'], 'Phòng tư vấn tài chính'),
    'ban_le': ('retail_fashion', 'tile', ['fashion_rack', 'supermarket_aisle', 'phone_counter', 'vn_signboard', 'reception_desk', 'pendant_lights'], 'Góc trưng bày sản phẩm'),
    'cong_nghe': ('tech_media_stage', 'wood', ['server_racks', 'esports_desks', 'camera_rig', 'podcast_desk', 'vr_pod', 'stream_ringlight'], 'Góc công nghệ và media'),
    'giao_thong': ('transport_travel', 'asphalt', ['metro_seats', 'train_platform', 'gas_pump', 'parking_pillars', 'airplane_seats', 'car_interior'], 'Điểm trung chuyển hiện đại'),
    'do_thi': ('street_urban_vn', 'asphalt', ['vn_shophouses', 'vn_alley', 'bridge_lights', 'street_lamp', 'vn_signboard', 'cafe_tables'], 'Góc phố Việt Nam'),
    'thien_nhien': ('nature_rural_vn', 'grass', ['pine_trees', 'halong_rocks', 'palm_beach', 'rice_field', 'lotus_pond', 'moon_mist'], 'Góc thiên nhiên Việt Nam'),
    'cong_nghiep': ('industry_logistics', 'concrete', ['factory_belt', 'warehouse_racks', 'crane_site', 'car_lift', 'solar_panels', 'pendant_lights'], 'Khu kỹ thuật vận hành'),
    'the_thao': ('sports_wellness', 'stage', ['gym_rack', 'boxing_ring', 'yoga_mats', 'stadium_pitch', 'court_net', 'pool_infinity'], 'Khu tập luyện chuyên sâu'),
    'khach_san': ('hospitality_events', 'carpet', ['hotel_desk', 'chandelier', 'wedding_arch', 'pool_infinity', 'bar_stools', 'sofa_lounge'], 'Không gian tiệc và nghỉ dưỡng'),
    'kich_tinh': ('mystery_drama_night', 'concrete', ['interrogation_table', 'evidence_board', 'parking_pillars', 'vn_alley', 'elevator_doors', 'street_lamp'], 'Góc đối chất kịch tính'),
    'le_tet': ('home_living', 'tile', ['tet_blossom', 'altar_decor', 'lantern_row', 'flower_stand', 'dining_table', 'village_gate'], 'Không khí sum họp lễ Tết'),
    'dich_vu': ('cafe_dining', 'wood', ['salon_mirrors', 'washer_row', 'car_showroom', 'moto_showroom', 'cafe_tables', 'reception_desk'], 'Không gian dịch vụ khách hàng'),
    'nong_nghiep': ('nature_rural_vn', 'grass', ['rice_field', 'greenhouse_rows', 'herb_cabinets', 'boats_river', 'market_canopy', 'village_gate'], 'Không gian nông nghiệp sạch'),
    'tuong_lai': ('tech_media_stage', 'marble', ['futuristic_sky', 'vr_pod', 'solar_panels', 'stock_screens', 'city_window', 'pendant_lights'], 'Không gian đổi mới tương lai'),
}


def main() -> None:
    data = json.load(open(CAT_PATH, encoding='utf-8'))
    niches = data['niches']
    scenes = data['scenes']
    seen_ids = {s['id'] for s in scenes}
    seen_sigs = {
        f"{s['niche']}|{s['angle']}|{s['time']}|{s['floor']}|{s['sign']}|{','.join(sorted(s['props']))}"
        for s in scenes
    }
    niche_by_id = {n['id']: n for n in niches}

    def add_scene(sc: dict) -> bool:
        sig = f"{sc['niche']}|{sc['angle']}|{sc['time']}|{sc['floor']}|{sc['sign']}|{','.join(sorted(sc['props']))}"
        if sc['id'] in seen_ids or sig in seen_sigs:
            return False
        seen_ids.add(sc['id'])
        seen_sigs.add(sig)
        scenes.append(sc)
        return True

    # 1. Nâng mỗi ngách cũ lên tối thiểu 20 cảnh
    added_existing = 0
    for nid, (arch, floor, prop_pool, base_name) in EXISTING_EXTRAS.items():
        if nid not in niche_by_id:
            continue
        cur_count = sum(1 for s in scenes if s['niche'] == nid)
        label = niche_by_id[nid]['label']
        amb = niche_by_id[nid]['ambDefault']
        step = 0
        while cur_count < 20 and step < 30:
            ang = ANGLES[(step * 3 + len(nid)) % len(ANGLES)]
            tm = TIMES[(step * 2 + cur_count) % len(TIMES)]
            p0 = prop_pool[step % len(prop_pool)]
            p1 = prop_pool[(step + 1) % len(prop_pool)]
            p2 = prop_pool[(step + 2) % len(prop_pool)]
            p3 = prop_pool[(step + 3) % len(prop_pool)]
            props = list(dict.fromkeys([p0, p1, p2, p3]))
            cid = f'{nid}_ext_{step + 1}_{ang}_{tm}'
            ten = f'{base_name} · {ANGLE_LABELS[ang]} {TIME_LABELS[tm]}'
            sign = f'{base_name.upper()[:24]}'
            sc = {
                'id': cid,
                'ten': ten,
                'niche': nid,
                'group': label,
                'arch': arch,
                'time': tm,
                'angle': ang,
                'floor': floor,
                'pal': TIME_PALS[tm],
                'sign': sign,
                'props': props,
                'amb': amb,
                'dark': 1 if tm == 'dem' else 0,
                'k': [f'{base_name.lower()} {ANGLE_LABELS[ang]}', f'{base_name.lower()} {TIME_LABELS[tm]}'],
            }
            if add_scene(sc):
                cur_count += 1
                added_existing += 1
            step += 1

    # 2. Thêm 12 ngách mới × 20 cảnh = 240 cảnh
    added_new_niches = 0
    added_new_scenes = 0
    for nid, pfx, label, icon, amb, arch, floor, prop_pool, places in NEW_NICHES:
        if nid not in niche_by_id:
            niches.append({'id': nid, 'label': label, 'icon': icon, 'ambDefault': amb})
            niche_by_id[nid] = niches[-1]
            added_new_niches += 1
        cur_count = sum(1 for s in scenes if s['niche'] == nid)
        step = 0
        while cur_count < 20 and step < 80:
            place = places[step % len(places)]
            ang = ANGLES[(step + step // len(places) * 2) % len(ANGLES)]
            tm = TIMES[(step * 2 + step // len(places)) % len(TIMES)]
            props = list(dict.fromkeys([
                prop_pool[step % len(prop_pool)],
                prop_pool[(step + 2) % len(prop_pool)],
                prop_pool[(step + 4) % len(prop_pool)],
                prop_pool[(step + 1) % len(prop_pool)],
            ]))
            cid = f'{pfx}_{slug(place)}_{step + 1}'[:42].rstrip('_')
            ten = f'{place} ({ANGLE_LABELS[ang]}, {TIME_LABELS[tm]})'
            sc = {
                'id': cid,
                'ten': ten,
                'niche': nid,
                'group': label,
                'arch': arch,
                'time': tm,
                'angle': ang,
                'floor': floor,
                'pal': TIME_PALS[tm],
                'sign': place.upper()[:26],
                'props': props,
                'amb': amb,
                'dark': 1 if tm == 'dem' else 0,
                'k': [place.lower(), f'{place.lower()} {TIME_LABELS[tm]}', f'{place.lower()} {ANGLE_LABELS[ang]}'],
            }
            if add_scene(sc):
                cur_count += 1
                added_new_scenes += 1
            step += 1

    data['version'] = 6
    data['niches'] = niches
    data['scenes'] = scenes
    with open(CAT_PATH, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    print(f'[expand_scenes] Done: {len(niches)} niches (+{added_new_niches}), {len(scenes)} scenes (+{added_existing} existing extras, +{added_new_scenes} new niche scenes).')


if __name__ == '__main__':
    main()
