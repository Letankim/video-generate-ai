# -*- coding: utf-8 -*-
"""Sinh kho 10.240+ thành phần minh họa vẽ tay phủ 40 lĩnh vực đời sống & thương mại.

Chạy:
  python scripts/build_components.py          # tạo engine/component_catalog.json + web/src/data/componentCatalog.ts
  python scripts/build_components.py --check  # kiểm tra đồng bộ, >=10000 mục, 40 lĩnh vực, 72 motif, 20 palette, 16 trạng thái, 0 CJK, 0 trùng
"""
from __future__ import annotations

import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'engine'))

import sketch_components as SC  # noqa: E402

CJK_RE = re.compile(r'[\u4E00-\u9FFF\u3040-\u30FF\uAC00-\uD7AF]')

JSON_OUT = os.path.join(ROOT, 'engine', 'component_catalog.json')
TS_OUT = os.path.join(ROOT, 'web', 'src', 'data', 'componentCatalog.ts')
STATS_OUT = os.path.join(ROOT, 'web', 'src', 'data', 'componentStats.ts')


def _slug(s: str) -> str:
    x = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    x = ''.join(c for c in x if unicodedata.category(c) != 'Mn')
    x = re.sub(r'[^a-z0-9]+', '_', x).strip('_')
    return x


