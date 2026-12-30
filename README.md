# video-generate-ai

**AI Video Studio Pro** — Nền tảng sản xuất video tự động thương mại hóa (độc lập 100%, không phụ thuộc kho GitHub bên thứ ba), chạy giao diện **React + TypeScript + Ant Design v5** trên **Cloudflare Workers** và kết xuất video bằng **5 engine Python / Canvas / WebGL2** qua **GitHub Actions**.

## Tính năng chính

| Engine | Phong cách | Quy mô thư viện | Đầu ra |
|---|---|---|---|
| **HD Vẽ Tay Studio** (`engine/lam_video.py`) | 4 mẫu: Cổ điển, Sketch Cards Explainer, Editorial Mindmap (Kraft), Bảng Đen Phấn Vàng | **5.020+ thành phần vẽ tay** · 32 lĩnh vực · 60 motif · 16 bảng màu | MP4 9:16 + ảnh bìa + phụ đề |
| **Bản Tin & Tài Liệu Báo Chí** (`engine/news_broadcast.py`) | `broadcast-modern` (8 bảng màu TV) & `editorial-press-doc` (8 bố cục khác biệt, nhúng ảnh thật & đồ họa vẽ tay) | **12 kịch bản mẫu** + 5.020+ đồ họa minh họa | MP4 9:16 / 16:9 + ảnh bìa |
| **Kể Chuyện 2D** (`ke_chuyen/`) | Hoạt hình người que, khung dữ liệu (`BẢNG`, `SO SÁNH`, `HÓA ĐƠN`, `BIỂU ĐỒ`...) | **640 bối cảnh procedural** (32 ngách VN) | MP4 9:16 & 16:9 + ảnh bìa |
| **Phim Kịch Tính & Hội Thoại** (`tong_tai/`) | Đa vai hội thoại hoặc người kể, góc máy động & cử chỉ đạo cụ | **71 nhân vật** · **48 tranh HD** + **640 bối cảnh procedural** | MP4 9:16 & 16:9 + ảnh bìa |
| **Anime 3D** (`anime/`) | WebGL2 / GLSL ES 300 cel-shading | **39 cảnh 3D** · 14 preset | MP4 9:16 / 16:9 + ảnh bìa |

Xem chi tiết kiến trúc thư mục tại [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

### Âm thanh & Giọng đọc
- **Vina-TTS** (nhanh, khóa nhân dạng giọng bằng seed cố định), **VieNeu-TTS** (`vieneu==3.8.7` + nhân bản giọng), và **Edge Neural TTS**.
- Bộ lọc universal strip sạch mọi thẻ `[...]` trước khi hiển thị phụ đề và đọc thành tiếng, tránh rò rỉ chữ ghi chú đạo diễn.
- **14 bản nhạc nền** + **Studio SFX DSP** + Auto-Ducking & chuẩn hóa `loudnorm` AAC 160 kbps.

## Đồng bộ tài nguyên & kiểm tra 1 lệnh

```bash
# Đồng bộ 640 bối cảnh + 5.020 thành phần vẽ tay + kiểm tra toàn bộ hệ thống:
python scripts/build_all.py

# Kiểm tra TypeScript & Build Web (tách lazy chunk component-catalog):
cd web
npx tsc --noEmit
npm run build
```

## Triển khai tự động lên Cloudflare Workers & GitHub Actions

Vào **GitHub → Repo `Letankim/video-generate-ai` → Settings → Secrets and variables → Actions** và cấu hình `CF_API_TOKEN`, `GH_PAT`, `APP_PASSWORD` (và tùy chọn `CLAUDE_KEY`, `SUPADATA_KEY`).
Mỗi lần push nhánh `main` chạm vào `web/`, workflow `Deploy Web (Cloudflare Workers)` tự động build và triển khai trực tiếp lên Cloudflare Workers.
