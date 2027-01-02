# -*- coding: utf-8 -*-
"""Build complete 124-shot ShotCraft catalog (JSON for Python engine + TypeScript for Web Studio)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_JSON = ROOT / "engine" / "shotcraft_catalog.json"
OUT_TS = ROOT / "web" / "src" / "data" / "shotcraftCatalog.ts"

CATEGORIES = [
    {"id": "opening", "label": "Mở Màn (Opening)", "short": "Mở Màn", "archetype": "opening_hero", "transition": "iris_circle", "color": "gold"},
    {"id": "camera", "label": "Góc Máy 3D (Camera)", "short": "Góc Máy 3D", "archetype": "camera_3d_stage", "transition": "whip_pan", "color": "blue"},
    {"id": "ui_entrance", "label": "Xuất Hiện Thẻ UI", "short": "Thẻ UI", "archetype": "ui_card_deck", "transition": "card_flip", "color": "cyan"},
    {"id": "interaction", "label": "Tương Tác Trực Tiếp", "short": "Tương Tác", "archetype": "interaction_live", "transition": "mask_wipe", "color": "geekblue"},
    {"id": "data", "label": "Số Liệu & Biểu Đồ", "short": "Số Liệu", "archetype": "data_metrics", "transition": "mask_wipe", "color": "green"},
    {"id": "typography", "label": "Chữ Động (Typography)", "short": "Chữ Động", "archetype": "kinetic_typo", "transition": "flash_cut", "color": "magenta"},
    {"id": "rhythm", "label": "Nhịp Cắt & Lưới Cảnh", "short": "Nhịp Cắt", "archetype": "rhythm_grid", "transition": "whip_pan", "color": "orange"},
    {"id": "effects", "label": "Hiệu Ứng & Ánh Sáng", "short": "Hiệu Ứng", "archetype": "fx_hud_stage", "transition": "flash_cut", "color": "purple"},
    {"id": "transition", "label": "Chuyển Cảnh (Transition)", "short": "Chuyển Cảnh", "archetype": "dialogue_chat", "transition": "card_flip", "color": "volcano"},
    {"id": "outro", "label": "Kết Màn & CTA (Outro)", "short": "Kết Màn", "archetype": "outro_lockup", "transition": "iris_circle", "color": "lime"},
]

# Exact 124 shot recipe slugs grouped across all 10 categories (10+10+23+11+5+22+8+15+14+6 = 124)
SHOT_SLUGS_BY_CAT: dict[str, list[str]] = {
    "opening": [
        "crane-rise-reveal",
        "dataviz-landscape-open",
        "fracture",
        "icon-field-colorize",
        "letterspace-materialize",
        "magician-card-flourish",
        "orbit-ring-title-open",
        "spotlight-hero-card",
        "stroke-segment-build",
        "text-as-mask",
    ],
    "camera": [
        "basic-3d-scene",
        "crash-zoom-punch",
        "cursor-flyover",
        "depth-layer-moves",
        "graze-face-tour",
        "overhead-camera-moves",
        "space-camera-moves",
        "steep-tilt-glide",
        "tension-camera-moves",
        "terminal-3d",
    ],
    "ui_entrance": [
        "avatar-bracket-carousel",
        "bezier-source-converge-merge",
        "card-stack",
        "carousel-3d",
        "clipcard-looping",
        "cloner-depth-echo",
        "deck-deal-flyin",
        "doc-park-left-pill-deal",
        "document-typewriter-reveal",
        "draw-svg-trace",
        "element-body-moves",
        "integration-hub-map",
        "list-reveal",
        "list-stack-press",
        "neon-frame-forerun",
        "neon-frame-orbit-drop",
        "page-waterfall-wall",
        "product-card-progressive-assemble",
        "radial-wave",
        "research-card-stack-scroll",
        "row-embed",
        "value-stagger-gradient",
        "wall-reveal-moves",
    ],
    "interaction": [
        "autolayout-gap-dial",
        "canvas-materialize-moves",
        "chip-grid-single-select-blackout",
        "collab-cursor-moves",
        "glass-pill-dictation-typing",
        "hashtag-to-pill-materialize",
        "picker-carousel-feature-cycle",
        "segmented-thumb-hero",
        "theme-switch-moves",
        "type-and-filter",
        "voice-waveform-live",
    ],
    "data": [
        "before-after-slider-scrub",
        "chart-live-moves",
        "gauge-readout-moves",
        "scroll-brake-moves",
        "timeline-travel",
    ],
    "typography": [
        "blur-slide",
        "brace-expand",
        "brand-ink-open",
        "countdown-arc-scatter",
        "flying-words",
        "glitch-cycle",
        "gradient-word-sweep",
        "lead-word-zoom-assemble",
        "marker-underline-title",
        "outline-word-fill",
        "paper-title-card",
        "pill-chip-slot-cycle-handled",
        "pill-slot-cycle",
        "text-column-converge",
        "title-demote-to-label",
        "type-assembly-moves",
        "type-entrance-moves",
        "type-rhythm-sync",
        "typewriter-moves",
        "vertical-word-roll-blur-cycle",
        "word-relay-filmstrip",
        "word-relay-geometry",
    ],
    "rhythm": [
        "beat-cut-moves",
        "beat-step-list-theme-cycle",
        "panel-grid-moves",
        "quad-split-parallel-scenes",
        "rhythm-interrupt-moves",
        "sakuga-timing-shift",
        "speed-ramp-freeze",
        "trailer-grammar-moves",
    ],
    "effects": [
        "assemble-then-type-flyin",
        "aurora-bloom-bg-flip",
        "brand-frame-snap",
        "fui-hud-moves",
        "glow-flyline-moves",
        "icon-performance-moves",
        "impact-feedback",
        "light-play-moves",
        "radial-ripple-phone-chips",
        "riso-print-hits",
        "scan-bracket-sweep",
        "scanline-annotate-focus",
        "scanline-assemble-flyin",
        "slam-entrance-moves",
        "spotlight-sweep-moves",
    ],
    "transition": [
        "bottom-push-stack-wipe",
        "card-flip-reveal",
        "card-flock-tumble",
        "circle-match-iris",
        "gradient-transition",
        "line-carry-transition",
        "mosaic-reframe",
        "page-turn-transitions",
        "print-texture-transitions",
        "shot-transitions",
        "tear-streak-transitions",
        "transition-hidden-cut",
        "transition-travel",
        "white-flash-logo-simplify-cut",
        "wipe-transitions",
    ],
    "outro": [
        "grain-dissolve",
        "logo-shrink-wordmark-lockup",
        "neon-triple-marquee",
        "outro-group-photo-launch",
        "ui-strip-away-outro",
        "ui-to-brand-morph",
    ],
}

#Vietnamese friendly titles for high-impact flagship shots (remaining auto-localized cleanly)
VI_TITLES: dict[str, tuple[str, str]] = {
    "crane-rise-reveal": ("Nâng máy mở cảnh", "Hạ khung rồi nâng dần hé lộ giao diện/sản phẩm chính"),
    "dataviz-landscape-open": ("Địa hình số liệu mở màn", "Biểu đồ đường chân trời nổi 3D cùng tiêu đề"),
    "fracture": ("Vỡ mảnh ghép cảnh", "Tiêu đề tách mảnh sắc nét rồi khóa lại trung tâm"),
    "icon-field-colorize": ("Lưới biểu tượng nhuộm màu", "Hàng loạt icon đơn sắc sáng bừng theo làn sóng"),
    "letterspace-materialize": ("Chữ giãn khoảng hiện hình", "Ký tự thu gọn spacing kèm mờ chuyển nét"),
    "magician-card-flourish": ("Xòe bài trình diễn thẻ", "Quạt thẻ 3D xoay mở như ảo thuật gia"),
    "orbit-ring-title-open": ("Vòng quỹ đạo tiêu đề", "Vòng sáng xoay quanh cụm chữ chủ đề"),
    "spotlight-hero-card": ("Đèn rọi thẻ chủ chốt", "Chùm sáng quét qua thẻ hero nổi bật"),
    "stroke-segment-build": ("Vẽ nét khung kỹ thuật", "Viền SVG chạy khép kín trước khi đổ nội dung"),
    "text-as-mask": ("Chữ làm mặt nạ", "Nền động ánh sáng tràn qua bên trong chữ lớn"),
    "basic-3d-scene": ("Sân khấu 3D nghiêng", "Mặt phẳng phối cảnh 3D xoay mượt quanh trục Y"),
    "crash-zoom-punch": ("Zoom giật tạo điểm nhấn", "Phóng cực nhanh vào chi tiết trọng tâm kèm rung nhẹ"),
    "cursor-flyover": ("Bay theo con trỏ", "Con trỏ điều hướng lướt qua các nút chức năng"),
    "depth-layer-moves": ("Đa tầng thị sai", "Tách 3 lớp tiền-trung-hậu tạo chiều sâu điện ảnh"),
    "graze-face-tour": ("Lướt sát bề mặt thẻ", "Máy quay nghiêng thấp đi dọc qua các khối UI"),
    "overhead-camera-moves": ("Góc nhìn từ trên cao", "Bố cục phẳng top-down xoay góc gọn gàng"),
    "space-camera-moves": ("Trôi không gian 3D", "Chuyển động chậm trôi qua các thẻ lơ lửng"),
    "steep-tilt-glide": ("Nghiêng dốc trượt mượt", "Khung giao diện nghiêng mạnh rồi lướt vào tâm"),
    "tension-camera-moves": ("Góc máy kịch tính", "Đẩy sát chậm tạo hồi hộp trước điểm cao trào"),
    "terminal-3d": ("Cửa sổ lệnh 3D", "Khung terminal gõ lệnh nổi trong không gian"),
    "card-stack": ("Xếp chồng thẻ nổi", "Các thẻ lần lượt xếp chồng có bóng đổ sâu"),
    "carousel-3d": ("Vòng xoay 3D", "Băng chuyền tính năng xoay tròn 3 chiều"),
    "deck-deal-flyin": ("Chia bài bay vào khung", "Các thẻ bay theo đường cong như chia bài"),
    "list-reveal": ("Hé lộ danh sách mượt", "Từng dòng thông tin trượt lên theo nhịp beat"),
    "row-embed": ("Chèn dòng dữ liệu", "Dòng thông tin mới tách khoảng và cài khít vào bảng"),
    "product-card-progressive-assemble": ("Lắp ráp thẻ sản phẩm", "Khung, ảnh, giá, nút bấm ráp theo từng nhịp"),
    "page-waterfall-wall": ("Thác trang giao diện", "Tường màn hình cuộn ngược chiều giàu năng lượng"),
    "integration-hub-map": ("Sơ đồ kết nối trung tâm", "Đường nối bézier hội tụ về lõi hệ thống"),
    "voice-waveform-live": ("Sóng âm phản hồi thật", "Cột sóng âm nhảy theo biên độ giọng đọc"),
    "glass-pill-dictation-typing": ("Gõ chữ kính mờ", "Viên thuốc glassmorphism hiển thị gõ chữ trực tiếp"),
    "theme-switch-moves": ("Đổi giao diện Sáng / Tối", "Quét chéo lật nhanh giữa 2 tông màu"),
    "chip-grid-single-select-blackout": ("Chọn nổi bật giữa lưới", "Làm tối toàn lưới, giữ sáng duy nhất lựa chọn"),
    "before-after-slider-scrub": ("So sánh Trước ↔ Sau", "Thanh gạt quét đối chiếu hai trạng thái trực quan"),
    "chart-live-moves": ("Biểu đồ tăng trưởng sống", "Cột và đường đồ thị vẽ trực tiếp theo nhịp"),
    "gauge-readout-moves": ("Đồng hồ đo chỉ số", "Vòng cung tiến độ chạy mượt kèm đếm số"),
    "timeline-travel": ("Du hành mốc thời gian", "Trục thời gian cuộn qua từng cột mốc chính"),
    "scroll-brake-moves": ("Phanh gấp giữa luồng cuộn", "Cuộn nhanh rồi dừng khựng đúng thông số quan trọng"),
    "marker-underline-title": ("Gạch chân bút dạ quang", "Tiêu đề lớn kèm nét gạch nhấn vẽ tay"),
    "glitch-cycle": ("Chớp nhiễu đổi chữ", "Hiệu ứng glitch ngắn chuyển giữa các từ khóa"),
    "outline-word-fill": ("Chữ viền đổ mực", "Từ khóa viền rỗng được đổ đầy màu nhấn"),
    "word-relay-filmstrip": ("Băng chữ phim liên hoàn", "Cuộn phim ngang nối tiếp từng cụm chữ ngắn"),
    "paper-title-card": ("Thẻ tiêu đề giấy in", "Phong cách tạp chí tối giản trên nền giấy ấm"),
    "quad-split-parallel-scenes": ("Chia 4 khung song song", "4 ô nội dung chạy đồng thời đúng nhịp beat"),
    "beat-cut-moves": ("Cắt giật theo nhịp nhạc", "Chuyển bố cục đúng đỉnh sóng âm thanh"),
    "speed-ramp-freeze": ("Tăng tốc rồi đóng băng", "Nhấn khoảnh khắc quyết định bằng freeze-frame"),
    "trailer-grammar-moves": ("Nhịp dựng trailer điện ảnh", "Xen kẽ đại cảnh, chữ lớn và cắt nhanh"),
    "fui-hud-moves": ("Khung quét kỹ thuật HUD", "Đường ngắm, góc ngoặc và thông số công nghệ"),
    "aurora-bloom-bg-flip": ("Bừng sáng cực quang", "Quầng sáng loang rộng rồi đổi nền tương phản"),
    "impact-feedback": ("Phản hồi va chạm lực", "Rung nhẹ vi mô và tia sáng tỏa điểm nhấn"),
    "scanline-annotate-focus": ("Quét dòng & chú thích", "Tia sáng quét tới mục cần chú ý kèm nhãn"),
    "card-flip-reveal": ("Lật thẻ 3D mở cảnh", "Mặt thẻ xoay 180° sang cảnh mới liền mạch"),
    "circle-match-iris": ("Thu phóng vòng tròn Iris", "Cắt cảnh theo mặt nạ tròn đồng tâm"),
    "white-flash-logo-simplify-cut": ("Chớp sáng thu gọn logo", "Flash trắng chuyển mượt vào dấu ấn thương hiệu"),
    "logo-shrink-wordmark-lockup": ("Logo thu nhỏ khóa chữ", "Biểu tượng ghép chuẩn cùng tên thương hiệu"),
    "neon-triple-marquee": ("3 băng chữ chạy kết màn", "Dòng marquee ngược chiều phủ nền tạo khí thế"),
    "ui-to-brand-morph": ("Biến hình UI thành Logo", "Khối giao diện co gọn hóa thành biểu trưng kết thúc"),
    "ui-strip-away-outro": ("Tách lớp kết thúc", "Bỏ dần các chi tiết phụ chỉ giữ lời kêu gọi CTA"),
    "grain-dissolve": ("Tan mịn hạt điện ảnh", "Chuyển tối nhẹ nhàng bằng hạt phim tinh tế"),
    "outro-group-photo-launch": ("Hội tụ thẻ ảnh kết màn", "Các thẻ cảnh quay gom về khung hình chốt hạ"),
}

SPECIAL_ARCHETYPES: dict[str, str] = {
    "before-after-slider-scrub": "before_after",
    "gauge-readout-moves": "gauge_ring",
    "timeline-travel": "timeline_track",
    "terminal-3d": "terminal_code",
}

BACKGROUNDS = [
    {"id": "grid_drift", "label": "Lưới chuyển động (Grid Drift)"},
    {"id": "aurora_mesh", "label": "Cực quang loang (Aurora Mesh)"},
    {"id": "dot_matrix", "label": "Ma trận chấm (Dot Matrix)"},
    {"id": "radial_spotlight", "label": "Đèn rọi tâm (Spotlight)"},
    {"id": "diagonal_stripes", "label": "Sọc chéo mảnh (Diagonal)"},
    {"id": "floating_orbs", "label": "Quả cầu ánh sáng (Orbs)"},
    {"id": "blueprint_cad", "label": "Bản vẽ kỹ thuật (Blueprint)"},
    {"id": "halftone_riso", "label": "Chấm in báo chí (Halftone)"},
    {"id": "cinema_vignette", "label": "Viền tối điện ảnh (Vignette)"},
    {"id": "clean_studio", "label": "Nền phẳng tối giản (Clean)"},
]

MOTIONS = [
    {"id": "spring_punch", "label": "Bật lò xo dứt khoát (Spring)"},
    {"id": "smooth_glide", "label": "Trượt mượt (Smooth Glide)"},
    {"id": "tilt_3d_left", "label": "Nghiêng 3D trái (Tilt Left)"},
    {"id": "tilt_3d_right", "label": "Nghiêng 3D phải (Tilt Right)"},
    {"id": "zoom_push", "label": "Đẩy máy tiến (Zoom Push)"},
    {"id": "zoom_pull", "label": "Kéo máy lùi (Zoom Pull)"},
    {"id": "orbit_float", "label": "Lơ lửng quỹ đạo (Orbit Float)"},
    {"id": "snap_elastic", "label": "Khóa nhịp đàn hồi (Snap)"},
    {"id": "ken_burns", "label": "Phóng chậm điện ảnh (Ken Burns)"},
    {"id": "steady_editorial", "label": "Vững chắc tạp chí (Editorial)"},
]

THEME_PRESETS = [
    {
        "id": "ink_press_cream",
        "label": "Giấy Kem Báo Chí (Ink Press)",
        "bg": "#F2EEE6",
        "bg2": "#E9E3D7",
        "surface": "#FAF8F3",
        "fg": "#141311",
        "muted": "#625E56",
        "accent": "#C87D20",
        "accent2": "#1F6F5B",
        "border": "#D8D0C1",
        "light": True,
    },
    {
        "id": "midnight_saas",
        "label": "Đêm Studio (Ink Amber Dark)",
        "bg": "#121210",
        "bg2": "#191815",
        "surface": "#1E1D19",
        "fg": "#F4F1EA",
        "muted": "#A39E93",
        "accent": "#D3923C",
        "accent2": "#38BDF8",
        "border": "#34322C",
        "light": False,
    },
    {
        "id": "cyber_hud",
        "label": "Tương Lai HUD (Cyber Neon)",
        "bg": "#070B12",
        "bg2": "#0E1726",
        "surface": "#0F1B2D",
        "fg": "#ECFEFF",
        "muted": "#7DD3FC",
        "accent": "#06B6D4",
        "accent2": "#A855F7",
        "border": "#164E63",
        "light": False,
    },
    {
        "id": "porcelain_apple",
        "label": "Sứ Trắng Tối Giản (Porcelain)",
        "bg": "#F8FAFC",
        "bg2": "#EEF2F7",
        "surface": "#FFFFFF",
        "fg": "#0F172A",
        "muted": "#64748B",
        "accent": "#2563EB",
        "accent2": "#10B981",
        "border": "#E2E8F0",
        "light": True,
    },
    {
        "id": "emerald_finance",
        "label": "Tài Chính Tăng Trưởng (Emerald)",
        "bg": "#071412",
        "bg2": "#0C211D",
        "surface": "#102A25",
        "fg": "#F0FDF4",
        "muted": "#86EFAC",
        "accent": "#10B981",
        "accent2": "#FBBF24",
        "border": "#1D463E",
        "light": False,
    },
    {
        "id": "editorial_paper",
        "label": "Tạp Chí Đỏ Đen (Editorial)",
        "bg": "#141416",
        "bg2": "#1E1E22",
        "surface": "#1F1F24",
        "fg": "#FAF9F6",
        "muted": "#B8B5AD",
        "accent": "#E11D48",
        "accent2": "#FACC15",
        "border": "#32323A",
        "light": False,
    },
    {
        "id": "sunset_amber",
        "label": "Hoàng Hôn Hổ Phách (Sunset)",
        "bg": "#180E0A",
        "bg2": "#28150D",
        "surface": "#261611",
        "fg": "#FFF7ED",
        "muted": "#FDBA74",
        "accent": "#F97316",
        "accent2": "#FACC15",
        "border": "#4C2516",
        "light": False,
    },
    {
        "id": "royal_violet",
        "label": "Tím Hoàng Gia (Royal Violet)",
        "bg": "#0F0A1C",
        "bg2": "#1A1130",
        "surface": "#1B1232",
        "fg": "#F5F3FF",
        "muted": "#C4B5FD",
        "accent": "#8B5CF6",
        "accent2": "#38BDF8",
        "border": "#31205B",
        "light": False,
    },
    {
        "id": "obsidian_gold",
        "label": "Đen Vàng Sang Trọng (Luxury)",
        "bg": "#0B0B0D",
        "bg2": "#141418",
        "surface": "#17171B",
        "fg": "#FAF8F2",
        "muted": "#C9B98B",
        "accent": "#EAB308",
        "accent2": "#FDE68A",
        "border": "#3A311C",
        "light": False,
    },
    {
        "id": "nordic_slate",
        "label": "Xám Bắc Âu (Nordic Light)",
        "bg": "#F1F5F9",
        "bg2": "#E2E8F0",
        "surface": "#FFFFFF",
        "fg": "#0F172A",
        "muted": "#475569",
        "accent": "#0284C7",
        "accent2": "#4F46E5",
        "border": "#CBD5E1",
        "light": True,
    },
    {
        "id": "crimson_studio",
        "label": "Đỏ Điện Ảnh (Crimson Pro)",
        "bg": "#15070B",
        "bg2": "#250B13",
        "surface": "#240D15",
        "fg": "#FFF1F2",
        "muted": "#FDA4AF",
        "accent": "#F43F5E",
        "accent2": "#FBBF24",
        "border": "#4C1727",
        "light": False,
    },
    {
        "id": "mint_startup",
        "label": "Bạc Hà Tươi Mới (Mint Light)",
        "bg": "#ECFDF5",
        "bg2": "#D1FAE5",
        "surface": "#FFFFFF",
        "fg": "#064E3B",
        "muted": "#047857",
        "accent": "#059669",
        "accent2": "#0284C7",
        "border": "#A7F3D0",
        "light": True,
    },
]

TEMPLATES = [
    {
        "id": "saas_launch",
        "label": "Ra Mắt App / Công Cụ AI (6 Shot)",
        "theme": "ink_press_cream",
        "music": "cong_nghe",
        "khung": "doc",
        "script": """TIÊU ĐỀ: Ra Mắt Trợ Lý Dựng Video ShotCraft