# 24 lĩnh vực đời sống & thương mại: (code, prefix, label, palette, default_variants)
# Mỗi concept: (label, motif, extra_keywords[], badge_or_empty)
DOMAINS = [
    ('tam_ly', 'tl', 'Tâm lý & Não bộ', 'psych', [
        ('trì hoãn cảm xúc', 'brain_neural', ['trì hoãn', 'cảm xúc', 'tự vệ', 'né tránh', 'bấm điện thoại'], ''),
        ('hạch hạnh nhân báo động', 'alarm_alert', ['hạch hạnh nhân', 'não sinh tồn', 'báo động giả', 'đe dọa', 'cướp quyền'], '!'),
        ('xao nhãng điện thoại', 'smartphone_feed', ['xao nhãng', 'lướt mạng', 'giảm đau', 'dopamine rẻ tiền', 'nghiện điện thoại'], ''),
        ('chủ nghĩa hoàn hảo', 'mask_mirror', ['hoàn hảo', 'bẫy hoàn hảo', 'mặt nạ', 'sợ thất bại', 'chờ cảm hứng'], ''),
        ('mệt mỏi quyết định', 'battery_energy', ['mệt mỏi', 'quá tải', 'mơ hồ', 'kiệt sức', 'rút cạn pin'], ''),
        ('vòng xoáy tội lỗi', 'brain_neural', ['tội lỗi', 'tự trách', 'vòng lặp', 'tụt dốc', 'luẩn quẩn'], ''),
        ('quy tắc 2 phút', 'hourglass_clock', ['hai phút', '2 phút', 'phá băng', 'bắt đầu nhỏ', 'bánh đà'], '2 PHÚT'),
        ('tha thứ cho bản thân', 'heart_wellness', ['tha thứ', 'chữa lành', 'tự thương', 'tích cực', 'bước nhỏ'], ''),
        ('hiệu ứng Zeigarnik', 'brain_neural', ['zeigarnik', 'vòng lặp mở', 'chạy ngầm', 'việc dở dang', 'nhớ dai'], ''),
        ('áp lực vô hình', 'fire_pressure', ['áp lực', 'căng thẳng', 'stress', 'lo âu', 'nóng ruột'], ''),
        ('tư duy phát triển', 'lightbulb_idea', ['tư duy', 'nhận thức', 'góc nhìn', 'bài học', 'hiểu biết'], ''),
        ('thói quen tích cực', 'chain_break', ['thói quen', 'cắt đứt', 'tự do', 'kỷ luật', 'bứt phá'], ''),
        ('cân bằng nội tâm', 'compass_roadmap', ['bình tĩnh', 'tĩnh tâm', 'cân bằng', 'tỉnh thức', 'hít thở sâu'], ''),
        ('rào cản tâm lý', 'maze_crossroads', ['rào cản', 'phân vân', 'lựa chọn', 'mắc kẹt', 'lối ra'], ''),
    ]),
    ('tai_chinh', 'tc', 'Tài chính & Đầu tư', 'finance', [
        ('quy tắc 50/30/20', 'piggy_vault', ['50/30/20', 'chia lương', 'tiết kiệm', 'ngân sách', 'quản lý tiền'], '50/30/20'),
        ('lãi kép tăng trưởng', 'growth_chart', ['lãi kép', 'tích lũy', '1%', 'bứt phá', 'đường cong'], '1%'),
        ('quỹ dự phòng khẩn cấp', 'shield_security', ['quỹ dự phòng', 'tiết kiệm', 'an toàn', 'khẩn cấp', 'phòng thân'], ''),
        ('tiền lương và chi tiêu', 'money_wealth', ['tiền lương', 'thu nhập', 'rỗng túi', 'chi tiêu', 'ví tiền'], ''),
        ('đầu tư chứng khoán', 'growth_chart', ['chứng khoán', 'cổ phiếu', 'đầu tư', 'thị trường', 'sinh lời'], 'ROI'),
        ('cái bẫy nợ thẻ tín dụng', 'chain_break', ['nợ nần', 'thẻ tín dụng', 'lãi suất', 'trả góp', 'áp lực tài chính'], ''),
        ('giá vàng lập đỉnh', 'money_wealth', ['giá vàng', 'vàng miếng', 'trú ẩn', 'kỷ lục', 'tài sản'], ''),
        ('tự do tài chính', 'trophy_crown', ['tự do tài chính', 'thịnh vượng', 'giàu có', 'mục tiêu', 'độc lập'], ''),
        ('chi phí ẩn sinh hoạt', 'alarm_alert', ['chi phí ẩn', 'lỗ hổng', 'tiền lẻ', 'trà sữa', 'hao hụt'], ''),
        ('kiếm tiền thụ động', 'gears_system', ['thu nhập thụ động', 'hệ thống', 'dòng tiền', 'đòn bẩy'], ''),
        ('đa dạng hóa danh mục', 'compass_roadmap', ['danh mục', 'phân bổ vốn', 'tỷ trọng', 'an toàn vốn'], ''),
        ('lạm phát mất giá', 'fire_pressure', ['lạm phát', 'mất giá', 'sức mua', 'kinh tế vĩ mô'], ''),
        ('kế hoạch nghỉ hưu sớm', 'hourglass_clock', ['nghỉ hưu', 'dài hạn', 'tích sản', 'tương lai'], ''),
        ('thủ thuật chốt lời', 'target_bullseye', ['chốt lời', 'cắt lỗ', 'kỷ luật vốn', 'điểm mua'], ''),
    ]),
    ('cong_nghe', 'cn', 'Công nghệ & AI', 'tech', [
        ('trí tuệ nhân tạo AI', 'ai_robot_chip', ['ai', 'trí tuệ nhân tạo', 'tự động hóa', 'mô hình', 'thuật toán'], 'AI'),
        ('chip bán dẫn vi mạch', 'ai_robot_chip', ['bán dẫn', 'vi mạch', 'chip', 'phần cứng', 'nhà máy chip'], ''),
        ('công cụ lập trình web', 'laptop_workspace', ['lập trình', 'phần mềm', 'code', 'ứng dụng', 'máy tính'], ''),
        ('đám mây và máy chủ', 'globe_network', ['đám mây', 'cloud', 'server', 'dữ liệu', 'kết nối'], ''),
        ('tự động hóa quy trình', 'gears_system', ['tự động', 'workflow', 'tiết kiệm giờ', 'bot', 'năng suất ai'], ''),
        ('câu lệnh prompt chuẩn', 'checklist_plan', ['prompt', 'câu lệnh', 'chia nhỏ', 'mẫu cố định', 'giao vai'], ''),
        ('trợ lý ảo thông minh', 'smartphone_feed', ['trợ lý ảo', 'chatbot', 'di động', 'tương tác'], ''),
        ('phân tích dữ liệu lớn', 'growth_chart', ['dữ liệu', 'big data', 'phân tích', 'báo cáo', 'biểu đồ'], 'DATA'),
        ('tốc độ xử lý siêu nhanh', 'rocket_launch', ['tốc độ', 'tăng tốc', 'hiệu năng', 'bứt phá công nghệ'], ''),
        ('sáng tạo công nghệ mới', 'lightbulb_idea', ['đổi mới', 'phát minh', 'sản phẩm số', 'tính năng'], ''),
        ('bản cập nhật phần mềm', 'target_bullseye', ['cập nhật', 'phiên bản', 'tối ưu', 'nâng cấp'], ''),
        ('pin và phần cứng xanh', 'battery_energy', ['pin', 'năng lượng', 'thiết bị', 'hiệu suất'], ''),
        ('mạng xã hội thuật toán', 'magnet_funnel', ['thuật toán', 'đề xuất', 'mạng xã hội', 'xu hướng'], ''),
        ('chuyển đổi số doanh nghiệp', 'team_people', ['chuyển đổi số', 'công nghệ số', 'văn phòng số'], ''),
    ]),
    ('kinh_doanh', 'kd', 'Kinh doanh & Startup', 'business', [
        ('mô hình khởi nghiệp', 'rocket_launch', ['khởi nghiệp', 'startup', 'gọi vốn', 'ra mắt'], ''),
        ('bắt tay hợp tác chiến lược', 'handshake_deal', ['hợp tác', 'đối tác', 'ký kết', 'thương vụ'], ''),
        ('mục tiêu doanh thu KPI', 'target_bullseye', ['kpi', 'doanh thu', 'mục tiêu', 'chỉ số', 'tăng trưởng'], 'KPI'),
        ('hệ thống vận hành', 'gears_system', ['vận hành', 'quy trình', 'tự chạy', 'quản trị'], ''),
        ('lộ trình mở rộng', 'compass_roadmap', ['lộ trình', 'chiến lược', 'thị trường', 'mở rộng'], ''),
        ('lợi thế cạnh tranh', 'trophy_crown', ['lợi thế', 'dẫn đầu', 'độc quyền', 'thương hiệu mạnh'], ''),
        ('phễu tìm kiếm khách hàng', 'magnet_funnel', ['phễu', 'khách hàng', 'chuyển đổi', 'tiềm năng'], ''),
        ('đội ngũ nòng cốt', 'team_people', ['đội ngũ', 'đồng đội', 'cộng sự', 'xây dựng team'], ''),
        ('ngã rẽ chiến lược', 'maze_crossroads', ['ngã rẽ', 'xoay trục', 'pivot', 'quyết định lớn'], ''),
        ('kiểm soát rủi ro', 'shield_security', ['rủi ro', 'bảo vệ', 'an toàn kinh doanh', 'phòng ngừa'], ''),
        ('báo cáo lợi nhuận', 'growth_chart', ['lợi nhuận', 'doanh số', 'tăng trưởng', 'báo cáo quý'], ''),
        ('bảng kế hoạch kinh doanh', 'checklist_plan', ['kế hoạch', 'checklist', 'triển khai', 'hành động'], ''),
        ('áp lực dòng tiền', 'fire_pressure', ['dòng tiền', 'cháy vốn', 'áp lực', 'cạnh tranh khốc liệt'], ''),
        ('ý tưởng sản phẩm mới', 'lightbulb_idea', ['ý tưởng', 'sản phẩm', 'giải pháp', 'thử nghiệm mvp'], 'MVP'),
    ]),
    ('marketing', 'mk', 'Marketing & Nội dung', 'marketing', [
        ('truyền thông đa kênh', 'megaphone_media', ['marketing', 'quảng cáo', 'chiến dịch', 'lan tỏa'], ''),
        ('phễu chuyển đổi khách hàng', 'magnet_funnel', ['chuyển đổi', 'khách tiềm năng', 'lead', 'bán hàng'], ''),
        ('giữ chân 3 giây đầu', 'hourglass_clock', ['3 giây đầu', 'mở đầu', 'giữ chân', 'tỉ lệ xem hết'], '3 GIÂY'),
        ('quay dựng nội dung số', 'camera_studio', ['quay phim', 'nội dung', 'studio', 'video ngắn', 'sản xuất'], ''),
        ('thương hiệu cá nhân', 'trophy_crown', ['thương hiệu cá nhân', 'uy tín', 'chuyên gia', 'nổi bật'], ''),
        ('tương tác mạng xã hội', 'smartphone_feed', ['tương tác', 'bình luận', 'chia sẻ', 'lượt xem'], ''),
        ('thông điệp chạm cảm xúc', 'heart_wellness', ['storytelling', 'cảm xúc', 'chạm tim', 'câu chuyện'], ''),
        ('đo lường hiệu quả ROAS', 'growth_chart', ['roas', 'hiệu quả', 'lượt tiếp cận', 'tăng trưởng kênh'], 'SEO'),
        ('kịch bản nội dung 30 ngày', 'checklist_plan', ['lịch đăng', '30 ngày', 'kịch bản', 'tuyến bài'], ''),
        ('mục tiêu đúng tệp khách', 'target_bullseye', ['khách mục tiêu', 'chân dung', 'ngách', 'đúng người'], ''),
        ('ý tưởng sáng tạo nội dung', 'lightbulb_idea', ['ý tưởng', 'bắt trend', 'tiêu đề hấp dẫn'], ''),
        ('thị trường toàn cầu', 'globe_network', ['toàn cầu', 'đa nền tảng', 'phủ sóng', 'thị phần'], ''),
        ('cảnh báo nội dung nhàm', 'alarm_alert', ['nhàm chán', 'mất tương tác', 'bị bóp', 'sai tệp'], ''),
        ('xây cộng đồng trung thành', 'team_people', ['cộng đồng', 'khách trung thành', 'nhóm khách'], ''),
    ]),
    ('nang_suat', 'ns', 'Năng suất & Thời gian', 'education', [
        ('làm việc sâu không gián đoạn', 'target_bullseye', ['tập trung', 'làm việc sâu', 'deep work', 'chú tâm'], ''),
        ('kỹ thuật Pomodoro 25 phút', 'hourglass_clock', ['pomodoro', '25 phút', 'quản lý thời gian', 'hẹn giờ'], '25 PHÚT'),
        ('năng lượng buổi sáng', 'battery_energy', ['năng lượng', 'tỉnh táo', 'hiệu suất cao', 'nạp pin'], ''),
        ('danh sách việc cần làm', 'checklist_plan', ['to do', 'ưu tiên', 'việc cần làm', 'sắp xếp'], ''),
        ('báo thức dậy sớm 5 giờ', 'alarm_alert', ['dậy sớm', '5 giờ sáng', 'kỷ luật buổi sáng', 'thói quen sớm'], '5H SÁNG'),
        ('tối ưu góc làm việc', 'laptop_workspace', ['bàn làm việc', 'tối giản', 'gọn gàng', 'hiệu quả'], ''),
        ('tự động hóa việc lặp lại', 'gears_system', ['việc lặp lại', 'tiết kiệm thời gian', 'tối ưu quy trình'], ''),
        ('phá bỏ sự trì trệ', 'chain_break', ['trì trệ', 'lười biếng', 'hành động ngay', 'bứt tốc'], ''),
        ('học nhanh nhớ lâu', 'books_learning', ['ghi nhớ', 'học nhanh', 'ghi chép', 'tóm tắt'], ''),
        ('sắp xếp mục tiêu quý', 'compass_roadmap', ['mục tiêu', 'kế hoạch tuần', 'định hướng', 'okr'], 'OKR'),
        ('ý tưởng sáng suốt', 'lightbulb_idea', ['đột phá', 'sáng kiến', 'giải quyết vấn đề'], ''),
        ('hoàn thành đúng hạn', 'trophy_crown', ['đúng hạn', 'hoàn thành', 'thành tựu', 'kỷ luật'], ''),
        ('cảnh báo ôm đồm việc', 'fire_pressure', ['ôm đồm', 'kiệt sức', 'burnout', 'quá nhiều việc'], ''),
        ('tắt thông báo điện thoại', 'smartphone_feed', ['tắt thông báo', 'im lặng', 'không làm phiền'], ''),
    ]),
    ('suc_khoe', 'sk', 'Sức khỏe & Giấc ngủ', 'health', [
        ('ngủ sâu 8 tiếng', 'sleep_moon', ['ngủ sâu', 'giấc ngủ', 'ngủ ngon', 'đêm khuya', 'trằn trọc'], '4-7-8'),
        ('nhịp tim và tuần hoàn', 'heart_wellness', ['tim mạch', 'nhịp tim', 'huyết áp', 'sức khỏe'], ''),
        ('phục hồi năng lượng cơ thể', 'battery_energy', ['phục hồi', 'mệt mỏi', 'nghỉ ngơi', 'uể oải'], ''),
        ('thở sâu giảm căng thẳng', 'leaf_eco', ['hít thở', 'thở sâu', 'thư giãn', 'thiền', 'giảm stress'], ''),
        ('ngắt ánh sáng xanh', 'smartphone_feed', ['ánh sáng xanh', 'trước khi ngủ', 'mỏi mắt', 'màn hình'], ''),
        ('thói quen buổi sáng khỏe', 'alarm_alert', ['thức dậy', 'giờ sinh học', 'đồng hồ sinh học'], ''),
        ('khám sức khỏe định kỳ', 'stethoscope_med', ['khám bệnh', 'bác sĩ', 'định kỳ', 'tầm soát'], ''),
        ('cơ chế sinh học nội tiết', 'dna_science', ['hormone', 'melatonin', 'sinh học', 'tế bào', 'gen'], ''),
        ('bữa ăn lành mạnh cân đối', 'coffee_food', ['ăn uống', 'bữa sáng', 'uống nước', 'dinh dưỡng'], ''),
        ('bảo vệ hệ miễn dịch', 'shield_security', ['miễn dịch', 'đề kháng', 'phòng bệnh', 'bảo vệ'], ''),
        ('lộ trình cải thiện sức khỏe', 'checklist_plan', ['thói quen khỏe', 'theo dõi', 'chăm sóc'], ''),
        ('tăng cường thể lực', 'dumbbell_fitness', ['tập luyện', 'dẻo dai', 'sức bền', 'vận động'], ''),
        ('cảnh báo thức khuya', 'fire_pressure', ['thức khuya', 'thiếu ngủ', 'suy nhược', 'nguy cơ'], ''),
        ('hạnh phúc tinh thần', 'brain_neural', ['tinh thần', 'an yên', 'sống khỏe', 'lạc quan'], ''),
    ]),
    ('the_thao', 'tt', 'Thể thao & Dinh dưỡng', 'eco', [
        ('tập tạ tăng cơ', 'dumbbell_fitness', ['tập gym', 'tập tạ', 'tăng cơ', 'thể hình', 'sức mạnh'], ''),
        ('đốt mỡ giảm cân', 'fire_pressure', ['giảm cân', 'đốt mỡ', 'calo', 'siết cân', 'nhanh gọn'], ''),
        ('sức bền tim mạch cardio', 'heart_wellness', ['cardio', 'chạy bộ', 'nhịp tim', 'bền bỉ'], ''),
        ('bữa ăn giàu đạm', 'coffee_food', ['protein', 'đạm', 'eat clean', 'thực đơn', 'bữa ăn'], ''),
        ('giấc ngủ phục hồi cơ bắp', 'sleep_moon', ['phục hồi cơ', 'nghỉ ngơi', 'ngủ đủ'], ''),
        ('kỷ luật tập đều mỗi ngày', 'checklist_plan', ['lịch tập', '30 ngày', 'kỷ luật', 'bền bỉ'], ''),
        ('đỉnh cao thành tích', 'trophy_crown', ['vô địch', 'kỷ lục', 'chiến thắng', 'cúp vàng'], ''),
        ('mục tiêu hình thể', 'target_bullseye', ['mục tiêu', 'vóc dáng', 'tiến độ', 'cân nặng'], ''),
        ('nạp năng lượng đúng lúc', 'battery_energy', ['điện giải', 'nước uống', 'trước tập', 'năng lượng'], ''),
        ('đồng hồ bấm giờ HIIT', 'hourglass_clock', ['hiit', 'hiệp tập', 'bấm giờ', 'nghỉ giữa hiệp'], 'HIIT'),
        ('biểu đồ tiến bộ sức mạnh', 'growth_chart', ['tiến bộ', 'thành tích', 'nâng mức tạ'], ''),
        ('phòng tránh chấn thương', 'shield_security', ['chấn thương', 'khởi động', 'giãn cơ', 'an toàn'], ''),
        ('tập nhóm cùng bạn bè', 'team_people', ['đồng đội', 'câu lạc bộ', 'huấn luyện viên'], ''),
        ('tư duy vận động viên', 'brain_neural', ['ý chí', 'vượt ngưỡng', 'bền chí'], ''),
    ]),
    ('bat_dong_san', 'bds', 'Bất động sản & Nhà ở', 'realestate', [
        ('mua nhà lần đầu', 'house_realestate', ['mua nhà', 'căn hộ', 'chung cư', 'bất động sản', 'đặt cọc'], ''),
        ('kiểm tra sổ hồng pháp lý', 'scale_justice', ['sổ hồng', 'pháp lý', 'hợp đồng mua bán', 'sổ đỏ'], ''),
        ('bẫy vay ngân hàng', 'money_wealth', ['vay ngân hàng', 'lãi suất', 'trả góp nhà', 'vay mua nhà'], ''),
        ('vị trí và hạ tầng', 'compass_roadmap', ['vị trí', 'hạ tầng', 'kết nối', 'quy hoạch', 'giao thông'], ''),
        ('tăng giá bất động sản', 'growth_chart', ['tăng giá', 'đất nền', 'sinh lời', 'giá nhà'], ''),
        ('bảo vệ tiền đặt cọc', 'shield_security', ['bảo vệ', 'chủ đầu tư', 'bàn giao', 'bảo lãnh'], ''),
        ('chi phí nội thất ẩn', 'checklist_plan', ['nội thất', 'phí quản lý', 'chi phí sửa chữa', 'dự toán'], ''),
        ('môi giới và thương lượng', 'handshake_deal', ['thương lượng', 'môi giới', 'chốt giá', 'ký hợp đồng'], ''),
        ('lưu ý ngập nước kẹt xe', 'alarm_alert', ['ngập nước', 'kẹt xe', 'lưu ý', 'cảnh báo mua nhà'], ''),
        ('định cư an cư lâu dài', 'heart_wellness', ['an cư', 'tổ ấm', 'gia đình', 'không gian sống'], ''),
        ('tiến độ thi công dự án', 'hourglass_clock', ['tiến độ', 'bàn giao trễ', 'thời gian', 'xây dựng'], ''),
        ('nhà xanh tiết kiệm điện', 'leaf_eco', ['nhà xanh', 'ban công', 'cây xanh', 'thoáng mát'], ''),
        ('tìm đúng phân khúc', 'target_bullseye', ['phân khúc', 'nhu cầu thực', 'chọn dự án'], ''),
        ('đầu tư cho thuê dòng tiền', 'piggy_vault', ['cho thuê', 'dòng tiền', 'căn hộ dịch vụ'], ''),
    ]),
    ('phap_ly', 'pl', 'Pháp lý & Hợp đồng', 'legal', [
        ('công lý và tòa án', 'scale_justice', ['tòa án', 'pháp luật', 'công lý', 'xét xử', 'kiện tụng'], ''),
        ('bảo vệ quyền lợi hợp pháp', 'shield_security', ['quyền lợi', 'bảo vệ', 'pháp lý', 'tuân thủ'], ''),
        ('ký kết hợp đồng rõ ràng', 'handshake_deal', ['hợp đồng', 'điều khoản', 'chữ ký', 'cam kết'], ''),
        ('rà soát checklist giấy tờ', 'checklist_plan', ['hồ sơ', 'giấy tờ', 'thủ tục', 'chứng từ'], ''),
        ('cảnh báo điều khoản phạt', 'alarm_alert', ['phạt hợp đồng', 'rủi ro pháp lý', 'bẫy chữ nhỏ'], ''),
        ('gỡ rối tranh chấp', 'chain_break', ['tranh chấp', 'hòa giải', 'giải quyết', 'tháo gỡ'], ''),
        ('bằng chứng và chứng cứ', 'target_bullseye', ['bằng chứng', 'sao kê', 'ghi âm', 'nhân chứng'], ''),
        ('bảo mật thông tin cá nhân', 'mask_mirror', ['bảo mật', 'ẩn danh', 'quyền riêng tư'], ''),
        ('nghĩa vụ thuế và lệ phí', 'money_wealth', ['thuế', 'lệ phí', 'hóa đơn', 'minh bạch'], ''),
        ('thời hiệu khởi kiện', 'hourglass_clock', ['thời hiệu', 'hạn chót', 'thời gian xử lý'], ''),
        ('hiểu đúng luật chơi', 'books_learning', ['luật sư', 'tư vấn luật', 'kiến thức luật', 'văn bản'], ''),
        ('thỏa thuận lao động', 'team_people', ['lao động', 'nhân sự', 'quy định công ty'], ''),
        ('bản quyền sở hữu trí tuệ', 'lightbulb_idea', ['bản quyền', 'nhãn hiệu', 'sở hữu trí tuệ'], ''),
        ('lừa đảo chiếm đoạt', 'fire_pressure', ['lừa đảo', 'chiếm đoạt', 'truy tố', 'cảnh giác'], ''),
    ]),
    ('giao_duc', 'gd', 'Giáo dục & Kỹ năng', 'education', [
        ('đọc sách và học tập', 'books_learning', ['học tập', 'đọc sách', 'kiến thức', 'ôn thi', 'tốt nghiệp'], ''),
        ('luyện ngoại ngữ hiệu quả', 'globe_network', ['ngoại ngữ', 'tiếng anh', 'giao tiếp', 'phát âm'], ''),
        ('lộ trình học 30 ngày', 'compass_roadmap', ['lộ trình', 'tự học', 'phương pháp', 'nền tảng'], ''),
        ('bật sáng tư duy mới', 'lightbulb_idea', ['tư duy', 'hiểu bản chất', 'phân tích', 'sáng tạo'], ''),
        ('đặt mục tiêu điểm số', 'target_bullseye', ['điểm số', 'học bổng', 'ielts', 'đỗ đại học'], ''),
        ('học online trên máy tính', 'laptop_workspace', ['học online', 'khóa học', 'tài liệu số'], ''),
        ('tiến bộ từng ngày', 'growth_chart', ['tiến bộ', 'điểm cao', 'nâng trình', 'kết quả'], ''),
        ('ghi chú checklist bài học', 'checklist_plan', ['ghi chép', 'bài tập', 'ôn tập', 'kế hoạch học'], ''),
        ('thành tích xuất sắc', 'trophy_crown', ['thủ khoa', 'khen thưởng', 'chứng chỉ', 'thành công'], ''),
        ('làm việc nhóm học đường', 'team_people', ['nhóm học', 'bạn học', 'thầy cô', 'trao đổi'], ''),
        ('tư duy não bộ ghi nhớ', 'brain_neural', ['trí nhớ', 'tập trung học', 'phản xạ', 'chủ động'], ''),
        ('quản lý giờ học thi', 'hourglass_clock', ['lịch thi', 'phân bổ giờ', 'ôn nước rút'], ''),
        ('áp lực thi cử căng thẳng', 'fire_pressure', ['áp lực thi', 'lo lắng', 'mệt mỏi học'], ''),
        ('bứt phá giới hạn bản thân', 'rocket_launch', ['bứt phá', 'phát triển bản thân', 'kỹ năng mềm'], ''),
    ]),
    ('y_te', 'yt', 'Y tế & Dược phẩm', 'health', [
        ('bác sĩ khám lâm sàng', 'stethoscope_med', ['bác sĩ', 'khám bệnh', 'chẩn đoán', 'bệnh viện', 'y tế'], ''),
        ('sức khỏe tim mạch', 'heart_wellness', ['tim mạch', 'hồi sức', 'cấp cứu', 'huyết áp'], ''),
        ('nghiên cứu dược phẩm', 'dna_science', ['thuốc', 'dược phẩm', 'xét nghiệm', 'gen', 'vaccine'], ''),
        ('hồ sơ bệnh án điện tử', 'checklist_plan', ['bệnh án', 'đơn thuốc', 'lịch khám', 'theo dõi'], ''),
        ('bảo hiểm và an toàn y tế', 'shield_security', ['bảo hiểm y tế', 'an toàn', 'phòng dịch', 'tiêm chủng'], ''),
        ('cảnh báo triệu chứng sớm', 'alarm_alert', ['triệu chứng', 'cấp cứu', 'dấu hiệu', 'nguy hiểm'], ''),
        ('thảo dược thiên nhiên', 'leaf_eco', ['đông y', 'thảo dược', 'lá thuốc', 'dược liệu'], ''),
        ('giấc ngủ trị liệu', 'sleep_moon', ['dưỡng sinh', 'nghỉ dưỡng', 'hồi phục sức khỏe'], ''),
        ('thần kinh và trí não', 'brain_neural', ['thần kinh', 'đau đầu', 'căng thẳng', 'tâm thần'], ''),
        ('chi phí điều trị viện phí', 'money_wealth', ['viện phí', 'chi phí y tế', 'thuốc men'], ''),
        ('nâng cao thể trạng', 'dumbbell_fitness', ['vật lý trị liệu', 'tập phục hồi', 'dẻo dai'], ''),
        ('số liệu dịch tễ y khoa', 'growth_chart', ['y khoa', 'thống kê', 'tỉ lệ hồi phục'], ''),
        ('dụng cụ đo lường chính xác', 'target_bullseye', ['xét nghiệm', 'chỉ số máu', 'chính xác'], ''),
        ('tư vấn y tế từ xa', 'smartphone_feed', ['tư vấn online', 'app sức khỏe', 'telehealth'], ''),
    ]),
    ('am_thuc', 'at', 'Ẩm thực & F&B', 'food', [
        ('cà phê Việt Nam đậm vị', 'coffee_food', ['cà phê', 'phin', 'robusta', 'quán cà phê', 'ẩm thực'], ''),
        ('mở quán ăn kinh doanh', 'house_realestate', ['mở quán', 'nhà hàng', 'mặt bằng', 'quán phở'], ''),
        ('bài toán vốn và lãi F&B', 'money_wealth', ['giá vốn', 'lãi ròng', 'f&b', 'doanh thu quán'], ''),
        ('đơn hàng online mang đi', 'shopping_ecom', ['giao đồ ăn', 'mang đi', 'đặt món', 'shipper'], ''),
        ('quay review ẩm thực', 'camera_studio', ['review đồ ăn', 'ẩm thực đường phố', 'chụp ảnh món'], ''),
        ('nguyên liệu sạch hữu cơ', 'leaf_eco', ['hữu cơ', 'tươi ngon', 'an toàn thực phẩm', 'nông sản'], ''),
        ('chất lượng vệ sinh bếp', 'shield_security', ['vệ sinh', 'an toàn bếp', 'kiểm định'], ''),
        ('quy trình pha chế chuẩn', 'checklist_plan', ['công thức', 'pha chế', 'định lượng', 'thực đơn'], ''),
        ('khách quay lại mỗi sáng', 'heart_wellness', ['khách quen', 'hài lòng', 'hương vị', 'trải nghiệm'], ''),
        ('giờ cao điểm bận rộn', 'hourglass_clock', ['giờ cao điểm', 'chờ món', 'phục vụ nhanh'], ''),
        ('bếp nóng áp lực cao', 'fire_pressure', ['nướng', 'bếp lửa', 'cay nồng', 'nhiệt độ'], ''),
        ('đội ngũ phục vụ tận tâm', 'team_people', ['đầu bếp', 'nhân viên quán', 'phục vụ'], ''),
        ('xuất khẩu nông sản Việt', 'globe_network', ['xuất khẩu', 'thương hiệu việt', 'quốc tế'], ''),
        ('thương hiệu quán hút khách', 'magnet_funnel', ['hút khách', 'check in', 'đông khách'], ''),
    ]),
    ('ban_hang', 'bh', 'Bán hàng & Thương mại điện tử', 'marketing', [
        ('giỏ hàng mua sắm online', 'shopping_ecom', ['bán hàng', 'mua sắm', 'giỏ hàng', 'sàn thương mại'], ''),
        ('chốt đơn livestream', 'camera_studio', ['livestream', 'chốt đơn', 'bán trực tiếp', 'flash sale'], 'LIVE'),
        ('nghệ thuật đàm phán giá', 'handshake_deal', ['chốt sale', 'đàm phán', 'xử lý từ chối', 'khách hàng'], ''),
        ('tăng doanh số đột phá', 'growth_chart', ['doanh số', 'tăng đơn', 'mùa sale', 'tỉ lệ chốt'], ''),
        ('phễu khách hàng tự động', 'magnet_funnel', ['phễu bán hàng', 'chăm sóc lại', 'upsell'], ''),
        ('tạo khan hiếm ưu đãi', 'hourglass_clock', ['giảm giá', 'hết hạn', 'ưu đãi', 'voucher'], 'SALE'),
        ('chính sách bảo hành uy tín', 'shield_security', ['bảo hành', 'đổi trả', 'cam kết', 'uy tín shop'], ''),
        ('chiến dịch quảng cáo lớn', 'megaphone_media', ['quảng cáo', 'khuyến mãi', 'mega sale'], ''),
        ('dịch vụ tận tâm 5 sao', 'trophy_crown', ['đánh giá 5 sao', 'chăm sóc khách', 'top shop'], ''),
        ('kiểm kho đóng gói đơn', 'checklist_plan', ['đóng gói', 'kho hàng', 'giao hàng', 'vận đơn'], ''),
        ('cạnh tranh giá cả', 'scale_justice', ['so sánh giá', 'phá giá', 'giá trị'], ''),
        ('thanh toán không tiền mặt', 'smartphone_feed', ['chuyển khoản', 'ví điện tử', 'qr code'], 'QR'),
        ('tệp khách hàng trung thành', 'heart_wellness', ['khách cũ', 'mua lại', 'tri ân'], ''),
        ('cảnh báo bom hàng hoàn đơn', 'alarm_alert', ['hoàn đơn', 'chi phí sàn', 'lỗ vốn'], ''),
    ]),
    ('du_lich', 'dl', 'Du lịch & Khám phá', 'eco', [
        ('bản đồ hành trình du lịch', 'compass_roadmap', ['du lịch', 'lịch trình', 'khám phá', 'bản đồ'], ''),
        ('bay xa khám phá thế giới', 'globe_network', ['thế giới', 'quốc tế', 'châu lục', 'hộ chiếu'], ''),
        ('di chuyển đường bộ phượt', 'car_mobility', ['xe máy', 'phượt', 'đường dài', 'lái xe'], ''),
        ('lưu giữ khoảnh khắc đẹp', 'camera_studio', ['chụp ảnh', 'check in', 'phong cảnh', 'vlog'], ''),
        ('thiên nhiên núi rừng xanh', 'leaf_eco', ['đà lạt', 'rừng thông', 'biển xanh', 'sinh thái'], ''),
        ('chuẩn bị hành lý gọn nhẹ', 'checklist_plan', ['hành lý', 'chuẩn bị', 'cẩm nang', 'lưu ý'], ''),
        ('ngân sách tiết kiệm chuyến đi', 'piggy_vault', ['chi phí du lịch', 'giá rẻ', 'săn vé'], ''),
        ('nghỉ dưỡng sang trọng', 'house_realestate', ['resort', 'khách sạn', 'homestay', 'nghỉ dưỡng'], ''),
        ('ẩm thực địa phương đặc sắc', 'coffee_food', ['đặc sản', 'quán ngon', 'ăn gì'], ''),
        ('bảo hiểm du lịch an toàn', 'shield_security', ['an toàn', 'bảo hiểm', 'sức khỏe đi xa'], ''),
        ('nhóm bạn đồng hành vui vẻ', 'team_people', ['nhóm bạn', 'gia đình đi chơi', 'kỷ niệm'], ''),
        ('giờ bay không bị trễ', 'hourglass_clock', ['sân bay', 'giờ bay', 'thời tiết', 'đúng giờ'], ''),
        ('mùa đẹp nhất trong năm', 'sleep_moon', ['mùa đẹp', 'hoàng hôn', 'bình minh', 'nghỉ ngơi'], ''),
        ('trải nghiệm khó quên', 'heart_wellness', ['trải nghiệm', 'kỷ niệm', 'chữa lành'], ''),
    ]),
    ('gia_dinh', 'gdn', 'Gia đình & Hôn nhân', 'lifestyle', [
        ('yêu thương gắn kết gia đình', 'heart_wellness', ['gia đình', 'yêu thương', 'hạnh phúc', 'tổ ấm'], ''),
        ('tổ ấm bình yên', 'house_realestate', ['nhà cửa', 'mái ấm', 'bữa cơm nhà', 'đoàn tụ'], ''),
        ('thấu hiểu vợ chồng', 'handshake_deal', ['vợ chồng', 'hôn nhân', 'lắng nghe', 'chia sẻ'], ''),
        ('đồng hành cùng con cái', 'team_people', ['con cái', 'cha mẹ', 'nuôi dạy con', 'tuổi thơ'], ''),
        ('kế hoạch tài chính gia đình', 'piggy_vault', ['quỹ gia đình', 'học phí con', 'tiết kiệm chung'], ''),
        ('bảo vệ người thân', 'shield_security', ['bảo vệ', 'an toàn nhà', 'chăm sóc bố mẹ'], ''),
        ('dạy con đọc sách sớm', 'books_learning', ['dạy con', 'giáo dục sớm', 'đọc sách cùng con'], ''),
        ('giữ bình tĩnh khi tranh cãi', 'mask_mirror', ['mâu thuẫn', 'cãi vã', 'thấu hiểu', 'góc nhìn'], ''),
        ('cân bằng việc nhà và công việc', 'scale_justice', ['cân bằng', 'việc nhà', 'vai trò'], ''),
        ('chăm sóc giấc ngủ cả nhà', 'sleep_moon', ['chăm sóc', 'giấc ngủ', 'êm ấm'], ''),
        ('thời gian quý giá bên bố mẹ', 'hourglass_clock', ['bố mẹ già', 'thời gian', 'trân trọng'], ''),
        ('bữa ăn sum họp ấm cúng', 'coffee_food', ['bữa cơm', 'nấu ăn', 'sum họp', 'ngày tết'], ''),
        ('rạn nứt và hàn gắn', 'chain_break', ['hàn gắn', 'tha thứ', 'hiểu lầm', 'vượt qua'], ''),
        ('kế hoạch nghỉ cuối tuần', 'checklist_plan', ['cuối tuần', 'sinh hoạt chung', 'gắn kết'], ''),
    ]),
    ('khoa_hoc', 'kh', 'Khoa học & Nghiên cứu', 'tech', [
        ('cấu trúc ADN sinh học', 'dna_science', ['adn', 'di truyền', 'khoa học', 'sinh học', 'tế bào'], 'DNA'),
        ('khám phá vũ trụ không gian', 'rocket_launch', ['vũ trụ', 'không gian', 'tên lửa', 'hành tinh'], ''),
        ('thần kinh học thực nghiệm', 'brain_neural', ['não bộ', 'nghiên cứu', 'thí nghiệm', 'nhận thức'], ''),
        ('phát minh khoa học đột phá', 'lightbulb_idea', ['phát minh', 'khám phá', 'đột phá', 'giả thuyết'], ''),
        ('mạng lưới hành tinh trái đất', 'globe_network', ['trái đất', 'địa lý', 'khí hậu', 'khoa học trái đất'], ''),
        ('kiểm chứng số liệu thực nghiệm', 'growth_chart', ['thực nghiệm', 'số liệu', 'kết quả', 'bằng chứng'], ''),
        ('cơ chế vật lý vận hành', 'gears_system', ['vật lý', 'cơ học', 'nguyên lý', 'chuyển động'], ''),
        ('nhiệt độ và phản ứng hóa', 'fire_pressure', ['hóa học', 'năng lượng', 'phản ứng', 'nhiệt'], ''),
        ('bảo tồn mẫu vật sinh thái', 'leaf_eco', ['sinh thái', 'thực vật', 'tiến hóa', 'tự nhiên'], ''),
        ('sách giáo trình nghiên cứu', 'books_learning', ['luận văn', 'công trình', 'tài liệu', 'báo cáo khoa học'], ''),
        ('đo lường sai số chuẩn xác', 'target_bullseye', ['đo lường', 'chuẩn xác', 'kiểm định'], ''),
        ('nhóm nghiên cứu phòng lab', 'team_people', ['nhà khoa học', 'phòng lab', 'hội đồng'], ''),
        ('chu kỳ thời gian lịch sử', 'hourglass_clock', ['thời gian', 'tiến hóa', 'chu kỳ'], ''),
        ('an toàn sinh học phòng thí nghiệm', 'shield_security', ['an toàn lab', 'bảo hộ', 'kiểm soát'], ''),
    ]),
    ('moi_truong', 'mt', 'Môi trường & Năng lượng xanh', 'eco', [
        ('sống xanh bảo vệ thiên nhiên', 'leaf_eco', ['môi trường', 'sống xanh', 'tái chế', 'cây xanh', 'bền vững'], ''),
        ('xe điện giao thông xanh', 'car_mobility', ['xe điện', 'trạm sạc', 'phương tiện xanh', 'giảm khí thải'], 'EV'),
        ('năng lượng sạch tái tạo', 'battery_energy', ['năng lượng xanh', 'pin mặt trời', 'gió', 'tiết kiệm điện'], ''),
        ('trái đất và biến đổi khí hậu', 'globe_network', ['khí hậu', 'trái đất', 'nóng lên', 'carbon'], 'CO2'),
        ('cảnh báo ô nhiễm không khí', 'alarm_alert', ['ô nhiễm', 'bụi mịn', 'rác thải', 'cảnh báo'], ''),
        ('nhà xanh thân thiện môi trường', 'house_realestate', ['kiến trúc xanh', 'tiết kiệm nước', 'năng lượng'], ''),
        ('lá chắn tầng ozone', 'shield_security', ['bảo vệ rừng', 'tầng ozone', 'bảo tồn'], ''),
        ('tối ưu sản xuất tuần hoàn', 'gears_system', ['kinh tế tuần hoàn', 'tái sử dụng', 'chế biến sạch'], ''),
        ('bức xạ nhiệt và hạn hán', 'fire_pressure', ['nắng nóng', 'hạn hán', 'cháy rừng'], ''),
        ('sức khỏe nhờ không khí sạch', 'heart_wellness', ['không khí sạch', 'nước sạch', 'an toàn'], ''),
        ('mục tiêu phát thải ròng 0', 'target_bullseye', ['net zero', 'cam kết xanh', 'mục tiêu'], 'ZERO'),
        ('tăng trưởng đầu tư ESG', 'growth_chart', ['esg', 'xanh hóa', 'phát triển bền vững'], 'ESG'),
        ('chung tay cộng đồng dọn rác', 'team_people', ['tình nguyện', 'trồng cây', 'cộng đồng xanh'], ''),
        ('lộ trình chuyển đổi xanh', 'checklist_plan', ['thực hành xanh', 'phân loại rác', 'giảm nhựa'], ''),
    ]),
    ('giao_thong', 'gt', 'Xe cộ & Giao thông', 'business', [
        ('ô tô đô thị hiện đại', 'car_mobility', ['ô tô', 'xe hơi', 'giao thông', 'di chuyển', 'xe điện'], ''),
        ('trạm sạc pin nhanh', 'battery_energy', ['trạm sạc', 'dung lượng pin', 'sạc nhanh', 'phạm vi'], ''),
        ('chi phí vận hành tiết kiệm', 'money_wealth', ['tiết kiệm xăng', 'chi phí xe', 'bảo dưỡng', 'thuế phí'], ''),
        ('bảo hiểm và an toàn lái xe', 'shield_security', ['an toàn giao thông', 'bảo hiểm xe', 'dây an toàn'], ''),
        ('cảnh báo kẹt xe tai nạn', 'alarm_alert', ['kẹt xe', 'tai nạn', 'tốc độ', 'chú ý'], ''),
        ('dẫn đường GPS thông minh', 'compass_roadmap', ['đường đi', 'bản đồ', 'cao tốc', 'tuyến đường'], ''),
        ('động cơ và bảo dưỡng máy', 'gears_system', ['động cơ', 'hộp số', 'bảo trì', 'phụ tùng'], ''),
        ('bằng lái và luật đường bộ', 'scale_justice', ['luật giao thông', 'giấy phép', 'phạt nguội'], ''),
        ('lựa chọn mua xe đúng tầm', 'maze_crossroads', ['chọn xe', 'xe xăng hay điện', 'so sánh xe'], ''),
        ('đua tốc độ ra mắt mẫu mới', 'rocket_launch', ['mẫu xe mới', 'tăng tốc', 'hiệu suất'], ''),
        ('tăng trưởng doanh số xe', 'growth_chart', ['doanh số xe', 'thị phần', 'xu hướng xe'], ''),
        ('thời gian di chuyển rút ngắn', 'hourglass_clock', ['đúng giờ', 'metro', 'tàu điện', 'giờ cao điểm'], ''),
        ('checklist kiểm tra trước chuyến', 'checklist_plan', ['lốp xe', 'kiểm tra xe', 'đăng kiểm'], ''),
        ('kết nối vận tải toàn cầu', 'globe_network', ['logistics', 'chuỗi cung ứng', 'vận chuyển'], ''),
    ]),
    ('thoi_trang', 'tf', 'Thời trang & Làm đẹp', 'lifestyle', [
        ('phong cách cá nhân ấn tượng', 'mask_mirror', ['thời trang', 'phong cách', 'phối đồ', 'diện mạo'], ''),
        ('cửa hàng boutique mua sắm', 'shopping_ecom', ['shop quần áo', 'túi xách', 'bộ sưu tập', 'mua sắm'], ''),
        ('chụp ảnh lookbook chuyên nghiệp', 'camera_studio', ['lookbook', 'chụp mẫu', 'thời trang', 'làm đẹp'], ''),
        ('chăm sóc da thiên nhiên', 'leaf_eco', ['skincare', 'mỹ phẩm sạch', 'dưỡng da', 'lành tính'], ''),
        ('ngủ đủ giúp da rạng rỡ', 'sleep_moon', ['chống lão hóa', 'đẹp da', 'phục hồi da'], ''),
        ('tự tin tỏa sáng bản thân', 'trophy_crown', ['tự tin', 'nổi bật', 'xu hướng', 'thanh lịch'], ''),
        ('lộ trình skincare sáng tối', 'checklist_plan', ['quy trình dưỡng da', 'các bước', 'chăm sóc'], ''),
        ('bảo vệ da khỏi tia UV', 'shield_security', ['chống nắng', 'bảo vệ da', 'uv', 'khói bụi'], 'SPF'),
        ('mẹo phối đồ tiết kiệm', 'piggy_vault', ['tối giản', 'phối đồ đẹp', 'chi phí thấp'], ''),
        ('xu hướng màu sắc mới', 'lightbulb_idea', ['xu hướng', 'màu sắc', 'bắt mắt', 'phụ kiện'], ''),
        ('lan tỏa thương hiệu local', 'megaphone_media', ['local brand', 'ra mắt', 'bộ sưu tập mới'], ''),
        ('phân tích doanh số mùa lễ', 'growth_chart', ['mùa thời trang', 'tăng đơn', 'ưa chuộng'], ''),
        ('cảnh báo hàng kém chất lượng', 'alarm_alert', ['hàng giả', 'kích ứng', 'cảnh giác'], ''),
        ('tình yêu bản thân mỗi ngày', 'heart_wellness', ['yêu bản thân', 'tươi trẻ', 'năng lượng'], ''),
    ]),
    ('truyen_thong', 'tm', 'Truyền thông & Báo chí', 'business', [
        ('bản tin nóng thời sự 24H', 'megaphone_media', ['bản tin', 'thời sự', 'truyền hình', 'tin nóng'], 'LIVE'),
        ('phóng sự điều tra thực tế', 'camera_studio', ['phóng sự', 'hồ sơ', 'tài liệu', 'báo chí'], ''),
        ('phát sóng toàn cầu', 'globe_network', ['toàn cầu', 'trực tiếp', 'kết nối', 'quốc tế'], '24/7'),
        ('xác minh nguồn tin chuẩn', 'shield_security', ['kiểm chứng', 'sự thật', 'tin giả', 'đáng tin'], ''),
        ('phân tích xu hướng dư luận', 'growth_chart', ['dư luận', 'số liệu', 'báo cáo', 'chỉ số'], ''),
        ('cảnh báo tin giả lan nhanh', 'alarm_alert', ['tin giả', 'fake news', 'sai lệch', 'cảnh báo'], ''),
        ('phỏng vấn đối thoại góc nhìn', 'team_people', ['phỏng vấn', 'khách mời', 'chuyên gia', 'tọa đàm'], ''),
        ('công tâm khách quan báo chí', 'scale_justice', ['khách quan', 'đa chiều', 'minh bạch'], ''),
        ('nhanh nhạy bắt nhịp thời cuộc', 'hourglass_clock', ['cập nhật', 'tức thì', 'diễn biến mới'], ''),
        ('tiêu đề giật tít sắc nét', 'target_bullseye', ['tiêu đề', 'trọng tâm', 'điểm nóng'], ''),
        ('tư liệu sách báo lưu trữ', 'books_learning', ['tư liệu', 'lịch sử', 'bài báo', 'ghi chép'], ''),
        ('điện thoại đọc tin nhanh', 'smartphone_feed', ['tin nhanh', 'cập nhật', 'điện thoại'], ''),
        ('truyền cảm hứng cộng đồng', 'heart_wellness', ['nhân văn', 'câu chuyện đẹp', 'lan tỏa'], ''),
        ('phản biện sáng tạo góc nhìn', 'lightbulb_idea', ['góc nhìn mới', 'phân tích sâu', 'bình luận'], ''),
    ]),
    ('an_ninh', 'an', 'An ninh mạng & Dữ liệu', 'tech', [
        ('lá chắn bảo mật mạng', 'shield_security', ['an ninh mạng', 'bảo mật', 'mã hóa', 'firewall'], ''),
        ('cảnh báo lừa đảo trực tuyến', 'alarm_alert', ['lừa đảo', 'phishing', 'mất tiền', 'giả mạo'], ''),
        ('khóa chặt dữ liệu riêng tư', 'chain_break', ['rò rỉ dữ liệu', 'phá khóa', 'bẻ gãy', 'mật khẩu'], ''),
        ('bảo vệ thiết bị di động', 'smartphone_feed', ['otp', 'xác thực 2 lớp', 'tin nhắn rác', 'điện thoại'], '2FA'),
        ('trí tuệ nhân tạo phòng thủ', 'ai_robot_chip', ['ai bảo mật', 'phát hiện sớm', 'deepfake'], ''),
        ('rủi ro mạng toàn cầu', 'globe_network', ['tấn công mạng', 'toàn cầu', 'dữ liệu đám mây'], ''),
        ('sao lưu dữ liệu an toàn', 'laptop_workspace', ['backup', 'sao lưu', 'ổ cứng', 'phần mềm'], ''),
        ('kiểm tra quyền ứng dụng', 'checklist_plan', ['kiểm tra', 'phân quyền', 'rút quyền', 'cài đặt'], ''),
        ('bảo vệ tài khoản ngân hàng', 'money_wealth', ['tài khoản ngân hàng', 'lộ thông tin', 'gian lận'], ''),
        ('phát hiện kịp thời lỗ hổng', 'target_bullseye', ['lỗ hổng', 'vá lỗi', 'cảnh giác'], ''),
        ('ẩn danh trên môi trường số', 'mask_mirror', ['ẩn danh', 'danh tính', 'giả dạng'], ''),
        ('pháp lý không gian mạng', 'scale_justice', ['luật an ninh mạng', 'xử phạt', 'bằng chứng'], ''),
        ('giám sát hệ thống 24/7', 'hourglass_clock', ['giám sát', 'cảnh báo sớm', 'liên tục'], '24/7'),
        ('nguy cơ tấn công mã độc', 'fire_pressure', ['mã độc', 'ransomware', 'nhiễm virus'], ''),
    ]),
    ('nhan_su', 'hr', 'Lãnh đạo & Nhân sự', 'business', [
        ('lãnh đạo dẫn dắt đội ngũ', 'team_people', ['lãnh đạo', 'quản lý', 'nhân sự', 'gắn kết'], ''),
        ('tuyển dụng đúng người tài', 'target_bullseye', ['tuyển dụng', 'ứng viên', 'phỏng vấn', 'đúng người'], ''),
        ('giao tiếp góp ý tinh tế', 'handshake_deal', ['góp ý', 'lắng nghe', 'đồng thuận', 'phối hợp'], ''),
        ('phát triển sự nghiệp thăng tiến', 'growth_chart', ['thăng tiến', 'lộ trình nghề', 'nâng lương'], ''),
        ('đào tạo nâng cao năng lực', 'books_learning', ['đào tạo', 'huấn luyện', 'kỹ năng', 'onboarding'], ''),
        ('bảo vệ đội ngũ chịu trách nhiệm', 'shield_security', ['trách nhiệm', 'bảo vệ', 'niềm tin', 'văn hóa'], ''),
        ('khen thưởng xứng đáng KPI', 'trophy_crown', ['khen thưởng', 'vinh danh', 'đãi ngộ', 'thành tích'], ''),
        ('chế độ lương thưởng minh bạch', 'money_wealth', ['lương thưởng', 'phúc lợi', 'hoa hồng', 'minh bạch'], ''),
        ('đo lường hiệu suất định kỳ', 'checklist_plan', ['đánh giá', 'phản hồi', 'mục tiêu quý'], ''),
        ('cân bằng quyền hạn tự chủ', 'scale_justice', ['giao quyền', 'công bằng', 'minh bạch'], ''),
        ('giữ lửa nhiệt huyết team', 'fire_pressure', ['động lực', 'nhiệt huyết', 'vượt khó'], ''),
        ('vận hành nhóm mượt mà', 'gears_system', ['phối hợp', 'quy trình', 'năng suất nhóm'], ''),
        ('giải tỏa áp lực nơi công sở', 'heart_wellness', ['sức khỏe tinh thần', 'cân bằng', 'gắn bó'], ''),
        ('tầm nhìn người dẫn đầu', 'compass_roadmap', ['tầm nhìn', 'định hướng', 'văn hóa công ty'], ''),
    ]),
    ('sang_tao', 'st', 'Nghệ thuật & Sáng tạo', 'lifestyle', [
        ('lò ý tưởng sáng tạo vô hạn', 'lightbulb_idea', ['sáng tạo', 'ý tưởng', 'cảm hứng', 'nghệ thuật'], ''),
        ('thiết kế quay dựng phim ảnh', 'camera_studio', ['thiết kế', 'nhiếp ảnh', 'dựng phim', 'hình ảnh'], ''),
        ('truyền cảm hứng qua âm thanh', 'megaphone_media', ['podcast', 'âm nhạc', 'giọng nói', 'kể chuyện'], ''),
        ('đam mê bùng cháy nghệ thuật', 'fire_pressure', ['đam mê', 'nhiệt huyết', 'tác phẩm', 'biểu diễn'], ''),
        ('kết nối người sáng tạo', 'team_people', ['nhà thiết kế', 'ekip', 'cộng đồng sáng tạo'], ''),
        ('biểu đạt cảm xúc tinh tế', 'heart_wellness', ['cảm xúc', 'thẩm mỹ', 'chiều sâu', 'nghệ sĩ'], ''),
        ('giành giải thưởng thiết kế', 'trophy_crown', ['giải thưởng', 'tác phẩm hay', 'dấu ấn'], ''),
        ('sáng tác theo cấu trúc rõ', 'checklist_plan', ['bố cục', 'phác thảo', 'dàn ý', 'storyboard'], ''),
        ('tư duy hình ảnh đa chiều', 'brain_neural', ['trí tưởng tượng', 'tư duy thẩm mỹ', 'phối màu'], ''),
        ('công cụ vẽ và dựng hiện đại', 'laptop_workspace', ['phần mềm thiết kế', 'sáng tạo số', 'đồ họa'], ''),
        ('bứt khỏi lối mòn cũ kỹ', 'chain_break', ['phá cách', 'độc đáo', 'khác biệt', 'mới mẻ'], ''),
        ('cân bằng nghệ thuật và thương mại', 'scale_justice', ['thương mại', 'ứng dụng', 'giá trị'], ''),
        ('thương hiệu sáng tạo toàn cầu', 'globe_network', ['triển lãm', 'lan tỏa', 'xu hướng mới'], ''),
        ('tìm góc kể chuyện độc đáo', 'compass_roadmap', ['góc nhìn', 'phong cách riêng', 'bản sắc'], ''),
    ]),
    ('van_hoa_vn', 'vh', 'Văn hóa & Lịch sử Việt Nam', 'heritage', [
        ('biểu tượng hoa sen Việt', 'vietnam_lotus', ['hoa sen', 'quốc hoa', 'thanh khiết', 'văn hóa việt'], ''),
        ('áo dài và nón lá truyền thống', 'ao_dai_culture', ['áo dài', 'nón lá', 'truyền thống', 'duyên dáng'], ''),
        ('di tích đình chùa cổ kính', 'temple_heritage', ['đình làng', 'chùa cổ', 'di sản', 'lịch sử việt'], ''),
        ('ẩm thực Tết cổ truyền', 'coffee_food', ['tết việt', 'bánh chưng', 'đoàn viên', 'ẩm thực việt'], 'TẾT'),
        ('lễ hội dân gian ba miền', 'team_people', ['lễ hội', 'phong tục', 'ba miền', 'bản sắc dân tộc'], ''),
        ('dấu ấn lịch sử hào hùng', 'mountain_peak', ['lịch sử', 'dựng nước', 'giữ nước', 'hào khí'], ''),
        ('kiến trúc nhà cổ phố xưa', 'house_realestate', ['phố cổ', 'hội an', 'nhà rường', 'di sản'], ''),
        ('nhạc cụ dân tộc Việt Nam', 'music_notes', ['đàn bầu', 'dân ca', 'quan họ', 'âm nhạc dân tộc'], ''),
        ('câu chuyện làng nghề truyền thống', 'storefront_shop', ['làng nghề', 'gốm sứ', 'lụa tơ tằm', 'thủ công'], ''),
        ('bản đồ du lịch di sản', 'compass_roadmap', ['du lịch việt', 'danh thắng', 'khám phá', 'cung đường'], ''),
        ('văn học và sách cổ Việt', 'books_learning', ['văn học', 'ca dao', 'tục ngữ', 'tri thức xưa'], ''),
        ('truyền thông quảng bá di sản', 'newspaper_press', ['quảng bá', 'báo chí', 'lan tỏa văn hóa'], ''),
        ('gìn giữ giá trị gia đình', 'heart_wellness', ['gia đình việt', 'hiếu thảo', 'truyền thống'], ''),
        ('kết nối văn hóa toàn cầu', 'globe_network', ['hội nhập', 'bạn bè quốc tế', 'xuất khẩu văn hóa'], ''),
        ('chìa khóa bảo tồn bản sắc', 'key_unlock', ['bảo tồn', 'gìn giữ', 'thế hệ trẻ'], ''),
        ('niềm tự hào dân tộc', 'trophy_crown', ['tự hào', 'vinh danh', 'di sản thế giới'], ''),
    ]),
    ('nuoi_day_con', 'nd', 'Nuôi dạy con & Học đường', 'parenting', [
        ('đồng hành cùng con học tập', 'books_learning', ['nuôi dạy con', 'học tập', 'đồng hành', 'phụ huynh'], ''),
        ('xây dựng tự tin cho trẻ', 'person_celebrating', ['tự tin', 'khích lệ', 'khen ngợi', 'phát triển trẻ'], ''),
        ('lắng nghe cảm xúc con trẻ', 'heart_wellness', ['lắng nghe', 'thấu hiểu', 'cảm xúc', 'gắn kết cha mẹ'], ''),
        ('giới hạn thời gian màn hình', 'smartphone_feed', ['điện thoại', 'màn hình', 'giới hạn', 'cai nghiện game'], ''),
        ('thời khóa biểu sinh hoạt chuẩn', 'calendar_schedule', ['thời khóa biểu', 'nề nếp', 'sinh hoạt', 'giờ học'], ''),
        ('giấc ngủ ngon giúp trẻ lớn', 'sleep_moon', ['giấc ngủ trẻ', 'ngủ sớm', 'phát triển chiều cao'], ''),
        ('rèn tư duy độc lập từ nhỏ', 'person_thinking', ['tư duy độc lập', 'giải quyết vấn đề', 'tự lập'], ''),
        ('bước ngoặt tốt nghiệp học đường', 'graduation_scroll', ['tốt nghiệp', 'chọn trường', 'học bổng', 'định hướng'], ''),
        ('phòng chống áp lực thi cử', 'fire_pressure', ['áp lực thi cử', 'học quá tải', 'căng thẳng học đường'], ''),
        ('dạy con quản lý tiền sớm', 'piggy_vault', ['tiền tiêu vặt', 'tiết kiệm', 'tài chính tuổi thơ'], ''),
        ('bảo vệ an toàn trực tuyến', 'shield_security', ['an toàn mạng', 'bắt nạt học đường', 'bảo vệ trẻ'], ''),
        ('trò chơi lắp ghép rèn trí não', 'puzzle_piece', ['ghép hình', 'trí tuệ', 'sáng tạo trẻ em'], ''),
        ('kết nối gia đình và nhà trường', 'bridge_connect', ['phụ huynh', 'giáo viên', 'hợp tác giáo dục'], ''),
        ('dinh dưỡng lành mạnh học đường', 'coffee_food', ['dinh dưỡng trẻ', 'bữa sáng', 'tăng đề kháng'], ''),
        ('thói quen đọc sách cùng con', 'lightbulb_idea', ['đọc sách', 'truyền cảm hứng', 'ngôn ngữ'], ''),
        ('phát hiện năng khiếu sớm', 'magnifying_glass', ['năng khiếu', 'quan sát', 'tố chất'], ''),
    ]),
    ('giao_tiep', 'gt', 'Giao tiếp & Đàm phán', 'business', [
        ('nghệ thuật lắng nghe chủ động', 'podcast_mic', ['lắng nghe', 'giao tiếp', 'thấu hiểu', 'tôn trọng'], ''),
        ('đàm phán thắng cả hai bên', 'handshake_deal', ['đàm phán', 'thương lượng', 'chốt giao dịch', 'win win'], ''),
        ('mở lời tự tin ấn tượng', 'person_celebrating', ['mở lời', 'tự tin', 'ấn tượng đầu', 'thuyết trình'], ''),
        ('đặt câu hỏi gợi mở vấn đề', 'person_thinking', ['đặt câu hỏi', 'khai thác', 'tư duy phản biện'], ''),
        ('email công việc chuyên nghiệp', 'envelope_email', ['email', 'thư từ', 'trao đổi công việc', 'rõ ràng'], ''),
        ('gắn kết hiểu nhau trong nhóm', 'bridge_connect', ['kết nối', 'giao tiếp nhóm', 'giải tỏa hiểu lầm'], ''),
        ('giải quyết mâu thuẫn khéo léo', 'scale_justice', ['mâu thuẫn', 'hòa giải', 'công bằng', 'ứng xử'], ''),
        ('thuyết phục bằng số liệu thật', 'growth_chart', ['thuyết phục', 'bằng chứng', 'số liệu', 'lập luận'], ''),
        ('từ chối lịch sự đúng mực', 'shield_security', ['từ chối', 'ranh giới', 'khéo léo', 'bảo vệ thời gian'], ''),
        ('làm chủ micro thuyết trình', 'megaphone_media', ['thuyết trình', 'diễn thuyết', 'nói trước đám đông'], ''),
        ('đọc vị ngôn ngữ cơ thể', 'magnifying_glass', ['ngôn ngữ cơ thể', 'quan sát', 'tâm lý giao tiếp'], ''),
        ('chìa khóa mở cửa mối quan hệ', 'key_unlock', ['mối quan hệ', 'tin cậy', 'kết giao', 'networking'], ''),
        ('xây dựng lịch hẹn hiệu quả', 'calendar_schedule', ['lịch hẹn', 'họp hiệu quả', 'đúng giờ'], ''),
        ('nối mảnh ghép đồng thuận', 'puzzle_piece', ['đồng thuận', 'phối hợp', 'ăn ý'], ''),
        ('tránh nóng giận khi tranh luận', 'fire_pressure', ['tranh luận', 'bình tĩnh', 'kiểm soát cảm xúc'], ''),
        ('kỹ năng viết thông điệp rõ', 'newspaper_press', ['viết lách', 'trình bày', 'tóm tắt ý'], ''),
    ]),
    ('freelance', 'fl', 'Freelance & Solo Business', 'craft', [
        ('làm việc tự do tại nhà', 'person_working', ['freelance', 'làm tự do', 'work from home', 'solo'], ''),
        ('xây dựng lịch nhận dự án', 'calendar_schedule', ['dự án', 'deadline', 'sắp xếp lịch', 'nhận job'], ''),
        ('định giá dịch vụ chuyên nghiệp', 'credit_card', ['định giá', 'báo giá', 'thanh toán', 'thu nhập freelance'], ''),
        ('tìm khách hàng qua email lạnh', 'envelope_email', ['tìm khách', 'cold email', 'chào dịch vụ', 'client'], ''),
        ('quản lý dòng tiền cá nhân', 'piggy_vault', ['dòng tiền', 'thuế cá nhân', 'tích lũy freelance'], ''),
        ('chốt hợp đồng bảo vệ công sức', 'handshake_deal', ['hợp đồng', 'đặt cọc', 'phạm vi việc', 'bảo vệ'], ''),
        ('xây dựng kênh podcast chuyên môn', 'podcast_mic', ['podcast', 'xây uy tín', 'chuyên gia độc lập'], ''),
        ('đóng gói sản phẩm số bán lặp', 'storefront_shop', ['sản phẩm số', 'khóa học', 'template', 'bán online'], ''),
        ('cân bằng dự án và nghỉ ngơi', 'battery_energy', ['kiệt sức', 'cân bằng', 'giữ sức', 'năng lượng'], ''),
        ('tự động hóa vận hành một người', 'gears_system', ['một người', 'tự động hóa', 'công cụ ai', 'hiệu suất'], ''),
        ('nhận khách quốc tế thu ngoại tệ', 'globe_network', ['khách quốc tế', 'từ xa', 'remote', 'ngoại tệ'], ''),
        ('tăng trưởng doanh thu độc lập', 'growth_chart', ['doanh thu', 'mở rộng', 'khách quay lại'], ''),
        ('hoàn thiện hồ sơ năng lực', 'trophy_crown', ['portfolio', 'uy tín', 'giới thiệu', 'thương hiệu'], ''),
        ('chinh phục mục tiêu thu nhập', 'mountain_peak', ['mục tiêu', 'tự chủ', 'nghề tự do', 'vượt mốc'], ''),
        ('cảnh báo khách quỵt tiền', 'alarm_alert', ['trễ thanh toán', 'rủi ro', 'cọc trước', 'cảnh giác'], ''),
        ('so sánh lương cố định và tự do', 'scale_justice', ['nghỉ việc', 'tự do tài chính', 'lựa chọn nghề'], ''),
    ]),
    ('nong_nghiep_vn', 'nn', 'Nông nghiệp & Đặc sản Việt', 'eco', [
        ('cà phê nông sản xuất khẩu', 'coffee_food', ['cà phê', 'nông sản việt', 'xuất khẩu', 'đặc sản'], ''),
        ('canh tác xanh bền vững', 'leaf_eco', ['hữu cơ', 'bền vững', 'nông nghiệp xanh', 'sạch'], ''),
        ('cửa hàng đặc sản địa phương', 'storefront_shop', ['đặc sản', 'ocop', 'cửa hàng nông sản', 'quà quê'], 'OCOP'),
        ('mùa vụ và lịch thu hoạch', 'calendar_schedule', ['mùa vụ', 'thu hoạch', 'thời tiết', 'kế hoạch trồng'], ''),
        ('đưa hàng ra thị trường thế giới', 'airplane_travel', ['xuất khẩu', 'logictics', 'vận chuyển', 'quốc tế'], ''),
        ('truy xuất nguồn gốc rõ ràng', 'magnifying_glass', ['truy xuất', 'chất lượng', 'kiểm định', 'nguồn gốc'], ''),
        ('hoa sen và sinh thái đồng quê', 'vietnam_lotus', ['đồng quê', 'sinh thái', 'sen việt', 'nông thôn'], ''),
        ('tăng giá trị chuỗi cung ứng', 'growth_chart', ['giá trị', 'chuỗi cung ứng', 'chế biến sâu', 'lợi nhuận'], ''),
        ('liên kết hợp tác xã nông dân', 'team_people', ['hợp tác xã', 'nông dân', 'liên kết', 'cộng đồng'], ''),
        ('nông nghiệp công nghệ cao', 'ai_robot_chip', ['tự động hóa', 'cảm biến', 'nhà kính', 'tưới nhỏ giọt'], ''),
        ('bảo hiểm rủi ro thiên tai', 'shield_security', ['thiên tai', 'hạn hán', 'bảo hiểm nông nghiệp'], ''),
        ('xây dựng thương hiệu nông sản', 'megaphone_media', ['thương hiệu', 'chỉ dẫn địa lý', 'truyền thông'], ''),
        ('tín dụng vốn vay sản xuất', 'credit_card', ['vốn vay', 'tín dụng xanh', 'đầu tư máy móc'], ''),
        ('giao thương nông sản xuyên biên', 'bridge_connect', ['kết nối', 'đối tác xuất khẩu', 'hợp đồng bao tiêu'], ''),
        ('cảnh báo sâu bệnh mất mùa', 'alarm_alert', ['sâu bệnh', 'biến đổi khí hậu', 'cảnh báo mùa vụ'], ''),
        ('học kỹ thuật canh tác mới', 'books_learning', ['tập huấn', 'kỹ thuật mới', 'năng suất'], ''),
    ]),
    ('lao_dong_bhxh', 'ld', 'Lao động, Lương & BHXH', 'legal', [
        ('tính lương và phụ cấp rõ ràng', 'credit_card', ['tiền lương', 'bảng lương', 'phụ cấp', 'lương net'], 'NET'),
        ('quyền lợi bảo hiểm xã hội', 'shield_security', ['bhxh', 'bảo hiểm xã hội', 'rút một lần', 'lương hưu'], 'BHXH'),
        ('hợp đồng lao động chuẩn luật', 'scale_justice', ['hợp đồng lao động', 'luật lao động', 'thử việc', 'quyền lợi'], ''),
        ('kế hoạch nghỉ phép trong năm', 'calendar_schedule', ['nghỉ phép', 'lịch làm việc', 'ngày lễ', 'chấm công'], ''),
        ('thưởng Tết và chia sẻ lợi nhuận', 'money_wealth', ['thưởng tết', 'lương tháng 13', 'thu nhập cuối năm'], ''),
        ('cập nhật chính sách thuế TNCN', 'newspaper_press', ['thuế tncn', 'giảm trừ gia cảnh', 'quyết toán thuế'], ''),
        ('trợ cấp thất nghiệp khi chuyển việc', 'bridge_connect', ['bảo hiểm thất nghiệp', 'chuyển việc', 'thủ tục'], ''),
        ('thư mời nhận việc chính thức', 'envelope_email', ['offer', 'tuyển dụng', 'thỏa thuận lương', 'email'], ''),
        ('kiểm tra đóng thiếu bảo hiểm', 'magnifying_glass', ['tra cứu bhxh', 'rủi ro', 'kiểm tra hồ sơ'], ''),
        ('quy định làm thêm giờ ban đêm', 'hourglass_clock', ['tăng ca', 'làm thêm giờ', 'giới hạn giờ làm'], ''),
        ('nâng cao kỹ năng giữ thu nhập', 'graduation_scroll', ['chứng chỉ', 'bồi dưỡng', 'nâng bậc lương'], ''),
        ('cảnh báo sa thải sai quy định', 'alarm_alert', ['sa thải', 'chấm dứt hợp đồng', 'khiếu nại'], ''),
        ('cân bằng quyền lợi hai phía', 'handshake_deal', ['đối thoại', 'nhân sự', 'công đoàn', 'thỏa thuận'], ''),
        ('giải đáp câu hỏi nhân sự', 'person_thinking', ['tư vấn', 'thắc mắc', 'chế độ phúc lợi'], ''),
        ('bảng checklist hồ sơ nghỉ việc', 'checklist_plan', ['nghỉ việc', 'bàn giao', 'sổ bhxh', 'giấy tờ'], ''),
        ('lộ trình tích lũy hưu trí', 'mountain_peak', ['hưu trí', 'lâu dài', 'an toàn tuổi già'], ''),
    ]),
    ('thiet_ke_kts', 'tk', 'Thiết kế, Nội thất & Kiến trúc', 'realestate', [
        ('mặt tiền cửa hàng ấn tượng', 'storefront_shop', ['mặt tiền', 'thiết kế shop', 'showroom', 'bảng hiệu'], ''),
        ('bố trí không gian sống thông minh', 'house_realestate', ['nội thất', 'kiến trúc', 'không gian nhỏ', 'căn hộ'], ''),
        ('phối ghép vật liệu hài hòa', 'puzzle_piece', ['vật liệu', 'màu sắc', 'gỗ đá', 'phối nội thất'], ''),
        ('góc làm việc tối giản đẹp', 'person_working', ['bàn làm việc', 'góc sáng tạo', 'ánh sáng tự nhiên'], ''),
        ('kiến trúc xanh đón gió trời', 'leaf_eco', ['kiến trúc xanh', 'thông gió', 'sân vườn', 'tiết kiệm điện'], ''),
        ('di sản nhà cổ và vật liệu mộc', 'temple_heritage', ['nhà gỗ', 'kiến trúc việt', 'mái ngói', 'cổ điển'], ''),
        ('dự toán chi phí xây sửa nhà', 'credit_card', ['dự toán', 'ngân sách', 'thi công', 'tránh phát sinh'], ''),
        ('tiến độ hoàn thiện công trình', 'calendar_schedule', ['tiến độ', 'giám sát', 'bàn giao', 'bản vẽ'], ''),
        ('soi kỹ lỗi thi công trước nhận', 'magnifying_glass', ['nghiệm thu', 'chống thấm', 'điện nước', 'kiểm tra'], ''),
        ('ý tưởng cải tạo nhà cũ mới', 'lightbulb_idea', ['cải tạo', 'sửa nhà', 'lột xác', 'ý tưởng thiết kế'], ''),
        ('bộ quy chuẩn bản vẽ kỹ thuật', 'checklist_plan', ['bản vẽ', 'mặt bằng', 'quy chuẩn', 'tỷ lệ'], ''),
        ('cầu nối chủ nhà và kiến trúc sư', 'bridge_connect', ['kiến trúc sư', 'trao đổi', 'thiết kế thi công'], ''),
        ('tầm nhìn phối cảnh tổng thể', 'compass_roadmap', ['quy hoạch', 'phong thủy', 'hướng nhà', 'mặt bằng'], ''),
        ('cảnh báo phát sinh đội giá', 'alarm_alert', ['đội giá', 'sai thiết kế', 'chậm tiến độ'], ''),
        ('tác phẩm đoạt giải kiến trúc', 'trophy_crown', ['giải thưởng', 'thẩm mỹ', 'công trình đẹp'], ''),
        ('góc chụp ảnh nội thất chuẩn', 'camera_studio', ['chụp nội thất', 'ánh sáng', 'phối cảnh'], ''),
    ]),
    ('chanh_niem', 'cm', 'Chánh niệm & Sống tối giản', 'mindful', [
        ('giây phút tĩnh tâm buổi sáng', 'vietnam_lotus', ['chánh niệm', 'thiền định', 'tĩnh tâm', 'bình yên'], ''),
        ('hít thở sâu giảm lo âu', 'leaf_eco', ['hít thở', 'giảm lo âu', 'cân bằng', 'buông bỏ'], ''),
        ('lắng nghe bản thân qua âm nhạc', 'music_notes', ['nhạc thiền', 'thư giãn', 'âm thanh êm', 'tĩnh lặng'], ''),
        ('ngủ sâu không còn trằn trọc', 'sleep_moon', ['ngủ sâu', 'thư thái', 'ban đêm', 'ngắt kết nối'], ''),
        ('sắp xếp lịch sống chậm lại', 'calendar_schedule', ['sống chậm', 'tối giản', 'giản lược', 'ưu tiên'], ''),
        ('thanh lọc thông báo gây nhiễu', 'smartphone_feed', ['detox số', 'giảm mạng xã hội', 'tập trung'], ''),
        ('tự đối thoại nhìn rõ cảm xúc', 'person_thinking', ['nhật ký', 'tự nhận thức', 'chữa lành', 'nội tâm'], ''),
        ('sạc lại nguồn năng lượng tích cực', 'battery_energy', ['nạp lại', 'nghỉ ngơi', 'hồi phục', 'nhẹ nhàng'], ''),
        ('mở khóa hạnh phúc giản đơn', 'key_unlock', ['biết ơn', 'hạnh phúc', 'giản dị', 'mãn nguyện'], ''),
        ('vượt qua áp lực quá tải', 'mountain_peak', ['vững vàng', 'nội lực', 'kiên nhẫn', 'vượt khó'], ''),
        ('nhìn lại giá trị thực cuộc sống', 'compass_roadmap', ['mục đích sống', 'la bàn nội tâm', 'giá trị cốt lõi'], ''),
        ('chữa lành trái tim tổn thương', 'heart_wellness', ['yêu thương', 'bao dung', 'chữa lành', 'an lành'], ''),
        ('tách khỏi vòng lặp suy nghĩ quá', 'chain_break', ['overthinking', 'ngừng lo nghĩ', 'thả lỏng'], ''),
        ('nghiền ngẫm sách hay mỗi tối', 'books_learning', ['đọc chậm', 'sách tâm lý', 'nuôi dưỡng tâm hồn'], ''),
        ('trải nghiệm du lịch chữa lành', 'airplane_travel', ['nghỉ dưỡng', 'du lịch chậm', 'tái tạo'], ''),
        ('lan tỏa năng lượng bình an', 'person_celebrating', ['tích cực', 'niềm vui', 'an nhiên', 'sống trọn'], ''),
    ]),
    ('thoi_su_chinh_sach', 'ts', 'Thời sự & Chính sách công', 'civic', [
        ('nghị định mới có hiệu lực', 'document_stamp', ['nghị định', 'chính sách mới', 'ban hành', 'pháp quy'], 'MỚI'),
        ('quy hoạch tuyến metro đô thị', 'metro_train', ['metro', 'đường sắt đô thị', 'hạ tầng giao thông', 'giao thông công cộng'], 'METRO'),
        ('dự án cầu đường trọng điểm', 'bridge_connect', ['cầu đường', 'cao tốc', 'đầu tư công', 'hạ tầng'], ''),
        ('cải cách thủ tục hành chính', 'checklist_plan', ['thủ tục', 'hành chính công', 'một cửa', 'dịch vụ công'], ''),
        ('định danh điện tử và ví công dân', 'wallet_qr', ['vneid', 'định danh', 'số hóa giấy tờ', 'công dân số'], 'SỐ HÓA'),
        ('bản tin thời sự tổng hợp 24h', 'newspaper_press', ['thời sự', 'tin nóng', 'tiêu điểm', 'báo chí'], '24H'),
        ('giám sát cảnh báo thiên tai bão lũ', 'radar_signal', ['thời tiết', 'cảnh báo bão', 'radar', 'ứng phó'], ''),
        ('hợp tác đối ngoại và hội nhập', 'compass_globe_flight', ['đối ngoại', 'hội nhập', 'hiệp định', 'quốc tế'], ''),
        ('điều tiết lãi suất và lạm phát', 'candlestick_chart', ['lãi suất', 'ngân hàng trung ương', 'chính sách tiền tệ'], ''),
        ('chuyển đổi xanh và phát thải ròng', 'solar_grid', ['net zero', 'năng lượng tái tạo', 'chính sách xanh'], 'NET 0'),
        ('phổ cập giáo dục và thư viện số', 'bookshelf_wisdom', ['giáo dục công', 'thư viện số', 'học tập suốt đời'], ''),
        ('kiểm định an toàn thực phẩm quốc gia', 'microscope_lab', ['kiểm định', 'an toàn thực phẩm', 'chuẩn chất lượng'], ''),
        ('phòng chống tin giả không gian mạng', 'shield_security', ['tin giả', 'kiểm chứng', 'an toàn thông tin'], ''),
        ('hội nghị đối thoại người dân', 'team_people', ['đối thoại', 'lấy ý kiến', 'cộng đồng'], ''),
        ('cân bằng phát triển các vùng miền', 'scale_justice', ['an sinh', 'công bằng', 'phúc lợi xã hội'], ''),
        ('thúc đẩy mục tiêu tăng trưởng GDP', 'growth_chart', ['gdp', 'tăng trưởng kinh tế', 'chỉ tiêu năm'], 'GDP'),
    ]),
    ('khoi_nghiep_so', 'ks', 'Kinh tế số & Sáng tạo nội dung', 'creator', [
        ('phòng livestream bán hàng chuyên nghiệp', 'live_studio_stream', ['livestream', 'bán hàng live', 'chốt đơn live', 'studio'], 'LIVE'),
        ('sản xuất video ngắn đa nền tảng', 'clapperboard_film', ['sản xuất video', 'kịch bản quay', 'dựng phim'], ''),
        ('thanh toán QR không tiền mặt shop', 'wallet_qr', ['mã qr', 'ví điện tử', 'chuyển khoản nhanh', 'pos'], 'QR'),
        ('xây dựng kênh podcast giữ chân nghe', 'podcast_mic', ['podcast', 'thu âm', 'kênh âm thanh', 'nội dung sâu'], ''),
        ('cộng đồng người theo dõi trung thành', 'team_people', ['người theo dõi', 'cộng đồng', 'tệp fan'], ''),
        ('tự động hóa sản xuất bằng AI', 'ai_robot_chip', ['ai sáng tạo', 'quy trình ai', 'tối ưu kênh'], 'AI'),
        ('bật kiếm tiền nội dung sáng tạo', 'money_wealth', ['kiếm tiền', 'quảng cáo', 'affiliate', 'doanh thu kênh'], ''),
        ('hợp đồng nhãn hàng booking chuẩn', 'document_stamp', ['booking', 'nhãn hàng', 'hợp đồng quảng cáo'], ''),
        ('theo dõi xu hướng nóng theo giờ', 'radar_signal', ['xu hướng', 'bắt sóng', 'chủ đề nóng', 'dữ liệu'], ''),
        ('tối ưu góc quay và ánh sáng', 'camera_studio', ['ánh sáng', 'máy quay', 'setup góc quay'], ''),
        ('phân tích biểu đồ giữ chân khán giả', 'candlestick_chart', ['giữ chân', 'chỉ số xem', 'tối ưu nội dung'], ''),
        ('kho ý tưởng kịch bản 365 ngày', 'bookshelf_wisdom', ['kho ý tưởng', 'biên kịch', 'đọc sách viết lách'], ''),
        ('lan tỏa thương hiệu số toàn cầu', 'compass_globe_flight', ['vươn ra quốc tế', 'đa ngôn ngữ', 'kênh ngoại'], ''),
        ('tăng tốc mở rộng đội ngũ media', 'rocket_launch', ['mở rộng kênh', 'team media', 'scale up'], ''),
        ('lịch sản xuất và xuất bản đều đặn', 'calendar_schedule', ['lịch đăng', 'duy trì đều', 'kỷ luật nội dung'], ''),
        ('bảo vệ bản quyền chất xám số', 'shield_security', ['bản quyền', 'chống reup', 'sở hữu trí tuệ'], ''),
    ]),
    ('chung_khoan_crypto', 'ck', 'Chứng khoán, Vàng & Tài sản số', 'quant', [
        ('phân tích nến kỹ thuật chuyên sâu', 'candlestick_chart', ['biểu đồ nến', 'phân tích kỹ thuật', 'kháng cự', 'hỗ trợ'], 'TA'),
        ('thanh khoản và ví tài sản số', 'wallet_qr', ['ví điện tử', 'tài sản số', 'giao dịch nhanh', 'thanh khoản'], ''),
        ('tầm soát tín hiệu dòng tiền lớn', 'radar_signal', ['dòng tiền', 'cá mập', 'tín hiệu thị trường', 'radar'], ''),
        ('thẩm định báo cáo tài chính quý', 'document_stamp', ['báo cáo tài chính', 'kiểm toán', 'bctc', 'cổ tức'], 'BCTC'),
        ('chiến lược phân bổ vốn an toàn', 'compass_globe_flight', ['đa thị trường', 'phân bổ tài sản', 'ngoại tệ'], ''),
        ('quản trị rủi ro và đặt cắt lỗ', 'shield_security', ['cắt lỗ', 'quản trị rủi ro', 'bảo toàn vốn'], ''),
        ('sách kinh điển về đầu tư giá trị', 'bookshelf_wisdom', ['đầu tư giá trị', 'tư duy đầu tư', 'kinh điển'], ''),
        ('đo lường lợi suất kép dài hạn', 'growth_chart', ['lợi suất', 'tích sản', 'dài hạn', 'cổ phiếu tăng trưởng'], ''),
        ('kiểm chứng dự án trước khi xuống tiền', 'microscope_lab', ['thẩm định', 'due diligence', 'minh bạch'], ''),
        ('tâm lý FOMO khi thị trường biến động', 'alarm_alert', ['fomo', 'hoảng loạn', 'biến động', 'kỷ luật'], ''),
        ('giữ vững nguyên tắc không vay margin', 'scale_justice', ['margin', 'đòn bẩy', 'cân bằng rủi ro'], ''),
        ('tin tức vĩ mô tác động thị trường', 'newspaper_press', ['vĩ mô', 'fed', 'tỷ giá', 'lạm phát'], ''),
        ('chu kỳ kinh tế và thời điểm mua', 'hourglass_clock', ['chu kỳ', 'thời điểm', 'kiên nhẫn'], ''),
        ('cảnh báo lừa đảo sàn đầu tư ảo', 'chain_break', ['lừa đảo', 'sàn ảo', 'đa cấp tài chính'], ''),
        ('tối ưu danh mục hưu trí chủ động', 'piggy_vault', ['tích lũy', 'hưu trí', 'tự do tài chính'], ''),
        ('kết nối công cụ tự động theo dõi giá', 'ai_robot_chip', ['cảnh báo giá', 'bot theo dõi', 'định lượng'], ''),
    ]),
    ('xe_dien_nang_luong', 'xd', 'Xe điện & Năng lượng tương lai', 'eco', [
        ('trạm sạc nhanh cho xe điện đô thị', 'ev_charging_car', ['xe điện', 'trạm sạc', 'sạc nhanh', 'ev'], 'EV'),
        ('điện mặt trời áp mái hộ gia đình', 'solar_grid', ['điện mặt trời', 'áp mái', 'tiết kiệm điện', 'năng lượng sạch'], 'SOLAR'),
        ('tàu metro điện giảm kẹt xe phố', 'metro_train', ['tàu điện', 'metro', 'giao thông xanh', 'đô thị'], ''),
        ('tuổi thọ pin và công nghệ sạc mới', 'battery_energy', ['pin lithium', 'dung lượng pin', 'bảo hành pin'], ''),
        ('chi phí vận hành xe điện so xăng', 'candlestick_chart', ['chi phí nuôi xe', 'tiết kiệm nhiên liệu', 'so sánh'], ''),
        ('cảm biến radar hỗ trợ lái an toàn', 'radar_signal', ['hỗ trợ lái', 'adas', 'cảm biến an toàn'], 'ADAS'),
        ('ứng dụng thanh toán sạc xe không chạm', 'wallet_qr', ['quét qr sạc', 'thanh toán trạm sạc', 'ứng dụng xe'], ''),
        ('giấy chứng nhận tiêu chuẩn khí thải', 'document_stamp', ['kiểm định', 'tiêu chuẩn xanh', 'tín chỉ carbon'], ''),
        ('nghiên cứu vật liệu pin thế hệ mới', 'microscope_lab', ['pin thể rắn', 'r&d', 'phòng thí nghiệm'], ''),
        ('chuỗi cung ứng giao thông xanh toàn cầu', 'compass_globe_flight', ['xuất khẩu xe', 'công nghiệp xanh', 'toàn cầu'], ''),
        ('hạ tầng trạm dừng và bảo dưỡng mới', 'storefront_shop', ['xưởng dịch vụ', 'trạm dừng', 'bảo dưỡng'], ''),
        ('tối ưu lộ trình sạc đường dài', 'compass_roadmap', ['đường dài', 'bản đồ sạc', 'lên lịch đi'], ''),
        ('giảm khí thải cải thiện không khí', 'leaf_eco', ['không khí sạch', 'xanh hóa', 'phát thải thấp'], ''),
        ('đầu tư quỹ năng lượng bền vững', 'growth_chart', ['năng lượng xanh', 'tăng trưởng bền vững', 'esg'], 'ESG'),
        ('an toàn điện áp và chống cháy nổ', 'shield_security', ['an toàn pin', 'tiêu chuẩn chống cháy', 'bảo vệ'], ''),
        ('cẩm nang sử dụng xe điện bền bỉ', 'bookshelf_wisdom', ['cẩm nang', 'mẹo sạc đúng cách', 'bảo quản'], ''),
    ]),
    ('phong_thuy_doi_song', 'pt', 'Không gian sống & Lối sống Việt', 'mindful', [
        ('sắp xếp góc đọc sách ngập ánh sáng', 'bookshelf_wisdom', ['góc đọc sách', 'kệ sách', 'nhà ấm cúng', 'thư giãn'], ''),
        ('căn hộ đón gió và năng lượng mặt trời', 'solar_grid', ['ánh sáng tự nhiên', 'nhà xanh', 'tiết kiệm năng lượng'], ''),
        ('sống gần tuyến metro tiện đi làm', 'metro_train', ['gần metro', 'vị trí vàng', 'di chuyển tiện'], ''),
        ('tối ưu tài chính sinh hoạt gia đình', 'wallet_qr', ['chi tiêu nhà', 'sổ chi tiêu', 'tối ưu ngân sách'], ''),
        ('vật phẩm hoa sen thanh tịnh không gian', 'vietnam_lotus', ['hoa sen', 'an yên', 'trang trí việt'], ''),
        ('nhà cửa gọn gàng theo nhịp sống chậm', 'house_realestate', ['dọn nhà', 'tối giản', 'không gian sống'], ''),
        ('giấy tờ pháp lý nhà cửa ngăn nắp', 'document_stamp', ['lưu trữ giấy tờ', 'hồ sơ nhà', 'sổ sách'], ''),
        ('dự án cải tạo sân vườn xanh mát', 'leaf_eco', ['ban công xanh', 'trồng cây', 'sân vườn nhỏ'], ''),
        ('lịch dọn dẹp và chăm sóc tổ ấm', 'calendar_schedule', ['lịch dọn nhà', 'nề nếp', 'thói quen tốt'], ''),
        ('thưởng trà và cà phê góc ban công', 'coffee_food', ['trà chiều', 'cà phê nhà', 'tận hưởng'], ''),
        ('nếp nhà truyền thống gắn kết nhiều thế hệ', 'temple_heritage', ['truyền thống', 'di sản gia đình', 'tết việt'], ''),
        ('cân bằng nghỉ ngơi và nạp năng lượng', 'sleep_moon', ['phòng ngủ êm', 'giấc ngủ ngon', 'tĩnh lặng'], ''),
        ('góc làm việc sáng tạo tại nhà', 'person_working', ['làm việc tại nhà', 'bàn học đẹp', 'tập trung'], ''),
        ('kết nối chuyến đi cuối tuần nạp pin', 'compass_globe_flight', ['đổi gió', 'cuối tuần', 'du lịch ngắn'], ''),
        ('giữ tinh thần nhẹ nhàng mỗi sớm mai', 'heart_wellness', ['biết ơn', 'nhẹ nhàng', 'hạnh phúc giản đơn'], ''),
        ('bộ dụng cụ kiểm tra an toàn điện nước', 'shield_security', ['an toàn nhà ở', 'điện nước', 'phòng cháy'], ''),
    ]),
    ('y_hoc_dinh_duong', 'yd', 'Dinh dưỡng & Chăm sóc chủ động', 'health', [
        ('phân tích vi chất tại phòng xét nghiệm', 'microscope_lab', ['xét nghiệm', 'vi chất', 'chỉ số máu', 'tầm soát'], ''),
        ('theo dõi biểu đồ đường huyết và BMI', 'candlestick_chart', ['đường huyết', 'chỉ số sức khỏe', 'bmi', 'cân nặng'], ''),
        ('tầm soát sớm nguy cơ bệnh mãn tính', 'radar_signal', ['tầm soát sớm', 'dấu hiệu cảnh báo', 'phòng ngừa'], ''),
        ('hồ sơ bệnh án và đơn thuốc điện tử', 'document_stamp', ['bệnh án điện tử', 'đơn thuốc', 'bảo hiểm y tế'], ''),
        ('thư viện kiến thức dinh dưỡng chuẩn khoa', 'bookshelf_wisdom', ['dinh dưỡng', 'sách sức khỏe', 'khoa học ăn'], ''),
        ('bữa ăn sạch đủ nhóm chất mỗi ngày', 'coffee_food', ['ăn sạch', 'thực đơn lành mạnh', 'chất xơ', 'đạm'], ''),
        ('khám định kỳ cùng bác sĩ chuyên khoa', 'stethoscope_med', ['bác sĩ', 'khám sức khỏe', 'tư vấn y tế'], ''),
        ('di truyền và cơ địa cá nhân hóa', 'dna_science', ['gen', 'cơ địa', 'dinh dưỡng cá nhân'], ''),
        ('chương trình vận động tăng sức bền', 'dumbbell_fitness', ['vận động', 'đi bộ', 'tập luyện đều'], ''),
        ('bảo vệ sức khỏe tim mạch dài lâu', 'heart_wellness', ['tim mạch', 'huyết áp', 'tuần hoàn'], ''),
        ('ngủ đủ giấc giúp tái tạo tế bào', 'sleep_moon', ['ngủ sâu', 'hồi phục', 'miễn dịch'], ''),
        ('nhật ký theo dõi nước uống và năng lượng', 'battery_energy', ['uống đủ nước', 'tỉnh táo', 'phục hồi'], ''),
        ('chăm sóc tinh thần tích cực chủ động', 'brain_neural', ['giảm stress', 'sức khỏe tinh thần', 'cân bằng'], ''),
        ('chi trả viện phí nhanh qua ví điện tử', 'wallet_qr', ['thanh toán viện phí', 'bhyt', 'tiện lợi'], ''),
        ('cảnh báo thực phẩm chức năng trôi nổi', 'alarm_alert', ['hàng giả', 'quảng cáo sai', 'thận trọng'], ''),
        ('du lịch nghỉ dưỡng phục hồi sức khỏe', 'compass_globe_flight', ['nghỉ dưỡng', 'du lịch sức khỏe', 'chữa lành'], ''),
    ]),
    ('du_hoc_nghe_nghiep', 'dn', 'Học bổng, Ngoại ngữ & Hội nhập', 'education', [
        ('hành trình bay quốc tế săn học bổng', 'compass_globe_flight', ['du học', 'học bổng', 'chuyến bay', 'quốc tế'], 'GLOBE'),
        ('kho sách luyện thi ngoại ngữ hiệu quả', 'bookshelf_wisdom', ['ngoại ngữ', 'ielts', 'từ vựng', 'tự học'], ''),
        ('chứng chỉ và hồ sơ công chứng chuẩn', 'document_stamp', ['hồ sơ', 'bằng cấp', 'chứng thực', 'visa'], 'VISA'),
        ('lễ tốt nghiệp đại học và cao học', 'graduation_scroll', ['tốt nghiệp', 'thạc sĩ', 'bằng đại học'], ''),
        ('lớp học và hội thảo kỹ năng trực tuyến', 'live_studio_stream', ['học online', 'hội thảo', 'lớp trực tuyến'], ''),
        ('nghiên cứu học thuật trong phòng lab', 'microscope_lab', ['nghiên cứu sinh', 'luận văn', 'học thuật'], ''),
        ('mốc hạn nộp hồ sơ học bổng năm', 'calendar_schedule', ['hạn nộp', 'deadline', 'kế hoạch học'], ''),
        ('chi trả học phí quốc tế minh bạch', 'wallet_qr', ['học phí', 'chuyển tiền học', 'tiết kiệm'], ''),
        ('xây dựng dự án cá nhân gây ấn tượng', 'person_working', ['dự án cá nhân', 'portfolio', 'kinh nghiệm'], ''),
        ('chinh phục mục tiêu điểm số cao', 'target_bullseye', ['mục tiêu điểm', 'lộ trình thi', 'ôn tập'], ''),
        ('bản tin cơ hội việc làm toàn cầu', 'newspaper_press', ['tuyển dụng quốc tế', 'cơ hội nghề', 'việc làm'], ''),
        ('kết nối cựu sinh viên và cố vấn', 'bridge_connect', ['mentor', 'cố vấn', 'mạng lưới'], ''),
        ('săn cơ hội thực tập công ty lớn', 'radar_signal', ['thực tập', 'tìm cơ hội', 'mạng lưới nghề'], ''),
        ('kỷ luật tự học tiếng Anh mỗi sáng', 'hourglass_clock', ['thói quen học', 'luyện nói', 'mỗi ngày'], ''),
        ('đo lường tiến độ tăng trình ngoại ngữ', 'candlestick_chart', ['tiến bộ', 'điểm chuẩn', 'đo lường'], ''),
        ('lập ngân sách sinh hoạt khi xa nhà', 'piggy_vault', ['chi phí sống', 'tự lập', 'tiết kiệm'], ''),
    ]),
    ('giai_tri_van_hoa', 'gv', 'Điện ảnh, Âm nhạc & Xu hướng', 'cinema', [
        ('hậu trường sản xuất phim điện ảnh', 'clapperboard_film', ['điện ảnh', 'phim chiếu rạp', 'hậu trường', 'đạo diễn'], 'PHIM'),
        ('buổi phát sóng giao lưu trực tiếp sao', 'live_studio_stream', ['giao lưu', 'phát sóng trực tiếp', 'showbiz'], 'LIVE'),
        ('giai điệu thịnh hành trên bảng xếp hạng', 'music_notes', ['âm nhạc', 'ca khúc', 'hit', 'bảng xếp hạng'], ''),
        ('thư viện kịch bản và tác phẩm kinh điển', 'bookshelf_wisdom', ['kịch bản', 'tiểu thuyết', 'chuyển thể'], ''),
        ('phòng thu âm thanh và podcast nghệ thuật', 'podcast_mic', ['phòng thu', 'lồng tiếng', 'giọng hát'], ''),
        ('lễ trao giải nghệ thuật danh giá', 'trophy_crown', ['giải thưởng', 'đề cử', 'chiến thắng'], ''),
        ('phân tích doanh thu phòng vé cuối tuần', 'candlestick_chart', ['phòng vé', 'doanh thu phim', 'kỷ lục'], ''),
        ('bảo chứng bản quyền và phát hành số', 'document_stamp', ['bản quyền', 'phát hành', 'giấy phép'], ''),
        ('đặt vé xem phim và hòa nhạc nhanh gọn', 'wallet_qr', ['đặt vé', 'concert', 'quét mã'], ''),
        ('lưu diễn quốc tế và giao lưu văn hóa', 'compass_globe_flight', ['lưu diễn', 'quốc tế', 'văn hóa'], ''),
        ('nét đẹp áo dài trên sân khấu lớn', 'ao_dai_culture', ['áo dài', 'sân khấu', 'bản sắc việt'], ''),
        ('khởi nguồn xu hướng giải trí mới nổi', 'radar_signal', ['xu hướng', 'viral', 'bùng nổ'], ''),
        ('review phim góc nhìn chuyên môn sâu', 'newspaper_press', ['review phim', 'bình luận', 'báo chí'], ''),
        ('đằng sau góc máy và ánh sáng đẹp', 'camera_studio', ['quay phim', 'màu phim', 'kỹ xảo'], ''),
        ('lịch công chiếu và sự kiện âm nhạc', 'calendar_schedule', ['lịch chiếu', 'sự kiện', 'công chiếu'], ''),
        ('câu chuyện hậu trường truyền cảm hứng', 'person_celebrating', ['cảm hứng', 'cống hiến', 'nghệ sĩ'], ''),
    ]),
    ('thue_ke_toan', 'tk', 'Thuế, Kế toán & Hóa đơn', 'tax_slate', [
        ('hóa đơn điện tử và chứng từ chuẩn', 'tax_invoice', ['hóa đơn', 'chứng từ', 'kế toán', 'thuế'], 'HĐĐT'),
        ('quyết toán thuế thu nhập cá nhân', 'document_stamp', ['quyết toán', 'thuế tncn', 'hoàn thuế'], ''),
        ('kiểm soát dòng tiền doanh nghiệp', 'money_wealth', ['dòng tiền', 'sổ sách', 'cân đối thu chi'], ''),
        ('soát xét chi phí hợp lệ cuối quý', 'magnifying_glass', ['chi phí hợp lệ', 'kiểm toán', 'báo cáo'], ''),
        ('biểu đồ lợi nhuận sau thuế', 'growth_chart', ['lợi nhuận', 'doanh thu ròng', 'báo cáo tài chính'], ''),
        ('bảng kê và deadline nộp thuế', 'calendar_schedule', ['hạn nộp thuế', 'lịch kế toán', 'kê khai'], ''),
        ('lá chắn an toàn pháp lý thuế', 'shield_security', ['tuân thủ', 'an toàn thuế', 'rủi ro pháp lý'], ''),
        ('quản lý bảng lương nhân viên', 'checklist_plan', ['bảng lương', 'bhxh', 'chế độ'], ''),
        ('hợp đồng dịch vụ kế toán thuế', 'handshake_deal', ['dịch vụ kế toán', 'thuê ngoài', 'tư vấn thuế'], ''),
        ('thẻ thanh toán và đối soát sao kê', 'credit_card', ['sao kê', 'đối soát', 'ngân hàng'], ''),
        ('lưu trữ hồ sơ điện tử đám mây', 'globe_network', ['lưu trữ số', 'đám mây', 'bảo mật'], ''),
        ('cảnh báo truy thu và phạt chậm nộp', 'alarm_alert', ['truy thu', 'chậm nộp', 'cảnh báo thuế'], '!'),
        ('chìa khóa tối ưu chi phí vận hành', 'key_unlock', ['tối ưu thuế', 'tiết kiệm hợp pháp'], ''),
        ('hệ thống phần mềm kế toán tự động', 'gears_system', ['phần mềm kế toán', 'tự động hóa'], ''),
        ('phân tích biên lợi nhuận theo quý', 'stock_candlestick', ['biên lợi nhuận', 'tài chính quý'], ''),
        ('quét mã chuyển khoản đóng thuế', 'qr_payment', ['chuyển khoản', 'mã qr', 'kho bạc'], ''),
    ]),
    ('nhuong_quyen_fnb', 'nq', 'Nhượng quyền & Chuỗi cửa hàng', 'retail_amber', [
        ('mô hình nhượng quyền chuỗi quán', 'franchise_shop', ['nhượng quyền', 'mở chuỗi', 'franchise'], 'CHUỖI'),
        ('thiết kế mặt bằng cửa hàng chuẩn', 'storefront_shop', ['mặt bằng', 'điểm bán', 'khai trương'], ''),
        ('menu đồ uống và biên lợi nhuận cao', 'coffee_food', ['menu', 'đồ uống', 'cost nguyên liệu'], ''),
        ('công thức vận hành đồng bộ nhiều chi nhánh', 'gears_system', ['đồng bộ', 'sop', 'nhân bản'], ''),
        ('đóng gói đơn giao hàng mang đi', 'warehouse_parcel', ['takeaway', 'đóng gói', 'giao hàng'], ''),
        ('quét mã QR gọi món tại bàn', 'qr_payment', ['order qr', 'thanh toán nhanh', 'pos'], ''),
        ('hợp đồng nhượng quyền thương hiệu', 'handshake_deal', ['ký kết nhượng quyền', 'phí bản quyền'], ''),
        ('bảng kiểm tra chất lượng chi nhánh', 'checklist_plan', ['kiểm tra chất lượng', 'quy chuẩn'], ''),
        ('bùng nổ đơn trên phiên livestream', 'livestream_cart', ['livestream quán', 'voucher live'], 'LIVE'),
        ('bản đồ chọn vị trí đông khách', 'compass_roadmap', ['vị trí đẹp', 'lưu lượng khách'], ''),
        ('học nghề pha chế và đào tạo nhân sự', 'diploma_cap', ['đào tạo pha chế', 'chứng chỉ'], ''),
        ('đánh giá điểm hòa vốn mặt bằng', 'target_bullseye', ['điểm hòa vốn', 'hoàn vốn'], ''),
        ('đội ngũ quản lý cửa hàng chuyên nghiệp', 'team_people', ['nhân sự quán', 'quản lý ca'], ''),
        ('quảng bá khai trương rầm rộ khu phố', 'megaphone_media', ['khai trương', 'khuyến mãi', 'kéo khách'], ''),
        ('tăng trưởng số lượng chi nhánh', 'growth_chart', ['mở rộng chuỗi', 'tăng trưởng'], ''),
        ('ăn mừng cột mốc 100 chi nhánh', 'person_celebrating', ['cột mốc', 'thành công chuỗi'], ''),
    ]),
    ('tu_dong_hoa_ai', 'td', 'Tự động hóa AI & Quy trình', 'tech', [
        ('sơ đồ luồng tự động hóa AI', 'ai_workflow_nodes', ['workflow ai', 'n8n', 'make', 'tự động hóa'], 'AUTO'),
        ('chip xử lý mô hình ngôn ngữ lớn', 'ai_robot_chip', ['llm', 'mô hình ai', 'agent'], 'AI'),
        ('bàn làm việc tối ưu cùng trợ lý số', 'laptop_workspace', ['trợ lý ai', 'tăng tốc công việc'], ''),
        ('cỗ máy chạy quy trình 24/7', 'gears_system', ['chạy ngầm', '24/7', 'không nghỉ'], ''),
        ('kết nối webhook và API đa nền tảng', 'globe_network', ['api', 'webhook', 'tích hợp'], ''),
        ('phóng tên lửa năng suất gấp 10 lần', 'rocket_launch', ['gấp 10 lần', 'bứt phá năng suất'], '10X'),
        ('tài liệu hóa quy trình chuẩn SOP', 'checklist_plan', ['sop', 'tài liệu chuẩn', 'biểu mẫu'], ''),
        ('bảo mật dữ liệu nội bộ khi dùng AI', 'shield_security', ['bảo mật dữ liệu', 'quyền riêng tư'], ''),
        ('tiết kiệm hàng chục giờ mỗi tuần', 'hourglass_clock', ['tiết kiệm thời gian', 'nhanh gọn'], ''),
        ('gửi thông báo và email tự động', 'envelope_email', ['auto email', 'chăm sóc tự động'], ''),
        ('hệ thống quét sóng dữ liệu thị trường', 'radar_signal', ['quét dữ liệu', 'phân tích xu hướng'], ''),
        ('sản xuất nội dung podcast bằng AI', 'podcast_wave', ['âm thanh ai', 'podcast tự động'], ''),
        ('đo lường hiệu quả ROI tự động hóa', 'stock_candlestick', ['roi', 'tiết kiệm chi phí'], ''),
        ('làm việc nhẹ nhàng bớt áp lực lặp lại', 'person_working', ['nhàn hơn', 'bớt thủ công'], ''),
        ('mảnh ghép đồng bộ công cụ làm việc', 'puzzle_piece', ['đồng bộ', 'liên thông'], ''),
        ('bừng sáng ý tưởng ứng dụng thực tế', 'lightbulb_idea', ['ý tưởng ai', 'sáng tạo'], ''),
    ]),
    ('suc_khoe_tinh_than', 'st', 'Phòng chống Burnout & Cân bằng', 'wellness_sage', [
        ('ngọn nến cạn năng lượng vì quá tải', 'burnout_candle', ['burnout', 'kiệt sức', 'quá tải'], ''),
        ('nạp lại pin tinh thần cuối tuần', 'battery_energy', ['nạp năng lượng', 'nghỉ ngơi', 'hồi phục'], ''),
        ('ngủ đủ giấc phục hồi trí nhớ', 'sleep_moon', ['ngủ sâu', 'giấc ngủ', 'nghỉ trưa'], ''),
        ('bữa cơm ấm cùng gia đình nhỏ', 'family_dinner', ['bữa cơm nhà', 'gắn kết', 'ấm áp'], ''),
        ('lắng nghe podcast chữa lành đêm muộn', 'podcast_wave', ['chữa lành', 'tâm sự', 'bình yên'], ''),
        ('ngắt kết nối mạng xã hội trước khi ngủ', 'smartphone_feed', ['detox điện thoại', 'giảm lướt'], ''),
        ('giữ ranh giới công việc và cuộc sống', 'shield_security', ['ranh giới', 'bảo vệ tinh thần'], ''),
        ('điều hòa nhịp thở giảm căng thẳng', 'heart_wellness', ['hít thở sâu', 'thư giãn', 'an yên'], ''),
        ('gỡ bỏ nút thắt áp lực vô hình', 'chain_break', ['buông bỏ', 'giải tỏa', 'tự do'], ''),
        ('so sánh bản thân và mạng xã hội', 'mask_mirror', ['tự ti', 'so sánh', 'áp lực đồng trang lứa'], ''),
        ('lên lịch nghỉ phép nạp lại động lực', 'calendar_schedule', ['lịch nghỉ', 'cân bằng'], ''),
        ('tâm trí minh mẫn tìm lại định hướng', 'compass_roadmap', ['định hướng', 'lắng nghe mình'], ''),
        ('cơn giận và áp lực công sở tích tụ', 'fire_pressure', ['nóng giận', 'stress', 'căng thẳng'], ''),
        ('thời gian tĩnh lặng bên thiên nhiên', 'leaf_eco', ['thiên nhiên', 'tĩnh tâm', 'xanh mát'], ''),
        ('người tự vấn để hiểu rõ bản thân', 'person_thinking', ['tự vấn', 'chậm lại', 'hiểu mình'], ''),
        ('tìm lại niềm vui từ những điều nhỏ', 'person_celebrating', ['tích cực', 'niềm vui nhỏ'], ''),
    ]),
    ('thue_nha_cho_thue', 'tn', 'Thuê nhà, Hợp đồng & An cư', 'realestate', [
        ('chìa khóa và hợp đồng thuê nhà', 'rental_key_contract', ['hợp đồng thuê', 'đặt cọc', 'nhận nhà'], 'CỌC'),
        ('khảo sát giá thuê và vị trí căn hộ', 'house_realestate', ['giá thuê', 'chung cư', 'phòng trọ'], ''),
        ('kiểm tra sổ hồng và chủ nhà chính chủ', 'document_stamp', ['sổ hồng', 'pháp lý nhà', 'chính chủ'], ''),
        ('cảnh báo bẫy mất tiền cọc thuê trọ', 'alarm_alert', ['mất cọc', 'bẫy thuê nhà', 'lưu ý'], '!'),
        ('soát kỹ hiện trạng điện nước bàn giao', 'magnifying_glass', ['biên bản bàn giao', 'kiểm tra phòng'], ''),
        ('quỹ tiết kiệm mua căn nhà đầu tiên', 'piggy_vault', ['mua nhà', 'tích góp', 'trả góp'], ''),
        ('thanh toán tiền nhà hàng tháng qua QR', 'qr_payment', ['tiền nhà', 'đóng tiền phòng'], ''),
        ('bảng tính chi phí phát sinh sinh hoạt', 'tax_invoice', ['chi phí phát sinh', 'điện nước', 'phí quản lý'], ''),
        ('hợp tác môi giới và chủ nhà uy tín', 'handshake_deal', ['môi giới', 'uy tín', 'thỏa thuận'], ''),
        ('cân bằng giữa thuê nhà hay vay mua', 'scale_justice', ['thuê hay mua', 'so sánh bài toán'], ''),
        ('bản đồ khoảng cách đi làm hàng ngày', 'vn_motorbike_trip', ['gần chỗ làm', 'di chuyển'], ''),
        ('hành trình tích lũy đến căn nhà mơ ước', 'office_ladder', ['an cư', 'mục tiêu nhà ở'], ''),
        ('kiểm tra an ninh khu trọ và PCCC', 'shield_security', ['an ninh', 'pccc', 'an toàn'], ''),
        ('bữa cơm đầu tiên tại tổ ấm mới', 'family_dinner', ['tổ ấm mới', 'tân gia'], ''),
        ('lập danh sách đồ đạc cần mua khi dọn nhà', 'checklist_plan', ['chuyển nhà', 'danh sách đồ'], ''),
        ('mẹo đàm phán giá thuê giảm 10%', 'lightbulb_idea', ['đàm phán', 'giảm giá thuê'], ''),
    ]),
    ('thang_tien_cong_so', 'tt', 'Thăng tiến, Phỏng vấn & Công sở', 'tax_slate', [
        ('nấc thang thăng tiến sự nghiệp', 'office_ladder', ['thăng tiến', 'tăng lương', 'lên chức'], 'LEVEL'),
        ('bằng cấp và chứng chỉ nghề nghiệp', 'diploma_cap', ['bằng cấp', 'chứng chỉ', 'nâng trình'], ''),
        ('kỹ năng đàm phán mức lương xứng đáng', 'handshake_deal', ['deal lương', 'phỏng vấn', 'đàm phán'], ''),
        ('mục tiêu nghề nghiệp rõ ràng 5 năm', 'target_bullseye', ['lộ trình nghề', 'mục tiêu 5 năm'], ''),
        ('xây dựng hồ sơ CV nổi bật nhà tuyển dụng', 'document_stamp', ['viết cv', 'hồ sơ xin việc'], ''),
        ('phân tích thế mạnh và kỹ năng lõi', 'magnifying_glass', ['thế mạnh', 'kỹ năng lõi'], ''),
        ('cân bằng công việc văn phòng và gia đình', 'scale_justice', ['work life balance', 'cân bằng'], ''),
        ('làm việc nhóm ăn ý với đồng nghiệp', 'team_people', ['teamwork', 'đồng nghiệp', 'phối hợp'], ''),
        ('vượt qua áp lực KPI và sếp khó tính', 'fire_pressure', ['áp lực kpi', 'công sở', 'vượt khó'], ''),
        ('tinh thần học hỏi suốt đời để bứt phá', 'bookshelf_wisdom', ['học hỏi', 'phát triển bản thân'], ''),
        ('dẫn dắt dự án và khẳng định uy tín', 'trophy_crown', ['trưởng nhóm', 'lãnh đạo', 'thành tích'], ''),
        ('giao tiếp khéo léo qua email công việc', 'envelope_email', ['email công sở', 'giao tiếp'], ''),
        ('cảnh báo dấu hiệu nên chuyển việc mới', 'alarm_alert', ['nghỉ việc', 'chuyển việc', 'dấu hiệu'], ''),
        ('làm chủ công cụ số giúp tăng năng suất', 'laptop_workspace', ['năng suất', 'excel', 'công cụ số'], ''),
        ('sắp xếp thời gian ưu tiên việc quan trọng', 'calendar_schedule', ['ưu tiên', 'sắp xếp việc'], ''),
        ('chúc mừng nhận thư mời làm việc mơ ước', 'person_celebrating', ['offer', 'đậu phỏng vấn'], ''),
    ]),
    ('an_toan_giao_thong_vn', 'gt', 'Giao thông, Du lịch & Di chuyển VN', 'travel_ocean', [
        ('lá chắn an toàn giao thông đô thị', 'traffic_shield', ['an toàn giao thông', 'đèn đỏ', 'luật'], 'ATGT'),
        ('phượt xe máy cung đường đẹp Việt Nam', 'vn_motorbike_trip', ['phượt', 'xe máy', 'cung đường'], 'PHƯỢT'),
        ('chuyến bay khám phá điểm đến mới', 'airplane_travel', ['máy bay', 'săn vé', 'du lịch'], ''),
        ('bản đồ hành trình xuyên Việt chi tiết', 'compass_globe_flight', ['xuyên việt', 'lịch trình', 'bản đồ'], ''),
        ('di chuyển văn minh bằng tàu metro', 'metro_train', ['metro', 'tàu điện', 'đô thị'], ''),
        ('chăm sóc và bảo dưỡng xe ô tô định kỳ', 'car_mobility', ['bảo dưỡng xe', 'ô tô', 'lái xe'], ''),
        ('sạc xe điện xanh trên cao tốc', 'ev_charging_car', ['xe điện', 'trạm sạc', 'cao tốc'], ''),
        ('kiểm tra giấy tờ xe và bảo hiểm', 'document_stamp', ['giấy tờ xe', 'bảo hiểm', 'bằng lái'], ''),
        ('dự toán chi phí xăng xe và vé cầu đường', 'tax_invoice', ['chi phí đi lại', 'xăng xe'], ''),
        ('cảnh báo lỗi vi phạm và phạt nguội', 'alarm_alert', ['phạt nguội', 'tốc độ', 'cảnh báo'], '!'),
        ('thanh toán phí không dừng và vé tàu', 'qr_payment', ['etc', 'vé tàu', 'thanh toán'], ''),
        ('năng lượng xanh cho giao thông tương lai', 'solar_turbine', ['năng lượng sạch', 'giao thông xanh'], ''),
        ('lập danh sách hành lý gọn nhẹ thông minh', 'checklist_plan', ['hành lý', 'chuẩn bị đi xa'], ''),
        ('khám phá di sản văn hóa dọc đường đi', 'temple_heritage', ['di sản', 'du lịch văn hóa'], ''),
        ('chụp ảnh lưu giữ khoảnh khắc đẹp', 'camera_studio', ['check in', 'góc ảnh đẹp'], ''),
        ('về nhà an toàn sum họp gia đình', 'family_dinner', ['về quê', 'sum họp', 'an toàn'], ''),
    ]),
    ('thuong_mai_tmdt_live', 'tm', 'TMĐT, Livestream & Bán hàng số', 'retail_amber', [
        ('giỏ hàng livestream bùng nổ đơn', 'livestream_cart', ['giỏ hàng', 'livestream', 'mega live'], 'LIVE'),
        ('đóng gói đơn hàng kho vận chuyên nghiệp', 'warehouse_parcel', ['đóng gói', 'kho hàng', 'ship'], ''),
        ('biểu đồ tăng trưởng doanh thu sàn', 'stock_candlestick', ['doanh số sàn', 'tăng trưởng'], ''),
        ('quét mã QR hoàn tất thanh toán nhanh', 'qr_payment', ['thanh toán online', 'chuyển khoản'], ''),
        ('xây phễu kéo khách tự nhiên về gian hàng', 'magnet_funnel', ['kéo traffic', 'phễu bán hàng'], ''),
        ('kịch bản chốt đơn trong 60 giây đầu', 'podcast_wave', ['kịch bản live', 'giọng bán hàng'], ''),
        ('phân tích tỷ lệ hoàn đơn và đánh giá', 'magnifying_glass', ['tỷ lệ hoàn', 'review 5 sao'], ''),
        ('hợp tác KOL và Affiliate mở rộng đơn', 'handshake_deal', ['affiliate', 'kol', 'koc'], ''),
        ('thiết kế gian hàng chính hãng uy tín', 'franchise_shop', ['gian hàng mall', 'uy tín'], ''),
        ('bộ quy trình chăm sóc khách sau bán', 'ai_workflow_nodes', ['chăm sóc khách', 'tin nhắn tự động'], ''),
        ('cảnh báo phí sàn và chi phí quảng cáo', 'tax_invoice', ['phí sàn', 'chi phí ads', 'lợi nhuận'], ''),
        ('lịch săn sale ngày đôi hàng tháng', 'calendar_schedule', ['flash sale', 'ngày đôi', 'lịch live'], ''),
        ('tăng tốc độ giao hàng nội thành', 'vn_motorbike_trip', ['giao hỏa tốc', 'shipper'], ''),
        ('bảo vệ thương hiệu tránh hàng giả', 'shield_security', ['chống hàng giả', 'bản quyền'], ''),
        ('chiến dịch quảng bá đa kênh viral', 'megaphone_media', ['quảng cáo', 'đa kênh', 'viral'], ''),
        ('tổng kết doanh thu vượt KPI tháng', 'trophy_crown', ['vượt kpi', 'top bán chạy'], ''),
    ]),
]

