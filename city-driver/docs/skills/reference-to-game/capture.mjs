// Capture one frame of the city-driver build and print its style log.
//
//   npm i puppeteer-core          # once, anywhere on NODE_PATH
//   node capture.mjs 'file:///.../city-driver/index.html?style=raw' raw
//
// Writes <label>.jpg beside this script, from the canvas inside a
// requestAnimationFrame so the HUD is not baked in. Software GL is required:
// without it the canvas comes back empty and every frame is identical black.

import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const [url, label = 'frame', settle = '4500'] = process.argv.slice(2);
if (!url) {
  console.error('usage: node capture.mjs <url> [label] [settle-ms]');
  process.exit(2);
}

let puppeteer;
try {
  puppeteer = (await import('puppeteer-core')).default;
} catch {
  console.error('puppeteer-core is not installed: npm i puppeteer-core');
  process.exit(2);
}

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME || '/usr/bin/google-chrome',
  headless: 'new',
  args: [
    '--enable-unsafe-swiftshader',
    '--use-gl=angle',
    '--use-angle=swiftshader',
    '--no-sandbox',
    '--hide-scrollbars',
    '--mute-audio',
    '--allow-file-access-from-files',
  ],
});

const page = await browser.newPage();
await page.setViewport({ width: 560, height: 900 });
const errors = [];
page.on('pageerror', (e) => errors.push(e.message));

await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 90000 });
await new Promise((r) => setTimeout(r, 2500));
const clicked = await page.evaluate(() => {
  const b = [...document.querySelectorAll('button')].find((x) => /play/i.test(x.textContent || ''));
  if (b) b.click();
  return !!b;
});
await new Promise((r) => setTimeout(r, Number(settle)));

const frame = await page.evaluate(
  () =>
    new Promise((r) =>
      requestAnimationFrame(() => {
        const c = document.querySelector('canvas');
        r(c ? { jpeg: c.toDataURL('image/jpeg', 0.85), w: c.width, h: c.height } : null);
      })
    )
);
const log = await page.evaluate(() => (window.__ncNpcLog || []).filter((l) => /style|colosseum|arena/i.test(String(l))));

if (frame) {
  const out = join(dirname(fileURLToPath(import.meta.url)), `${label}.jpg`);
  writeFileSync(out, Buffer.from(frame.jpeg.split(',')[1], 'base64'));
  console.log(`wrote ${out} (${frame.w}x${frame.h})`);
} else {
  console.log('no canvas: the page did not reach Play, or GL is unavailable');
}
console.log(JSON.stringify({ clickedPlay: clicked, pageErrors: errors.slice(0, 5), log }, null, 1));
await browser.close();
