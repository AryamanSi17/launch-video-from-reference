// Preview frames: node shot.js <outdir> <tall 0|1> <scale> t1 t2 ...
// Needs puppeteer-core (any install) and Chrome. Low-res check frames only; the real render runs on Kaggle.
const path = require('path');
const p = require(process.env.PUPPETEER || 'puppeteer-core');
(async () => {
  const [out, tall, scale, ...ts] = process.argv.slice(2);
  const T = tall === '1';
  const b = await p.launch({ executablePath: process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new', args: ['--allow-file-access-from-files'] });
  const pg = await b.newPage();
  await pg.setViewport({ width: T ? 1080 : 1920, height: T ? 1920 : 1080, deviceScaleFactor: +scale });
  pg.on('pageerror', e => console.log('PAGE ERROR', e.message));
  await pg.goto('file://' + path.resolve(__dirname, 'index.html') + (T ? '?tall=1' : ''));
  await pg.evaluate('document.fonts.ready');
  await new Promise(r => setTimeout(r, 800));
  for (const t of ts) {
    await pg.evaluate(`seek(${t})`);
    await pg.screenshot({ path: `${out}/${T ? 'tall' : 'wide'}_${String(t).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 80 });
  }
  await b.close();
})();