# Bổ sung 2 khái niệm mới cho mỗi lĩnh vực trong 24 lĩnh vực đầu (40 lĩnh vực × 16 khái niệm × 12 trạng thái = 7.680!)
EXTRA_CONCEPTS_BY_DOMAIN: dict[str, list[tuple[str, str, list[str], str]]] = {
    'tam_ly': [
        ('người suy tư tìm gốc vấn đề', 'person_thinking', ['tự vấn', 'nhận diện cảm xúc', 'suy ngẫm'], ''),
        ('mảnh ghép chữa lành tâm lý', 'puzzle_piece', ['ghép mảnh', 'tự thấu hiểu', 'cân bằng nội tâm'], ''),
    ],
    'tai_chinh': [
        ('quản lý thẻ tín dụng thông minh', 'credit_card', ['thẻ tín dụng', 'sao kê', 'miễn lãi', 'chi tiêu'], ''),
        ('soát kỹ hóa đơn và chi phí', 'magnifying_glass', ['kiểm toán cá nhân', 'rò rỉ tiền', 'soát chi tiêu'], ''),
    ],
    'cong_nghe': [
        ('kỹ sư làm việc cùng công cụ AI', 'person_working', ['làm việc thông minh', 'tăng tốc', 'kỹ sư'], ''),
        ('bản tin công nghệ mỗi tuần', 'newspaper_press', ['tin công nghệ', 'xu hướng AI', 'cập nhật'], ''),
    ],
    'kinh_doanh': [
        ('mở mặt bằng cửa hàng đầu tiên', 'storefront_shop', ['mở quán', 'bán lẻ', 'mặt bằng', 'kinh doanh'], ''),
        ('chìa khóa mở rộng thị phần', 'key_unlock', ['tăng trưởng', 'mở rộng', 'cơ hội kinh doanh'], ''),
    ],
    'marketing': [
        ('làm podcast thu hút khách hàng', 'podcast_mic', ['podcast', 'âm thanh', 'xây dựng tệp khách'], ''),
        ('chiến dịch gửi email chuyển đổi', 'envelope_email', ['email marketing', 'nuôi dưỡng khách', 'chốt đơn'], ''),
    ],
    'nang_suat': [
        ('lên lịch tuần gọn gàng hiệu quả', 'calendar_schedule', ['lịch tuần', 'time blocking', 'lập kế hoạch'], ''),
        ('ăn mừng hoàn thành mục tiêu', 'person_celebrating', ['hoàn thành', 'đúng hạn', 'tạo động lực'], ''),
    ],
    'suc_khoe': [
        ('lịch khám và theo dõi chỉ số', 'calendar_schedule', ['lịch khám', 'theo dõi sức khỏe', 'định kỳ'], ''),
        ('cân bằng tâm trí bằng âm nhạc', 'music_notes', ['thư giãn', 'giảm stress', 'dưỡng sinh'], ''),
    ],
    'the_thao': [
        ('chinh phục đỉnh cao thể lực', 'mountain_peak', ['leo núi', 'bứt giới hạn', 'chinh phục'], ''),
        ('ăn mừng kỷ lục cá nhân mới', 'person_celebrating', ['kỷ lục', 'chiến thắng', 'tập luyện'], ''),
    ],
    'bat_dong_san': [
        ('chìa khóa nhận bàn giao nhà', 'key_unlock', ['bàn giao nhà', 'chìa khóa', 'sở hữu nhà'], ''),
        ('soi kỹ pháp lý và quy hoạch', 'magnifying_glass', ['soi quy hoạch', 'kiểm tra sổ', 'an toàn'], ''),
    ],
    'phap_ly': [
        ('rò rỉ thông tin qua thư từ', 'envelope_email', ['chứng cứ', 'công văn', 'thông báo pháp lý'], ''),
        ('tra cứu điều luật chính xác', 'magnifying_glass', ['tra cứu luật', 'thẩm định', 'điều khoản'], ''),
    ],
    'giao_duc': [
        ('lễ tốt nghiệp mở chặng đường', 'graduation_scroll', ['tốt nghiệp', 'bằng cấp', 'chứng nhận'], ''),
        ('kết nối tri thức và thực tiễn', 'bridge_connect', ['ứng dụng', 'thực hành', 'học đi đôi hành'], ''),
    ],
    'y_te': [
        ('kính hiển vi xét nghiệm y khoa', 'microscope_lab', ['xét nghiệm', 'phòng lab', 'chẩn đoán', 'mẫu bệnh'], ''),
        ('phiếu kết quả và đơn thuốc chuẩn', 'document_stamp', ['đơn thuốc', 'kết quả khám', 'hồ sơ bệnh án'], ''),
    ],
    'ban_hang': [
        ('chốt đơn livestream tương tác cao', 'live_studio_stream', ['livestream bán', 'chốt đơn live', 'phiên live'], 'LIVE'),
        ('quét mã QR thanh toán tại quầy', 'wallet_qr', ['thanh toán qr', 'ví điện tử', 'thu ngân nhanh'], ''),
    ],
    'giao_thong': [
        ('hạ tầng trạm sạc xe điện thông minh', 'ev_charging_car', ['xe điện', 'trạm sạc', 'sạc nhanh'], ''),
        ('tuyến đường sắt metro trên cao', 'metro_train', ['metro', 'tàu điện', 'giao thông công cộng'], ''),
    ],
    'thoi_trang': [
        ('phiên live giới thiệu bộ sưu tập mới', 'live_studio_stream', ['lookbook live', 'ra mắt bộ sưu tập', 'thời trang'], ''),
        ('thư viện phong cách phối đồ kinh điển', 'bookshelf_wisdom', ['phối đồ', 'phong cách', 'thẩm mỹ'], ''),
    ],
    'truyen_thong': [
        ('hậu trường bấm máy phim tài liệu', 'clapperboard_film', ['bấm máy', 'phim tài liệu', 'sản xuất truyền hình'], ''),
        ('radar quét nhanh tin tức đa nguồn', 'radar_signal', ['quét tin', 'lắng nghe mạng xã hội', 'xu hướng báo chí'], ''),
    ],
    'du_lich': [
        ('vé máy bay săn ưu đãi sớm', 'airplane_travel', ['vé máy bay', 'chuyến bay', 'du lịch tự túc'], ''),
        ('khám phá đình chùa di sản', 'temple_heritage', ['du lịch văn hóa', 'di tích', 'tham quan'], ''),
    ],
    'am_thuc': [
        ('mở quán cà phê phong cách riêng', 'storefront_shop', ['mở quán', 'fnb', 'mặt bằng quán'], ''),
        ('hoa sen trà Việt đậm hương', 'vietnam_lotus', ['trà sen', 'đặc sản việt', 'ẩm thực'], ''),
    ],
    'gia_dinh': [
        ('đoàn viên mặc áo dài ngày lễ', 'ao_dai_culture', ['gia đình', 'tết đoàn viên', 'truyền thống'], ''),
        ('lịch sinh hoạt gắn kết cả nhà', 'calendar_schedule', ['cuối tuần', 'hẹn hò gia đình', 'kết nối'], ''),
    ],
    'khoa_hoc': [
        ('soi kính lúp khám phá cơ chế', 'magnifying_glass', ['quan sát', 'phân tích', 'nghiên cứu'], ''),
        ('ghép nối giả thuyết khoa học', 'puzzle_piece', ['mô hình', 'chứng minh', 'logic'], ''),
    ],
    'moi_truong': [
        ('bảo tồn đầm sen sinh thái xanh', 'vietnam_lotus', ['sinh thái', 'hệ sinh thái', 'nước sạch'], ''),
        ('chìa khóa năng lượng sạch mới', 'key_unlock', ['năng lượng tái tạo', 'bảo vệ môi trường'], ''),
    ],
    'an_ninh': [
        ('khóa bảo mật hai lớp tài khoản', 'key_unlock', ['bảo mật hai lớp', 'mật khẩu mạnh', 'khóa tài khoản'], ''),
        ('phát hiện thư giả mạo lừa đảo', 'envelope_email', ['phishing', 'email giả', 'cảnh giác'], ''),
    ],
    'nhan_su': [
        ('lễ trao chứng nhận đào tạo nội bộ', 'graduation_scroll', ['chứng nhận', 'đào tạo', 'phát triển nhân sự'], ''),
        ('chìa khóa giữ chân nhân tài', 'key_unlock', ['giữ người tài', 'phúc lợi', 'văn hóa'], ''),
    ],
    'sang_tao': [
        ('phòng thu podcast chất lượng cao', 'podcast_mic', ['thu âm', 'lồng tiếng', 'giọng đọc'], ''),
        ('playlist âm nhạc khơi cảm hứng', 'music_notes', ['giai điệu', 'nhạc nền', 'cảm hứng'], ''),
    ],
}