THƯƠNG HIỆU: STUDIO PRO
PHONG CÁCH: ink_press_cream
NHẠC: cong_nghe
KHUNG: doc
CHUYỂN CẢNH: auto

CẢNH: spotlight-hero-card | nhãn: MỚI RA MẮT | tiêu đề: Tạo Video Chuẩn Studio Trong 60 Giây | số liệu: 150K CẢNH | thẻ: 3D Motion; Auto Voice; 0đ Chi Phí
[cười nhẹ] Đừng ngồi kéo từng keyframe cả buổi nữa! Giờ bạn chỉ cần gõ vài dòng là có ngay video chuyển động sắc nét như studio lớn.

CẢNH: basic-3d-scene | nhãn: GÓC MÁY 3D | tiêu đề: Phối Cảnh 3D Mượt Từng Khung Hình | số liệu: 30 FPS | thẻ: Spring Curve; Parallax; Depth Layer
Mỗi cảnh đều có góc nghiêng 3D, ánh sáng đổ bóng và chuyển động đàn hồi tự nhiên chứ không đứng im nhàm chán.

CẢNH: deck-deal-flyin | nhãn: THƯ VIỆN KHỔNG LỒ | tiêu đề: 150.000+ Tổ Hợp Cảnh Chuyên Nghiệp | số liệu: 125 SHOT | thẻ: 12 Bảng Màu; 10 Nền; 10 Chuyển Động
Từ mở màn ánh sáng, chia bài thẻ tính năng, cho tới đồ thị số liệu đều đóng gói sẵn trong một cú bấm.

