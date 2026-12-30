# Kiến trúc hệ thống — AI Video Studio Pro

## 1. Cấu trúc thư mục chuẩn

```text
video-generate-ai/
├── web/                        # React 19 + Vite + Ant Design v5 + Cloudflare Worker
│   ├── wrangler.jsonc          # Deploy Cloudflare Workers Static Assets + API
│   ├── vite.config.ts          # Tách chunk: vendor-antd, vendor-icons, scene-catalog, component-catalog (lazy), templates-data
│   ├── worker/index.ts         # Backend API Worker (Auth, GitHub Actions dispatch, Releases proxy)
│   └── src/
│       ├── data/
│       │   ├── componentStats.ts     # Siêu nhẹ (~3 KB): chỉ tổng số & danh sách 32 lĩnh vực
│       │   ├── componentCatalog.ts   # Lazy chunk: 5.020+ thành phần vẽ tay (chỉ tải khi mở Drawer)
│       │   ├── sceneCatalog.ts       # 640 bối cảnh procedural / 32 ngách đời sống VN
│       │   ├── illustratedScenes.ts  # 48 tranh vẽ tay HD 2420×1351
│       │   └── templates.ts          # Toàn bộ mẫu kịch bản cho 5 Studio (12 mẫu Bản Tin, 14 mẫu Vẽ Tay...)
│       ├── components/
│       │   └── ComponentBrowserDrawer.tsx  # Lazy-loaded browser tìm kiếm 5.020+ hình
│       └── pages/              # Dashboard, WhiteboardStudio, NewsBroadcastStudio, Story2DStudio, DramaStudio, Anime3DStudio...
├── engine/                     # Engine HD Vẽ Tay (4 template) + Bản Tin & Tài Liệu Báo Chí (8 bố cục)
│   ├── sketch_components.py    # 60 motif vẽ tay 2× supersampling × 16 bảng màu × 12 trạng thái + inverted index (<2ms)
│   ├── component_catalog.json  # Compact JSON v2 (~995 KB cho 5.020+ mục)
│   ├── lam_video.py            # 4 mẫu: classic_whiteboard, sketch-cards-explainer, editorial-mindmap, dark-chalk-explainer
│   ├── news_broadcast.py       # broadcast-modern (8 màu) + editorial-press-doc (8 bố cục khác biệt, nhúng sketch_components)
│   ├── vp_painter.py           # Bộ tô màu nước & phác chì 3 tầng XDoG
│   ├── giong_tu_nhien.py       # Tích hợp Vina-TTS (khóa seed/nhân dạng), VieNeu-TTS, Edge Neural TTS & lọc thẻ [...]
│   └── studio_sfx.py           # Hiệu ứng âm thanh DSP sạch chuẩn studio
├── shared/                     # Nguồn bối cảnh duy nhất cho Drama 2D, Kể Chuyện 2D & Web Preview
│   ├── scene_catalog.json      # 640 bối cảnh / 32 ngách (100% tiếng Việt, 0 CJK)
│   ├── scene_data.js           # Tự sinh bởi scripts/build_scenes.mjs
│   └── scene_engine.js         # Bộ dựng Vector kiến trúc & đạo cụ
├── ke_chuyen/                  # Engine Kể Chuyện 2D (người que + khung dữ liệu)
├── tong_tai/                   # Engine Phim Kịch Tính & Hội Thoại (71 nhân vật + 48 tranh HD + 640 cảnh)
├── anime/                      # Engine Anime 3D WebGL2 / GLSL ES 300 (39 cảnh)
├── scripts/
│   ├── build_all.py            # 1 lệnh đồng bộ toàn bộ dữ liệu + chạy health_check.py
│   ├── build_components.py     # Sinh 5.020+ thành phần vẽ tay (JSON v2 + TS lazy + Stats)
│   ├── build_scenes.mjs        # Đồng bộ 640 bối cảnh procedural
│   ├── expand_scenes.py        # Script mở rộng ngách/cảnh có kiểm tra trùng chữ ký
│   └── health_check.py         # Kiểm tra tự động toàn bộ dự án (compile, Zero-CJK, SFX, VP3stage, tốc độ index)
└── .github/workflows/          # Tự động deploy Cloudflare Workers & dựng video (render, ke-chuyen, kich-tinh, ban-tin, anime, nghe-thu)
```

## 2. Quy trình bảo trì 1 lệnh

```bash
python scripts/build_all.py
cd web && npx tsc --noEmit && npm run build
```

> Lưu ý: Không chỉnh sửa thủ công `shared/scene_data.js`, `web/src/data/sceneCatalog.ts`, `engine/component_catalog.json`, `web/src/data/componentCatalog.ts`, hoặc `web/src/data/componentStats.ts` — luôn cập nhật nguồn gốc và chạy `python scripts/build_all.py`.
