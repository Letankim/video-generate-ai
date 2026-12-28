# video-generate-ai

**AI Video Studio Pro** — Nền tảng sản xuất video tự động thương mại hóa (độc lập 100%, không phụ thuộc kho GitHub bên thứ ba), chạy giao diện **React + TypeScript + Ant Design v5** trên **Cloudflare Workers** và kết xuất video bằng **4 engine Python / Canvas / WebGL2** qua **GitHub Actions**.

## Tính năng chính

| Engine | Phong cách | Công nghệ | Đầu ra |
|---|---|---|---|
| **HD Vẽ Tay** (`engine/`) | Bảng trắng vẽ nét từng bước, bàn tay cầm bút, tự khoanh số & tô màu điểm nhấn | Python, OpenCV, NumPy, SciPy, scikit-image, FFmpeg | MP4 9:16 + ảnh bìa + phụ đề karaoke |
| **Kể Chuyện 2D** (`ke_chuyen/`) | Phim người que, nền tranh tràn khung, khung dữ liệu (`BẢNG`, `SO SÁNH`, `HÓA ĐƠN`, `BIỂU ĐỒ`, `ĐÁ RƠI`, `NGÃ RẼ`, `BẬC THANG`) | HTML5 Canvas 2D, Playwright, Faster-Whisper, VieNeu-TTS | MP4 9:16 & 16:9 + ảnh bìa + caption MXH |
| **Kịch Tính / Hội Thoại** (`tong_tai/`) | Đa vai hội thoại hoặc một người kể (tổng tài, công nghệ, kinh doanh, du học, cổ trang) | HTML5 Canvas 2D, đa tiến trình Playwright + FFmpeg | MP4 9:16 & 16:9 + ảnh bìa |
| **Anime 3D** (`anime/`) | 31 cảnh 3D cel-shading dựng hoàn toàn bằng code (Hiện đại/Studio, Du học, Cổ tích) | **WebGL2 / GLSL ES 300** (không cần Three.js) + Playwright SwiftShader | MP4 9:16 / 16:9 + ảnh bìa |

### Âm thanh & Nhạc nền tự chủ 100%
- **VieNeu-TTS (`vieneu==3.8.7`)**: Giọng đọc tiếng Việt miền Bắc & nhân bản giọng (Voice Cloning) từ mẫu ghi âm 10–15 giây.
- **Faster-Whisper**: Tự nghe lại nhiều lượt đọc và chọn lượt rõ chữ nhất, đồng thời căn thời gian phụ đề từng từ.
- **Nhạc nền tự tổng hợp (`engine/tao_nhac.py`)**: 6 bản nhạc không bản quyền (`nhe_nhang`, `tuoi_sang`, `tram_lang`, `kich_tinh`, `cong_nghe`, `hao_hung`) + tải nhạc riêng lên.
- **Hiệu ứng âm thanh (SFX) & Auto-Ducking**: Lọc nhanh $O(N)$ bằng `np.cumsum`, chuẩn hóa `loudnorm` AAC 160 kbps.

## Cấu trúc dự án

```text
video-generate-ai/
├── web/                        # React 19 + Vite + TypeScript + Ant Design v5 + Cloudflare Worker
│   ├── wrangler.jsonc          # Cấu hình Cloudflare Workers (Static Assets + API + Durable Object)
│   ├── worker/index.ts         # Backend API Worker (Auth, GitHub Actions dispatch, Releases proxy, AI proxy)
│   └── src/                    # Giao diện Studio (Dashboard, 4 Studio Editors, Media Library, Assets, Settings)
├── shared/                     # Nguồn dữ liệu bối cảnh duy nhất (320+ cảnh / 20 ngách đời sống VN) + renderer dùng chung
│   ├── scene_catalog.json      # Chỉnh sửa bối cảnh tại ĐÂY (100% tiếng Việt, không CJK)
│   ├── scene_data.js           # Tự sinh bởi scripts/build_scenes.mjs cho engine JS
│   └── scene_engine.js         # Bộ dựng kiến trúc/bối cảnh Vector VideoPaint (dùng chung cho Drama, Story 2D & Web Preview)
├── scripts/
│   ├── build_scenes.mjs        # Đồng bộ & kiểm tra scene_catalog.json → scene_data.js + sceneCatalog.ts
│   └── health_check.py         # Kiểm tra sức khỏe toàn dự án bằng 1 lệnh (catalog, Python, JS, Zero-CJK, SFX)
├── engine/                     # Engine video vẽ tay + VideoPaint Pro + Studio SFX DSP + bộ tổng hợp nhạc
├── ke_chuyen/                  # Engine hoạt hình 2D người que (340+ bối cảnh, 20 ngách, khung dữ liệu)
├── tong_tai/                   # Engine phim kịch tính (62 nhân vật, 340+ bối cảnh nhiều góc quay)
├── anime/                      # Engine 3D WebGL2 (39 cảnh cel-shading)
└── .github/workflows/          # Tự động deploy Cloudflare Workers & 4 máy dựng video trên GitHub Actions
```

### Thêm bối cảnh mới & kiểm tra toàn dự án (bảo trì 1 nơi)
```bash
# 1. Thêm/sửa bối cảnh trong shared/scene_catalog.json rồi đồng bộ tự động cho tất cả engine + Web UI + Worker:
node scripts/build_scenes.mjs

# 2. Chạy kiểm tra sức khỏe toàn bộ dự án (catalog, py_compile, node --check, zero-CJK, SFX):
python scripts/health_check.py
```

## Chạy phát triển cục bộ (Local Development)

### 1. Giao diện Web (React + Ant Design + Cloudflare Worker local)
```bash
cd web
npm install
npm run dev
```

### 2. Chạy thử Engine dựng video (không cần cài model giọng khi test)
```bash
pip install -r requirements.txt -r ke_chuyen/requirements.txt
# Vẽ tay
FAKE_TTS=1 python engine/lam_video.py job.json out/vetay
# Kể chuyện 2D
FAKE_TTS=1 python ke_chuyen/dung_phim.py out/kc_job.json out/ke_chuyen
# Anime 3D WebGL2 (xem nhanh hoặc dựng MP4)
python anime/dung.py van_phong_ai out/anime xem 1 3 5
```

## Triển khai tự động lên Cloudflare Workers & GitHub Actions

Repo đã cấu hình sẵn cho `Letankim/video-generate-ai` và Cloudflare Account ID `4c58602dac07709e9895504d1cbb0451`.

Vào **GitHub → Repo `Letankim/video-generate-ai` → Settings → Secrets and variables → Actions** và thêm:

| Secret | Bắt buộc | Mô tả |
|---|---|---|
| `CF_API_TOKEN` | Có | Cloudflare API Token có quyền **Edit Cloudflare Workers** |
| `GH_PAT` | Có | GitHub Fine-grained Token (chọn repo này, quyền **Actions** & **Contents**: Read and write) |
| `APP_PASSWORD` | Có | Mật khẩu đăng nhập Studio Web |
| `CLAUDE_KEY` | Tùy chọn | API key Anthropic để viết kịch bản tự động trực tiếp trên web |
| `SUPADATA_KEY` | Tùy chọn | API key Supadata để lấy lời từ link TikTok / YouTube / Facebook |

Sau khi thêm Secrets, vào tab **Actions → Deploy Web → Run workflow** (hoặc push thay đổi trong `web/`). Link ứng dụng sẽ chạy trên `https://video-generate-ai.<subdomain>.workers.dev`.