CẢNH: voice-waveform-live | nhãn: GIỌNG CẢM XÚC | tiêu đề: Tự Động Chèn Cười, Thở Dài, Hội Thoại | số liệu: 100% 0Đ | thẻ: Biểu cảm thật; Chuẩn phát âm; Đa vai
[hít thở] Giọng đọc giờ biết ngắt nghỉ, biết cười khẩy và chuẩn hóa luôn cả từ tiếng Anh như review, deadline hay AI.

CẢNH: chart-live-moves | nhãn: TỐC ĐỘ VƯỢT TRỘI | tiêu đề: Tiết Kiệm 90% Thời Gian Sản Xuất | số liệu: 10X | thẻ: Tự ghép nhạc; Phụ đề sạch; Ảnh bìa Pro
Tốc độ dựng nhanh gấp mười lần, đồng bộ nhạc nền và xuất ảnh bìa nét căng sẵn sàng đăng TikTok, Shorts, Reels.

CẢNH: logo-shrink-wordmark-lockup | nhãn: BẮT ĐẦU NGAY | tiêu đề: Trải Nghiệm Studio Pro Hôm Nay | số liệu: MIỄN PHÍ | thẻ: Không lộ mặt; Đa lĩnh vực; Xuất 1080p
Lưu lại ngay và thử dựng video đầu tiên của bạn trong hôm nay nhé!""",
    },
    {
        "id": "tech_review_compare",
        "label": "Review & So Sánh Công Nghệ (5 Shot)",
        "theme": "porcelain_apple",
        "music": "hao_hung",
        "khung": "doc",
        "script": """TIÊU ĐỀ: So Sánh Quy Trình Dựng Cũ Và Mới
