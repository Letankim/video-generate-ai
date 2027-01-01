"""Kiểu phim anime 3D WebGL2: mọi hình vẽ bằng code (nguoi3d.js, phong.js, canh*.js).
Tối ưu tốc độ ~14x–16x: RENDER_SCALE=0.5 (4x ít pixel WebGL2 trên CPU SwiftShader, chữ & nền vẫn sắc nét 1080×1920)
+ dựng song song đa tiến trình (--phan) + FPS=20.
python anime/dung.py <tên phim|job.json> <thư mục ra>             -> video.mp4 + bia.jpg + info.json
python anime/dung.py <tên phim|job.json> <thư mục ra> xem 1 3 5   -> xem.jpg (chụp thử vài giây)"""
import base64, io, json, os, re, subprocess, sys, time, unicodedata
from pathlib import Path
O = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(O, '..', 'ke_chuyen'))
sys.path.insert(0, os.path.join(O, '..', 'engine'))
import io_standard as IO
from playwright.sync_api import sync_playwright

def _ffmpeg():
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return 'ffmpeg'

TIENG = {
    'canh_dong': ('tuoi_sang', 58, [(0, 6.1, 'que'), (7, 11.5, 'que')], [(.22 + .436 * k, 'buoc', 1.1) for k in range(8)] + [(3.4, 'giay', 1.6), (4.65, 'dau', 1.1), (4.68, 'ting', 1.3), (6.0, 'vut', 1.3), (6.1, 'dau', 1.6), (6.1, 'tram', 1.4), (6.98, 'vut', 1.6), (7.0, 'dau', 1.5), (7.05, 'vo', .5), (7.3, 'ting', 1.5), (7.6, 'vut_nhe', 1.3), (8.4, 'vut_nhe', 1.2)]),
    'phong_tro': ('tram_lang', 56, [(0, 14.4, 'mua')], [(4.15, 'vut_nhe', .4), (8.0, 'dau', .35), (10.75, 'tach', .8), (11.0, 'tach', .6), (12.0, 'tram', .5)]),
    'quan_mi': ('nhe_nhang', 56, [(0, 4.6, 'que'), (4.6, 15.8, 'bep'), (15.8, 21.2, 'mua')], [(4.55, 'vut_nhe', .7)] + [(4.6 + .5 * k, 'buoc', .8) for k in range(5)] + [(8.1, 'tach', 1.0), (13.4, 'tach', .5), (15.8, 'vut_nhe', .4), (19.4, 'ting', .7)]),
}

def _slug(s):
    return re.sub(r'[^a-z0-9]+', '_', unicodedata.normalize('NFD', str(s).lower().replace('đ', 'd')).encode('ascii', 'ignore').decode()).strip('_')[:50] or 'anime_3d'

def _mo(p, scale=0.5):
    a = [
        '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
        '--allow-file-access-from-files', '--force-color-profile=srgb',
    ]
    try:
        b = p.chromium.launch(args=a)
    except Exception:
        b = p.chromium.launch(args=a, channel='chrome')
    pg = b.new_page()
    loi = []
    pg.on('pageerror', lambda e: loi.append(str(e)))
    pg.add_init_script(f'window.RENDER_SCALE = {float(scale)};')
    pg.goto(Path(O, 'xem.html').resolve().as_uri())
    return b, pg, loi

