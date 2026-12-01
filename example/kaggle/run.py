# Kaggle: render the Synthetic launch film (wide 1920x1080 and tall 1080x1920) frame by frame.
# Same approach as the pitch-video skill: headless Chromium calls seek(t) for every frame and pipes JPEGs to ffmpeg.
import asyncio, glob, os, shutil, subprocess, time

def sh(cmd):
    print('$', cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True)

sh('apt-get -qq update >/dev/null && apt-get -qq install -y ffmpeg >/dev/null 2>&1 || true')
sh('pip install -q playwright && python -m playwright install --with-deps chromium >/dev/null 2>&1')
src = os.path.dirname(glob.glob('/kaggle/input/**/index.html', recursive=True)[0])
site = '/tmp/site'
shutil.copytree(src, site)
from playwright.async_api import async_playwright

FPS = 30
# GPU encode when the Kaggle GPU has NVENC, else x264.
enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18']
try:
    subprocess.run('ffmpeg -v error -f lavfi -i color=black:s=256x256:d=0.2 -c:v h264_nvenc -f null -', shell=True, check=True)
    enc = ['-c:v', 'h264_nvenc', '-preset', 'p6', '-rc', 'vbr', '-cq', '19', '-b:v', '0']
    print('using h264_nvenc', flush=True)
except Exception:
    print('nvenc not available, using libx264', flush=True)

async def render(tall):
    w, h = (1080, 1920) if tall else (1920, 1080)
    out = f'/kaggle/working/synthetic-launch{"-vertical" if tall else ""}.mp4'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg = await b.new_page(viewport={'width': w, 'height': h})
        await pg.goto('file://' + site + '/index.html' + ('?tall=1' if tall else ''))
        await pg.wait_for_timeout(3000)
        await pg.evaluate('document.fonts.ready')
        total = await pg.evaluate('TOTAL')
        n = int(total * FPS)
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
                               '-i', f'{site}/assets/audio/soundtrack.wav', *enc, '-pix_fmt', 'yuv420p',
                               '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        t0 = time.time()
        for i in range(n):
            await pg.evaluate(f'seek({i / FPS})')
            ff.stdin.write(await pg.screenshot(type='jpeg', quality=95))
            if i % 300 == 0:
                print(f'{"tall" if tall else "wide"} {i}/{n} {time.time() - t0:.0f}s', flush=True)
        ff.stdin.close(); ff.wait()
        for T in [1, 8, 20, 27, 33, 45, 53, 60, 65]:
            await pg.evaluate(f'seek({T})')
            await pg.screenshot(path=f'/kaggle/working/check_{"tall" if tall else "wide"}_{T}.png')
        await b.close()

async def main():
    await asyncio.gather(render(False), render(True))

asyncio.run(main())
sh('ls -la /kaggle/working')