THƯƠNG HIỆU: REVIEW NHANH
PHONG CÁCH: porcelain_apple
NHẠC: hao_hung
KHUNG: doc
CHUYỂN CẢNH: whip_pan

CẢNH: marker-underline-title | nhãn: ĐÁNH GIÁ THỰC TẾ | tiêu đề: Vì Sao Kênh Nhỏ Lên Xu Hướng Nhanh? | số liệu: 3 GIÂY | thẻ: Hook mạnh; Nhịp nhanh; Giữ chân cao
[há hốc] Bí mật không nằm ở máy tính xịn hay phòng quay trăm triệu, mà nằm ở 3 giây mở màn giữ chặt người xem!

CẢNH: before-after-slider-scrub | nhãn: ĐỐI CHIẾU | tiêu đề: Dựng Thủ Công vs Tự Động ShotCraft | số liệu: 4H → 5P | thẻ: Không cần AE; Chữ sắc nét; Đồng bộ beat
Trước đây mất 4 tiếng cắt ghép mà vẫn rối mắt. Giờ 5 phút là có ngay bố cục sạch sẽ, chuyên nghiệp.

CẢNH: theme-switch-moves | nhãn: LINH HOẠT | tiêu đề: 6 Bảng Màu Sáng Tối Đổi 1 Chạm | số liệu: 6 THEME | thẻ: Giấy kem; Midnight; Cyber; Finance
Dù làm kênh tài chính, bán hàng hay chia sẻ kiến thức đều có tông màu riêng cực kỳ đồng bộ.

