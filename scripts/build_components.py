# -*- coding: utf-8 -*-
"""Sinh kho 1.300+ thành phần minh họa vẽ tay phủ 24 lĩnh vực đời sống & thương mại.

Chạy:
  python scripts/build_components.py          # tạo engine/component_catalog.json + web/src/data/componentCatalog.ts
  python scripts/build_components.py --check  # kiểm tra đồng bộ, >=1200 mục, 24 lĩnh vực, 0 CJK, 0 trùng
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
]

# 4 biến thể ngữ nghĩa tự nhiên cho mỗi khái niệm (24 × 14 × 4 = 1.344 thành phần độc lập!)
VARIANTS = [
    ('', 'default', []),
    ('tăng trưởng', 'rise', ['tăng', 'tốt hơn', 'hiệu quả', 'bứt phá']),
    ('cảnh báo', 'alert', ['sai lầm', 'bẫy', 'nguy cơ', 'rủi ro', 'lưu ý']),
    ('quy trình', 'spark', ['cách làm', 'giải pháp', 'bí quyết', 'chuẩn']),
]

# Thêm 16 thành phần "đinh" bổ sung có từ khóa đặc thù cực nét cho các kịch bản phổ biến
# (tổng: 1.344 + 0 = 1.344; biến thể có thể chọn state khác nhau cho tự nhiên hơn)
STATE_ROTATION = {
    'default': ('default', 'spark', 'rise', 'target'),
    'alert': ('alert', 'drop', 'lock', 'drain'),
    'loop': ('loop', 'split', 'timer', 'shield'),
}


def build_items() -> tuple[list[dict], list[dict]]:
    items: list[dict] = []
    domains_meta: list[dict] = []
    seen_ids: set[str] = set()

    for dom_idx, (dom_id, prefix, dom_label, palette, concepts) in enumerate(DOMAINS):
        domains_meta.append({'id': dom_id, 'label': dom_label, 'palette': palette, 'count': 0})
        for c_idx, (cname, motif, kws, badge) in enumerate(concepts):
            base_slug = _slug(cname)
            for v_idx, (v_label, v_state, v_kws) in enumerate(VARIANTS):
                # Xoay nhẹ trạng thái để kho hình đa dạng thị giác tối đa
                if v_idx == 0:
                    st = v_state if (c_idx % 4 != 3) else 'target'
                elif v_idx == 1:
                    st = 'rise' if (c_idx % 3 != 1) else 'spark'
                elif v_idx == 2:
                    st = ('alert', 'drop', 'lock', 'drain')[(c_idx + dom_idx) % 4]
                else:
                    st = ('spark', 'timer', 'loop', 'shield')[(c_idx + dom_idx) % 4]

                cid = f'{prefix}_{base_slug}' if v_idx == 0 else f'{prefix}_{base_slug}_{_slug(v_label)}'
                # Đảm bảo duy nhất tuyệt đối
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
    with open(JSON_OUT, 'w', encoding='utf-8') as fh:
        json.dump({'version': 1, 'total': len(items), 'domains': domains_meta, 'items': items}, fh, ensure_ascii=False, indent=1)

    # Compact TypeScript catalog so web bundle stays lightweight & fast
    os.makedirs(os.path.dirname(TS_OUT), exist_ok=True)
    dom_lines = [
        f"  {{ id: '{d['id']}', label: {json.dumps(d['label'], ensure_ascii=False)}, palette: '{d['palette']}', count: {d['count']} }},"
        for d in domains_meta
    ]
    # Tuple: [id, name, domain, state, badge, keywords_joined]
    item_lines = [
        f"  [{json.dumps(it['id'])}, {json.dumps(it['name'], ensure_ascii=False)}, '{it['domain']}', '{it['state']}', {json.dumps(it['badge'], ensure_ascii=False)}, {json.dumps(', '.join(it['keywords'][:5]), ensure_ascii=False)}],"
        for it in items
    ]
    ts_src = (
        '// AUTO-GENERATED by scripts/build_components.py — DO NOT EDIT MANUALLY.\n'
        'export interface ComponentDomainMeta {\n'
        '  id: string;\n'
        '  label: string;\n'
        '  palette: string;\n'
        '  count: number;\n'
        '}\n\n'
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
        'export const COMPONENT_DOMAINS: ComponentDomainMeta[] = [\n'
        + '\n'.join(dom_lines)
        + '\n];\n\n'
        'const _DOM_MAP = new Map(COMPONENT_DOMAINS.map((d) => [d.id, d]));\n\n'
        '// [id, name, domain, state, badge, keywords]\n'
        'const _RAW_ITEMS: [string, string, string, string, string, string][] = [\n'
        + '\n'.join(item_lines)
        + '\n];\n\n'
        'export const SKETCH_COMPONENTS: SketchComponentItem[] = _RAW_ITEMS.map(([id, name, domain, state, badge, keywords]) => {\n'
        '  const dm = _DOM_MAP.get(domain);\n'
        '  return { id, name, domain, domainLabel: dm?.label || domain, palette: dm?.palette || \'tech\', state, badge, keywords };\n'
        '});\n'
    )
    with open(TS_OUT, 'w', encoding='utf-8') as fh:
        fh.write(ts_src)


def check_catalog(items: list[dict], domains_meta: list[dict]) -> None:
    assert len(items) >= 1200, f'Expected >=1200 components, got {len(items)}'
    assert len(domains_meta) == 24, f'Expected 24 domains, got {len(domains_meta)}'
    ids = [it['id'] for it in items]
    assert len(ids) == len(set(ids)), 'Duplicate component IDs found!'
    for it in items:
        assert it['motif'] in SC.MOTIF_DRAWERS, f"Unknown motif: {it['motif']}"
        assert it['state'] in SC.STATE_NAMES, f"Unknown state: {it['state']}"
        assert it['palette'] in SC.PALETTES, f"Unknown palette: {it['palette']}"
        blob = json.dumps(it, ensure_ascii=False)
        assert not CJK_RE.search(blob), f"CJK char in component {it['id']}"
    assert os.path.isfile(JSON_OUT) and os.path.isfile(TS_OUT), 'Missing generated catalog files'
    disk_json = json.load(open(JSON_OUT, encoding='utf-8'))
    assert disk_json.get('total') == len(items), f"JSON out of sync: {disk_json.get('total')} vs {len(items)}"
    disk_ids = [x['id'] for x in disk_json.get('items', [])]
    assert disk_ids == ids, 'JSON items out of sync with build_components.py'
    ts_txt = open(TS_OUT, encoding='utf-8').read()
    assert not CJK_RE.search(ts_txt), 'CJK char found in componentCatalog.ts'
    assert len(ts_txt.splitlines()) >= len(items), 'TS catalog looks truncated'
    print(f'[build_components] OK: {len(items)} components across {len(domains_meta)} domains verified & in sync (0 CJK, 0 duplicates).')


def main() -> None:
    items, domains_meta = build_items()
    if '--check' in sys.argv:
        check_catalog(items, domains_meta)
        return
    write_outputs(items, domains_meta)
    check_catalog(items, domains_meta)
    print(f'Wrote {JSON_OUT} ({os.path.getsize(JSON_OUT):,} bytes)')
    print(f'Wrote {TS_OUT} ({os.path.getsize(TS_OUT):,} bytes)')


if __name__ == '__main__':
    main()