def phan(tam, a, b):
    """Một tiến trình con dựng một khúc hình Anime 3D WebGL2."""
    d = json.load(open(os.path.join(tam, 'du_lieu.json'), encoding='utf-8'))
    fps = int(d['fps'])
    rs = float(d.get('render_scale', 0.5))
    ff = _ffmpeg()
    ra = os.path.join(tam, f'hinh_{a:06d}.mp4')
    with sync_playwright() as p:
        br, pg, loi = _mo(p, scale=rs)
        if d.get('job'):
            pg.evaluate('c=>napCustom(c)', d['job'])
        else:
            pg.evaluate('t=>nap(t)', d['src'])
        extra_in, filter_args = IO.ffmpeg_wm_filter(d.get('wm_info'), pre_vf='scale=1080:1920:flags=bilinear', video_idx=0, wm_idx=1)
        f = subprocess.Popen(
            [ff, '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(fps), '-i', '-',
             *extra_in, *filter_args, '-colorspace', 'bt709',
             '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-profile:v', 'high', '-level', '4.1', '-crf', '21',
             '-preset', 'ultrafast', '-threads', '2', ra + '.t.mp4'],
            stdin=subprocess.PIPE,
        )
        pg.evaluate("()=>{const sc=document.createElement('canvas');sc.width=720;sc.height=1280;window._SC=sc;window._SG=sc.getContext('2d',{alpha:false});}")
        for i in range(a, b, 16):
            batch = pg.evaluate(
                "([x,y,fps])=>{const r=[];for(let i=x;i<y;i++){const cv=ve(i/fps);_SG.drawImage(cv,0,0,720,1280);r.push(_SC.toDataURL('image/jpeg',.80));}return r}",
                [i, min(b, i + 16), fps],
            )
            for u in batch:
                f.stdin.write(base64.b64decode(u.split(',')[1]))
        f.stdin.close()
        rc = f.wait()
        br.close()
        assert rc == 0 and not loi, f'Lỗi khúc {a}-{b}: {loi}'
    os.replace(ra + '.t.mp4', ra)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--phan':
        phan(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
        return
    t0 = time.time()
    src, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    FPS = int(os.environ.get('ANIME_FPS', '18'))
    RS = float(os.environ.get('ANIME_SCALE', '0.45'))
    is_job = src.endswith('.json') and os.path.isfile(src)
    job = IO.normalize_job(json.load(open(src, encoding='utf-8')), 'anime') if is_job else None
    ff = _ffmpeg()
    os.environ['FFMPEG'] = ff

    # Chế độ chụp thử nhanh vài giây
    if len(sys.argv) > 3 and sys.argv[3] == 'xem':
        with sync_playwright() as p:
            b, pg, loi = _mo(p, scale=0.65)
            T = pg.evaluate('c=>napCustom(c)', job) if job else pg.evaluate('t=>nap(t)', src)
            from PIL import Image
            ts = [float(x) for x in sys.argv[4:]] or [T * 0.2, T * 0.5, T * 0.8]
            I = [Image.open(io.BytesIO(base64.b64decode(pg.evaluate("t=>ve(t).toDataURL('image/jpeg',.92)", t).split(',')[1]))).resize((540, 960), Image.LANCZOS) for t in ts]
            S = Image.new('RGB', (540 * len(I), 960))
            for i, m in enumerate(I):
                S.paste(m, (540 * i, 0))
            S.save(f'{out}/xem.jpg', quality=90)
            b.close()
            print('ERRORS:', loi)
            assert not loi, loi
            return

    # Bước 1: đo độ dài & xuất ảnh bìa sắc nét (RENDER_SCALE=0.75)
    tam = os.path.join(out, '_tam')
    os.makedirs(tam, exist_ok=True)
    with sync_playwright() as p:
        b, pg, loi = _mo(p, scale=0.75)
        T = pg.evaluate('c=>napCustom(c)', job) if job else pg.evaluate('t=>nap(t)', src)
        # Tránh chụp đúng lúc chuyển cảnh mờ đen giữa các shot (ưu tiên giữa cảnh đầu tiên)
        if job and isinstance(job.get('shots'), list) and job['shots']:
            t_bia = max(0.5, min(float(job['shots'][0].get('seconds', 4)) * 0.5, T - 0.5))
        else:
            t_bia = min(T * 0.28, max(0.5, T - 0.5))
        bia_raw = base64.b64decode(pg.evaluate("t=>ve(t).toDataURL('image/png')", t_bia).split(',')[1])
        bia_out = f'{out}/bia.jpg'
        try:
            from PIL import Image as _PILImage
            import thumbnail_pro as TH
            raw_im = _PILImage.open(io.BytesIO(bia_raw)).convert('RGB')
            shots_txt = ' '.join(
                f"{sh.get('title', '')}. {sh.get('sub', '')}"
                for sh in ((job or {}).get('shots') or [])
                if isinstance(sh, dict)
            )
            TH.generate_pro_thumbnail(
                raw_im, bia_out,
                engine='anime',
                title=str((job or {}).get('title') or src),
                script=shots_txt,
                width=1080, height=1920,
                show_brand=True,
                brand_label=str((job or {}).get('brand') or ''),
                watermark=(job or {}).get('watermark'),
            )
        except Exception as _bia_err:
            print(f'Fallback bìa Anime 3D: {_bia_err}', flush=True)
            open(bia_out, 'wb').write(base64.b64decode(pg.evaluate("t=>ve(t).toDataURL('image/jpeg',.93)", t_bia).split(',')[1]))
        b.close()
        assert not loi, loi

    n = max(1, int(T * FPS))
    print(f'Anime 3D: {T:.1f}s ({n} khung @ {FPS}fps, scale={RS}) — bìa xong sau {time.time() - t0:.1f}s', flush=True)

    # Bước 2: dựng hình song song đa tiến trình Chromium SwiftShader (ghép watermark 1-pass)
    wm_info = IO.prepare_watermark_overlay((job or {}).get('watermark'), 1080, 1920, os.path.join(tam, 'wm_anime.png')) if job else None
    json.dump({'src': src, 'job': job, 'T': T, 'fps': FPS, 'render_scale': RS, 'wm_info': wm_info}, open(os.path.join(tam, 'du_lieu.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    may = max(2, min(4, os.cpu_count() or 2))
    if n <= 48:
        phan(tam, 0, n)
    else:
        khuc = max(24, -(-n // (may * 2)))
        viec = [(a, min(n, a + khuc)) for a in range(0, n, khuc)]
        print(f'  chia {len(viec)} khúc trên {may} tiến trình...', flush=True)
        chay = []
        while viec or chay:
            while viec and len(chay) < may:
                a, bb = viec.pop(0)
                chay.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '--phan', tam, str(a), str(bb)]))
            time.sleep(0.5)
            for c in chay[:]:
                if c.poll() is not None:
                    chay.remove(c)
                    assert c.returncode == 0, 'Lỗi khi dựng hình Anime 3D song song'
                    print(f'  còn {len(viec) + len(chay)} khúc ({time.time() - t0:.0f}s)', flush=True)

    ds = sorted(f for f in os.listdir(tam) if f.startswith('hinh_') and f.endswith('.mp4') and not f.endswith('.t.mp4'))
    list_f = os.path.join(tam, 'hinh.txt')
    open(list_f, 'w', encoding='utf-8').write(''.join(f"file '{f}'\n" for f in ds))
    subprocess.run([ff, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list_f, '-c', 'copy', f'{out}/hinh.mp4'], check=True)

    # Bước 3: phối âm thanh & ghép video
    import dung_phim as D
    D.FF = ff
    if job:
        nhac = job.get('nhac', 'cong_nghe')
        vol = float(job.get('nhac_vol', 55))
        shots = job.get('shots') or []
        if shots:
            canh = []
            am = [(0.15, 'vut_nhe', .55)]
            acc = 0.0
            for i, s in enumerate(shots):
                dur = max(1.5, min(30.0, float(s.get('seconds', 4))))
                sc = s.get('scene', '')
                amb = 'pho' if any(k in sc for k in ('pho', 'san_thuong', 'ga_tau', 'cho')) else ('bep' if 'cafe' in sc or 'quan' in sc else ('mua' if 'mua' in sc else 'que'))
                canh.append((acc, acc + dur, amb))
                if i > 0:
                    am.append((acc, 'vut_nhe', .5))
                    am.append((acc + 0.25, 'ting', .35))
                acc += dur
        else:
            canh = [(0, T, job.get('amb', 'pho' if 'pho' in job.get('scene', '') else 'que'))]
            am = [(0.15, 'vut_nhe', .5), (T * 0.5, 'ting', .45)]
        title = job.get('title') or job.get('scene') or 'Anime 3D'
    else:
        nhac, vol, canh, am = TIENG.get(src, ('cong_nghe', 55, [(0, T, 'que')], [(0.2, 'vut_nhe', .5)]))
        title = src
    vo_noi = []
    vo_giong = []
    if job and job.get('voice'):
        voice_id = str(job['voice']).strip()
        v_eng = 'elevenlabs' if voice_id.startswith('elevenlabs:') else ('vina' if voice_id.startswith('vina:') else ('edge' if voice_id.startswith('edge:') else 'vieneu'))
        shots_j = job.get('shots') or []
        vo_items = []
        acc_t = 0.0
        for s in shots_j:
            dur = max(1.5, min(30.0, float(s.get('seconds', 4))))
            txt = str(s.get('sub') or '').strip()
            if txt:
                vo_items.append({'t': acc_t + 0.15, 'loi': txt, 'ai': 'ke', 'cam': 'neutral'})
            acc_t += dur
        if not vo_items and isinstance(job.get('captions'), list):
            caps = [str(c).strip() for c in job['captions'] if isinstance(c, str) and str(c).strip()]
            if caps:
                step_t = T / float(len(caps))
                for ci, txt in enumerate(caps):
                    vo_items.append({'t': ci * step_t + 0.15, 'loi': txt, 'ai': 'ke', 'cam': 'neutral'})
        if vo_items:
            try:
                vo_giong, _ = D.doc_giong(
                    [{'loi': x['loi'], 'ai': x['ai'], 'cam': x['cam']} for x in vo_items],
                    tam,
                    engine=v_eng,
                    speed=float(job.get('toc_do') or 1.0),
                    voice=voice_id,
                    acting_style=str(job.get('voice_style') or 'storyteller_pro'),
                    custom_elevenlabs_id=str(job.get('elevenlabs_voice_id') or ''),
                    lock_tone=True,
                )
                vo_noi = [{'t': x['t']} for x in vo_items]
            except Exception as e_vo:
                print('Bỏ qua lồng tiếng Anime 3D:', e_vo, flush=True)
                vo_noi, vo_giong = [], []
    w, _ = D.tron_tieng(dict(T=T, noi=vo_noi, shots=[], am=[dict(t=a, ten=b, to=c) for a, b, c in am], canh=[dict(t0=a, t1=b, amb=c) for a, b, c in canh]), vo_giong, nhac, vol, out)
    aac = os.path.join(tam, 'audio.m4a')
    IO.master_audio_to_m4a(w, aac, ff=ff, target_lufs=IO.BROADCAST_LUFS, true_peak=IO.BROADCAST_TP, lra=IO.BROADCAST_LRA, bitrate=IO.BROADCAST_AUDIO_BITRATE, channels=IO.BROADCAST_AUDIO_CHANNELS, sr=IO.BROADCAST_SR)
    out_vid = f'{out}/video.mp4'
    IO.mux_broadcast_mp4(f'{out}/hinh.mp4', aac, out_vid, ff=ff, audio_already_m4a=True)
    if job and (job.get('watermark') or {}).get('enabled') and not wm_info:
        IO.apply_video_watermark(out_vid, job.get('watermark'), ff=ff, width=1080, height=1920)
    info = IO.build_standard_info({'ok': True, 'loai': 'anime', 'title': title, 'seconds': round(T, 1), 'file': _slug(title) + '.mp4', 'scene': (job or {}).get('scene', src), 'phut_dung': round((time.time() - t0) / 60, 1)}, engine='anime', job=job or {}, out_mp4_path=out_vid, expected_w=1080, expected_h=1920)
    json.dump(info, open(f'{out}/info.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('xong', info, flush=True)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        if len(sys.argv) > 2 and sys.argv[1] != '--phan':
            out_dir = sys.argv[2]
            os.makedirs(out_dir, exist_ok=True)
            saved = None
            try:
                if sys.argv[1].endswith('.json') and os.path.isfile(sys.argv[1]):
                    saved = json.load(open(sys.argv[1], encoding='utf-8'))
            except Exception:
                pass
            err_info = {'ok': False, 'loai': 'anime', 'error': str(e)[:400]}
            if saved is not None:
                err_info['job'] = saved
            json.dump(err_info, open(os.path.join(out_dir, 'info.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        sys.exit(1)