CẢNH: quad-split-parallel-scenes | nhãn: ĐA KHUNG | tiêu đề: Chuyển Nhịp Liên Hoàn Không Nhàm Chán | số liệu: 4 KHUNG | thẻ: Beat Cut; Freeze Frame; Zoom Punch
Mỗi câu thoại đổi một bố cục khác nhau giúp mắt người xem luôn có điểm neo mới.

CẢNH: ui-strip-away-outro | nhãn: TỔNG KẾT | tiêu đề: Bấm Theo Dõi Để Xem Mẹo Mới | số liệu: 100% | thẻ: Chia sẻ thực chiến; Miễn phí hoàn toàn
Bạn thích kiểu dựng nào nhất? Bình luận bên dưới cho mình biết với nhé!""",
    },
    {
        "id": "finance_data_report",
        "label": "Báo Cáo Số Liệu & Tài Chính (5 Shot)",
        "theme": "emerald_finance",
        "music": "tai_chinh_kinh_te",
        "khung": "ngang",
        "script": """TIÊU ĐỀ: 3 Con Số Đáng Chú Ý Về Thị Trường Video Ngắn
THƯƠNG HIỆU: BẢN TIN SỐ LIỆU
PHONG CÁCH: emerald_finance
NHẠC: tai_chinh_kinh_te
KHUNG: ngang
CHUYỂN CẢNH: mask_wipe

