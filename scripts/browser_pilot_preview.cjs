// Regression: editing pilot CSV invalidates an already computed preview.
const assert = require('node:assert/strict');
const path = require('node:path');
const os = require('node:os');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const puppeteer = require(process.env.VT_PUPPETEER_MODULE || 'puppeteer');

const root = path.resolve(__dirname, '..');
const port = 18861;
const base = `http://127.0.0.1:${port}`;
const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'vt-pilot-preview-'));
const server = spawn(process.env.VT_PYTHON || 'python',
  ['-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', String(port)],
  {cwd: path.join(root, 'services/api'),
    env: {...process.env, VENTURETWIN_DB: path.join(temp, 'demo.sqlite3'), VENTURETWIN_ENABLE_OVERPASS: '0'},
    stdio: 'ignore', windowsHide: true});
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));

(async () => {
  let browser;
  try {
    let ready = false;
    for (let i = 0; i < 80; i++) {
      try { if ((await fetch(base + '/health')).ok) { ready = true; break; } } catch (_) {}
      await sleep(250);
    }
    assert(ready, 'Local API did not start');
    browser = await puppeteer.launch({headless: true,
      executablePath: process.env.VT_CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe',
      args: ['--no-sandbox']});
    const page = await browser.newPage();
    await page.goto(base + '/');
    await page.click('[data-tab="evidence"]');
    await page.click('[data-action="preview"]');
    await page.waitForFunction(() => !!S.preview && !busy);
    assert(await page.$('[data-action="apply"]'), 'Validated CSV should offer Apply');

    await page.$eval('#pilotText', node => {
      node.value += '\n2026-11-06,15,1,synthetic';
      node.dispatchEvent(new Event('change', {bubbles: true}));
    });
    const state = await page.evaluate(() => ({
      preview: !!S.preview,
      apply: !!document.querySelector('[data-action="apply"]'),
      csvUpdated: S.csv.endsWith('2026-11-06,15,1,synthetic'),
    }));
    assert.deepEqual(state, {preview: false, apply: false, csvUpdated: true});
    console.log('PASS pilot edit clears stale preview and Apply action');
  } finally {
    if (browser) await browser.close();
    server.kill();
    fs.rmSync(temp, {recursive: true, force: true});
  }
})().catch(error => {console.error(error); process.exitCode = 1;});