# 16 biến thể sắc thái ngữ nghĩa phủ kín 16 trạng thái (40 lĩnh vực × 16 khái niệm × 16 = 10.240 thành phần!)
VARIANTS = [
    ('', 'default', []),
    ('tăng trưởng', 'rise', ['tăng', 'tốt hơn', 'hiệu quả', 'bứt phá']),
    ('cảnh báo', 'alert', ['sai lầm', 'bẫy', 'nguy cơ', 'rủi ro', 'lưu ý']),
    ('quy trình', 'spark', ['cách làm', 'giải pháp', 'bí quyết', 'chuẩn']),
    ('suy giảm', 'drop', ['giảm', 'tụt dốc', 'thua lỗ', 'kém hiệu quả']),
    ('vòng lặp', 'loop', ['lặp lại', 'thói quen', 'chu kỳ', 'mắc kẹt']),
    ('rào cản', 'lock', ['khóa chặt', 'bị chặn', 'khó khăn', 'bế tắc']),
    ('đúng lúc', 'timer', ['thời điểm', 'hẹn giờ', 'kịp thời', 'nhịp độ']),
    ('so sánh', 'split', ['khác biệt', 'đối chiếu', 'lựa chọn', 'hai mặt']),
    ('bảo vệ', 'shield', ['an toàn', 'che chở', 'phòng ngừa', 'bền vững']),
    ('hao hụt', 'drain', ['cạn kiệt', 'rò rỉ', 'kiệt sức', 'thất thoát']),
    ('trọng tâm', 'target', ['cốt lõi', 'ưu tiên', 'mấu chốt', 'đích đến']),
    ('giấy cắt 2.5D', 'paper_cut', ['giấy cắt', 'sticker', 'nổi bật', 'hoạt hình']),
    ('hội thoại', 'speech', ['thoại', 'nhắn nhủ', 'chia sẻ', 'trò chuyện']),
    ('đỉnh cao', 'crown', ['dẫn đầu', 'xuất sắc', 'vượt trội', 'tinh hoa']),
    ('chứng thực', 'stamp', ['xác nhận', 'chuẩn mực', 'chính thức', 'uy tín']),
]