CẢNH: dataviz-landscape-open | nhãn: BÁO CÁO QUÝ | tiêu đề: Tăng Trưởng Video Ngắn Không Lộ Mặt | số liệu: +184% | thẻ: Thương mại điện tử; Giáo dục; Tài chính
Thị trường nội dung ngắn không lộ mặt đang tăng trưởng cực mạnh trong năm nay, đặc biệt ở mảng đánh giá sản phẩm và tài chính.

CẢNH: gauge-readout-moves | nhãn: TỶ LỆ GIỮ CHÂN | tiêu đề: Video Có Motion Graphic Giữ Chân Tốt Hơn | số liệu: 78% | thẻ: Rõ ý chính; Nhịp đọc đều; Phụ đề sạch
Người xem giữ lại lâu hơn khi thông số, biểu đồ và chữ nhấn xuất hiện đúng giây lời thoại.

CẢNH: chart-live-moves | nhãn: DOANH THU KÊNH | tiêu đề: So Sánh Hiệu Suất Nội Dung Có Kịch Bản | số liệu: 4.2X | thẻ: KPI rõ ràng; ROI cao; Chi phí thấp
Những kênh đầu tư bố cục trực quan có tỷ lệ chuyển đổi đơn hàng cao gấp bốn phẩy hai lần video chữ chạy đơn giản.

