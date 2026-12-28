"""Kiểu phim anime 3D WebGL2: mọi hình vẽ bằng code (nguoi3d.js, phong.js, canh*.js).
python anime/dung.py <tên phim|job.json> <thư mục ra>             -> video.mp4 + bia.jpg + info.json
python anime/dung.py <tên phim|job.json> <thư mục ra> xem 1 3 5   -> xem.jpg (chụp thử vài giây)"""
import base64, io, json, os, re, subprocess, sys, time, unicodedata
O = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(O, '..', 'ke_chuyen'))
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

def main():
    t0 = time.time()
    src, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    FPS = 24
    is_job = src.endswith('.json') and os.path.isfile(src)
    job = json.load(open(src, encoding='utf-8')) if is_job else None
    ff = _ffmpeg()
    os.environ['FFMPEG'] = ff

    with sync_playwright() as p:
        a = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files', '--force-color-profile=srgb']
        try:
            b = p.chromium.launch(args=a)
        except Exception:
            b = p.chromium.launch(args=a, channel='chrome')
        pg = b.new_page()
        loi = []
        pg.on('pageerror', lambda e: loi.append(str(e)))
        pg.goto('file:///' + os.path.join(O, 'xem.html').replace('\\', '/'))
        if job:
            T = pg.evaluate('c=>napCustom(c)', job)
        else:
            T = pg.evaluate('t=>nap(t)', src)
        anh = lambda t: base64.b64decode(pg.evaluate("t=>ve(t).toDataURL('image/jpeg',.93)", t).split(',')[1])
        if len(sys.argv) > 3 and sys.argv[3] == 'xem':
            from PIL import Image
            ts = [float(x) for x in sys.argv[4:]] or [T * 0.2, T * 0.5, T * 0.8]
            I = [Image.open(io.BytesIO(anh(t))).resize((540, 960), Image.LANCZOS) for t in ts]
            S = Image.new('RGB', (540 * len(I), 960))
            for i, m in enumerate(I):
                S.paste(m, (540 * i, 0))
            S.save(f'{out}/xem.jpg', quality=90)
            print('ERRORS:', loi)
            assert not loi, loi
            return
        # save cover
        open(f'{out}/bia.jpg', 'wb').write(anh(min(T * 0.5, max(0.5, T - 0.5))))
        f = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', '-crf', '20', '-preset', 'superfast', f'{out}/hinh.mp4'], stdin=subprocess.PIPE)
        n = int(T * FPS)
        for i in range(0, n, 12):
            batch = pg.evaluate("([a,b,fps])=>{const r=[];for(let i=a;i<b;i++)r.push(ve(i/fps).toDataURL('image/jpeg',.88));return r}", [i, min(n, i + 12), FPS])
            for u in batch:
                f.stdin.write(base64.b64decode(u.split(',')[1]))
            if i % 48 == 0:
                print(i, n, round(time.time() - t0), flush=True)
        f.stdin.close()
        assert f.wait() == 0 and not loi, loi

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
    w, _ = D.tron_tieng(dict(T=T, noi=[], shots=[], am=[dict(t=a, ten=b, to=c) for a, b, c in am], canh=[dict(t0=a, t1=b, amb=c) for a, b, c in canh]), [], nhac, vol, out)
    subprocess.run([ff, '-v', 'error', '-y', '-i', f'{out}/hinh.mp4', '-i', w, '-map', '0:v', '-map', '1:a', '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '44100', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-c:v', 'copy', '-movflags', '+faststart', f'{out}/video.mp4'], check=True)
    info = {'ok': True, 'loai': 'anime', 'title': title, 'seconds': round(T, 1), 'file': _slug(title) + '.mp4', 'scene': (job or {}).get('scene', src), 'phut_dung': round((time.time() - t0) / 60, 1)}
    json.dump(info, open(f'{out}/info.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('xong', info)

if __name__ == '__main__':
    main()