def build_items() -> tuple[list[dict], list[dict]]:
    items: list[dict] = []
    domains_meta: list[dict] = []
    seen_ids: set[str] = set()

    for dom_idx, (dom_id, prefix, dom_label, palette, base_concepts) in enumerate(DOMAINS):
        concepts = list(base_concepts) + list(EXTRA_CONCEPTS_BY_DOMAIN.get(dom_id, []))
        domains_meta.append({'id': dom_id, 'label': dom_label, 'palette': palette, 'count': 0})
        for c_idx, (cname, motif, kws, badge) in enumerate(concepts):
            base_slug = _slug(cname)
            for v_idx, (v_label, v_state, v_kws) in enumerate(VARIANTS):
                st = v_state

                cid = f'{prefix}_{base_slug}' if v_idx == 0 else f'{prefix}_{base_slug}_{_slug(v_label)}'
                if cid in seen_ids:
                    cid = f'{cid}_{c_idx}_{v_idx}'
                seen_ids.add(cid)

                cap_name = (cname[0].upper() + cname[1:]) if cname else cname
                disp_name = cap_name if not v_label else f'{cap_name} · {v_label[0].upper() + v_label[1:]}'
                merged_kws = list(dict.fromkeys([cname, *kws, *v_kws]))
                items.append({
                    'id': cid,
                    'name': disp_name,
                    'domain': dom_id,
                    'domain_label': dom_label,
                    'palette': palette,
                    'motif': motif,
                    'state': st,
                    'badge': badge if v_idx in (0, 3) else '',
                    'keywords': merged_kws,
                })
                domains_meta[-1]['count'] += 1

    return items, domains_meta