CẢNH: timeline-travel | nhãn: LỘ TRÌNH | tiêu đề: 3 Bước Xây Kênh Bền Vững | số liệu: 30 NGÀY | thẻ: Ngày 1-10: Test; Ngày 11-20: Tối ưu; Ngày 21-30: Scale
Đi theo lộ trình 30 ngày đều đặn quan trọng hơn nhiều việc đăng dồn dập rồi bỏ cuộc.

CẢNH: neon-triple-marquee | nhãn: KẾT LUẬN | tiêu đề: Kỷ Luật Tạo Ra Kết Quả Dài Hạn | số liệu: 2027 | thẻ: Theo dõi ngay; Lưu bài viết
Lưu lại khung phân tích này để áp dụng ngay cho kế hoạch nội dung tháng tới.""",
    },
    {
        "id": "comedy_dialogue_expressive",
        "label": "Hội Thoại Drama & Biểu Cảm Hài (5 Shot)",
        "theme": "ink_press_cream",
        "music": "hai_huoc",
        "khung": "doc",
        "script": """TIÊU ĐỀ: Khi Sếp Hỏi Deadline Lần Thứ 5
THƯƠNG HIỆU: CHUYỆN VĂN PHÒNG
PHONG CÁCH: ink_press_cream
NHẠC: hai_huoc
KHUNG: doc
CHUYỂN CẢNH: card_flip

CẢNH: paper-title-card | nhãn: TẬP 01 | tiêu đề: Chuyện Deadline Không Hồi Kết | số liệu: 23:59 | thẻ: Drama công sở; Hài hước; Hội thoại 2 vai
Hùng: [hét] Trời đất quỷ thần ơi! [hắt xì] Mới mở máy lên đã thấy bảy cái tin nhắn của sếp rồi!
Lan: [cười nhẹ] Có gì đâu anh, sếp chỉ hỏi bản demo xong chưa thôi mà.

CẢNH: card-flip-reveal | nhãn: ĐỐI CHẤT | tiêu đề: Bug Đẻ Ra Bug Sau Mỗi Lần Fix | số liệu: 99 BUG | thẻ: Review code; OT đêm; Mệt mỏi
Hùng: [thở dài] Ngày ăn cơm, đêm ăn bug, sáng thức dậy lại thấy thêm ba cái bug mới tinh!
Lan: [cười lớn] Thế anh bảo sếp cho lùi deadline đi.

CẢNH: crash-zoom-punch | nhãn: CAO TRÀO | tiêu đề: Câu Trả Lời Kinh Điển Của Dân Tech | số liệu: 100% | thẻ: Lắp bắp; Quê nhẹ; Plot twist
Hùng: [lắp bắp] Không được đâu em ơi! Anh hứa hôm nay giao rồi, nhưng có làm được hay không thì... [cười khẩy] thôi kệ đi!

CẢNH: impact-feedback | nhãn: PHẢN ỨNG | tiêu đề: Cả Team Đứng Hình 3 Giây | số liệu: 0.0S | thẻ: Gasp; Bất ngờ; Cười xỉu
Lan: [há hốc] Ủa anh nói thật hả? Sếp đang đứng ngay sau lưng anh kìa!
Hùng: [nức nở] Toang thật rồi em ơi!