def write_outputs(items: list[dict], domains_meta: list[dict]) -> None:
    os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
    dom_idx_map = {d['id']: i for i, d in enumerate(domains_meta)}
    motif_list = list(SC.MOTIF_DRAWERS.keys())
    motif_idx_map = {m: i for i, m in enumerate(motif_list)}
    state_list = list(SC.STATE_NAMES)
    state_idx_map = {s: i for i, s in enumerate(state_list)}

    compact_rows = [
        [
            it['id'],
            it['name'],
            dom_idx_map[it['domain']],
            motif_idx_map[it['motif']],
            state_idx_map[it['state']],
            it['badge'],
            '|'.join(it['keywords'][:6]),
        ]
        for it in items
    ]
    payload = {
        'v': 2,
        'total': len(items),
        'domains': domains_meta,
        'motifs': motif_list,
        'states': state_list,
        'items': compact_rows,
    }
    with open(JSON_OUT, 'w', encoding='utf-8') as fh:
        json.dump(payload, fh, ensure_ascii=False, separators=(',', ':'))

    # Ultra-lightweight stats module (imported by Dashboard / Studio / promptBuilder without loading 5,000+ rows)
    os.makedirs(os.path.dirname(STATS_OUT), exist_ok=True)
    stats_lines = [
        f"  {{ id: '{d['id']}', label: {json.dumps(d['label'], ensure_ascii=False)}, palette: '{d['palette']}', count: {d['count']} }},"
        for d in domains_meta
    ]
    stats_src = (
        '// AUTO-GENERATED by scripts/build_components.py — DO NOT EDIT MANUALLY.\n'
        'export interface ComponentDomainMeta {\n'
        '  id: string;\n'
        '  label: string;\n'
        '  palette: string;\n'
        '  count: number;\n'
        '}\n\n'
        f'export const TOTAL_COMPONENTS = {len(items)};\n'
        f'export const TOTAL_DOMAINS = {len(domains_meta)};\n'
        f'export const TOTAL_MOTIFS = {len(motif_list)};\n'
        f'export const TOTAL_PALETTES = {len(SC.PALETTES)};\n\n'
        'export const COMPONENT_DOMAINS: ComponentDomainMeta[] = [\n'
        + '\n'.join(stats_lines)
        + '\n];\n'
    )
    with open(STATS_OUT, 'w', encoding='utf-8') as fh:
        fh.write(stats_src)

    # Compact lazy-chunked TypeScript catalog: numeric domain/state indices save ~40% bundle size
    os.makedirs(os.path.dirname(TS_OUT), exist_ok=True)
    item_lines = [
        f"[{json.dumps(it['id'])},{json.dumps(it['name'], ensure_ascii=False)},{dom_idx_map[it['domain']]},{state_idx_map[it['state']]},{json.dumps(it['badge'], ensure_ascii=False)},{json.dumps(', '.join(it['keywords'][:4]), ensure_ascii=False)}],"
        for it in items
    ]
    ts_src = (
        '// AUTO-GENERATED by scripts/build_components.py — DO NOT EDIT MANUALLY.\n'
        "import { COMPONENT_DOMAINS, ComponentDomainMeta } from './componentStats';\n"
        'export { COMPONENT_DOMAINS };\n'
        'export type { ComponentDomainMeta };\n\n'
        'export interface SketchComponentItem {\n'
        '  id: string;\n'
        '  name: string;\n'
        '  domain: string;\n'
        '  domainLabel: string;\n'
        '  palette: string;\n'
        '  state: string;\n'
        '  badge: string;\n'
        '  keywords: string;\n'
        '}\n\n'
        f'const _STATES = {json.dumps(state_list)};\n'
        '// [id, name, domainIdx, stateIdx, badge, keywords]\n'
        'const _RAW: [string, string, number, number, string, string][] = [\n'
        + '\n'.join(item_lines)
        + '\n];\n\n'
        'export const SKETCH_COMPONENTS: SketchComponentItem[] = _RAW.map(([id, name, di, si, badge, keywords]) => {\n'
        '  const dm = COMPONENT_DOMAINS[di];\n'
        "  return { id, name, domain: dm.id, domainLabel: dm.label, palette: dm.palette, state: _STATES[si] || 'default', badge, keywords };\n"
        '});\n'
    )
    with open(TS_OUT, 'w', encoding='utf-8') as fh:
        fh.write(ts_src)


def check_catalog(items: list[dict], domains_meta: list[dict]) -> None:
    assert len(items) >= 12000, f'Expected >=12000 components, got {len(items)}'
    assert len(domains_meta) == 48, f'Expected 48 domains, got {len(domains_meta)}'
    assert len(SC.MOTIF_DRAWERS) >= 88, f'Expected >=88 motifs, got {len(SC.MOTIF_DRAWERS)}'
    assert len(SC.PALETTES) >= 24, f'Expected >=24 palettes, got {len(SC.PALETTES)}'
    ids = [it['id'] for it in items]
    assert len(ids) == len(set(ids)), 'Duplicate component IDs found!'
    names = [it['name'] for it in items]
    assert len(names) == len(set(names)), 'Duplicate component names found!'
    used_motifs = set()
    for it in items:
        assert it['motif'] in SC.MOTIF_DRAWERS, f"Unknown motif: {it['motif']}"
        used_motifs.add(it['motif'])
        assert it['state'] in SC.STATE_NAMES, f"Unknown state: {it['state']}"
        assert it['palette'] in SC.PALETTES, f"Unknown palette: {it['palette']}"
        assert not CJK_RE.search(it['name']), f"CJK char in component {it['id']}"
    assert len(used_motifs) == len(SC.MOTIF_DRAWERS), f'Unused motifs: {set(SC.MOTIF_DRAWERS) - used_motifs}'
    assert os.path.isfile(JSON_OUT) and os.path.isfile(TS_OUT) and os.path.isfile(STATS_OUT), 'Missing generated catalog files'
    sz_json = os.path.getsize(JSON_OUT)
    assert sz_json < 3_500_000, f'JSON catalog too large: {sz_json:,} bytes'
    disk_json = json.load(open(JSON_OUT, encoding='utf-8'))
    assert disk_json.get('v') == 2 and disk_json.get('total') == len(items), f"JSON out of sync: {disk_json.get('total')} vs {len(items)}"
    disk_ids = [x[0] for x in disk_json.get('items', [])]
    assert disk_ids == ids, 'JSON items out of sync with build_components.py'
    ts_txt = open(TS_OUT, encoding='utf-8').read()
    assert not CJK_RE.search(ts_txt), 'CJK char found in componentCatalog.ts'
    assert len(ts_txt.splitlines()) >= len(items), 'TS catalog looks truncated'
    print(f'[build_components] OK: {len(items)} components across {len(domains_meta)} domains, {len(used_motifs)} motifs, {len(SC.PALETTES)} palettes verified & in sync (0 CJK, 0 duplicates).')


def main() -> None:
    items, domains_meta = build_items()
    if '--check' in sys.argv:
        check_catalog(items, domains_meta)
        return
    write_outputs(items, domains_meta)
    check_catalog(items, domains_meta)
    print(f'Wrote {JSON_OUT} ({os.path.getsize(JSON_OUT):,} bytes)')
    print(f'Wrote {STATS_OUT} ({os.path.getsize(STATS_OUT):,} bytes)')
    print(f'Wrote {TS_OUT} ({os.path.getsize(TS_OUT):,} bytes)')


if __name__ == '__main__':
    main()