CẢNH: outro-group-photo-launch | nhãn: TẬP SAU | tiêu đề: Đón Xem Kết Cục Ở Tập 2 Nhé! | số liệu: FOLLOW | thẻ: Lưu video; Tag đồng nghiệp
Hùng: [cười lớn] Ai cũng từng một lần nói câu "xong rồi sếp ơi" đúng không? Tag ngay đứa bạn cùng phòng vào đây đi!""",
    },
]


def _humanize_en(slug: str) -> str:
    return " ".join(w.capitalize() for w in slug.split("-"))


def _build_all_shots() -> list[dict]:
    cat_meta = {c["id"]: c for c in CATEGORIES}
    shots: list[dict] = []
    for cat_id, slugs in SHOT_SLUGS_BY_CAT.items():
        cm = cat_meta[cat_id]
        for slug in slugs:
            if slug in VI_TITLES:
                title_vi, desc_vi = VI_TITLES[slug]
            else:
                en = _humanize_en(slug)
                title_vi = f"{cm['short']} · {en}"
                desc_vi = f"Công thức chuyển động {cm['label'].lower()} ({en}) tối ưu nhịp dựng."
            shots.append({
                "id": slug,
                "category": cat_id,
                "category_label": cm["label"],
                "title": title_vi,
                "desc": desc_vi,
                "archetype": SPECIAL_ARCHETYPES.get(slug, cm["archetype"]),
                "transition": cm["transition"],
                "color": cm["color"],
            })
    return shots


def main() -> int:
    shots = _build_all_shots()
    total = len(shots)
    total_combos = total * len(THEME_PRESETS) * len(BACKGROUNDS) * len(MOTIONS)
    # Verify exact uniqueness
    ids = [s["id"] for s in shots]
    assert len(ids) == len(set(ids)), "Duplicate shot ID!"
    print(f"TOTAL_SHOTS={total} | THEMES={len(THEME_PRESETS)} | BGS={len(BACKGROUNDS)} | MOTIONS={len(MOTIONS)} | COMBOS={total_combos}")

    payload = {
        "total_shots": total,
        "total_combinations": total_combos,
        "categories": CATEGORIES,
        "themes": THEME_PRESETS,
        "backgrounds": BACKGROUNDS,
        "motions": MOTIONS,
        "shots": shots,
        "templates": TEMPLATES,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write matching TypeScript catalog
    ts = f"""// Auto-generated by scripts/build_shotcraft_catalog.py — {total} shot recipes × {len(THEME_PRESETS)} themes × {len(BACKGROUNDS)} backgrounds × {len(MOTIONS)} motions = {total_combos:,} scenes.

export interface ShotCraftCategory {{
  id: string;
  label: string;
  short: string;
  archetype: string;
  transition: string;
  color: string;
}}

export interface ShotCraftOption {{
  id: string;
  label: string;
}}

export interface ShotCraftTheme {{
  id: string;
  label: string;
  bg: string;
  bg2: string;
  surface: string;
  fg: string;
  muted: string;
  accent: string;
  accent2: string;
  border: string;
  light: boolean;
}}

export interface ShotCraftRecipe {{
  id: string;
  category: string;
  category_label: string;
  title: string;
  desc: string;
  archetype: string;
  transition: string;
  color: string;
}}

export interface ShotCraftTemplate {{
  id: string;
  label: string;
  theme: string;
  music: string;
  khung: 'doc' | 'ngang';
  script: string;
}}

export const SHOTCRAFT_TOTAL_SHOTS = {total};
export const SHOTCRAFT_TOTAL_COMBINATIONS = {total_combos};

export const SHOTCRAFT_CATEGORIES: ShotCraftCategory[] = {json.dumps(CATEGORIES, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_THEMES: ShotCraftTheme[] = {json.dumps(THEME_PRESETS, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_BACKGROUNDS: ShotCraftOption[] = {json.dumps(BACKGROUNDS, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_MOTIONS: ShotCraftOption[] = {json.dumps(MOTIONS, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_RECIPES: ShotCraftRecipe[] = {json.dumps(shots, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_TEMPLATES: ShotCraftTemplate[] = {json.dumps(TEMPLATES, ensure_ascii=False, indent=2)};

export const SHOTCRAFT_TRANSITIONS = [
  {{ value: 'auto', label: 'Tự động theo từng shot (Khuyên dùng)' }},
  {{ value: 'whip_pan', label: 'Quét ngang tốc độ cao (Whip Pan)' }},
  {{ value: 'iris_circle', label: 'Mặt nạ tròn đồng tâm (Iris Circle)' }},
  {{ value: 'card_flip', label: 'Lật thẻ 3D (Card Flip)' }},
  {{ value: 'mask_wipe', label: 'Gạt màn sắc nét (Mask Wipe)' }},
  {{ value: 'flash_cut', label: 'Chớp sáng nhịp mạnh (Flash Cut)' }},
];
"""
    OUT_TS.parent.mkdir(parents=True, exist_ok=True)
    OUT_TS.write_text(ts, encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size} bytes)")
    print(f"WROTE {OUT_TS} ({OUT_TS.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
