const assert = require('node:assert/strict');
const puppeteer = require(process.env.VT_PUPPETEER_MODULE || 'puppeteer');
const base = (process.env.VT_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

(async () => {
  const browser = await puppeteer.launch({headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--no-sandbox']});
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    await page.goto(base + '/');
    await page.waitForSelector('[data-tab="evidence"]');
    await page.click('[data-tab="evidence"]');
    await page.click('[data-action="missions"]');
    await page.waitForFunction(() => !!S.missions && !busy);
    assert((await page.evaluate(() => document.querySelector('#page').innerText)).includes('0 user-entered record(s)'));
    await page.$eval('[data-observation="metric"]', node => {node.value = 'Synthetic report journey orders'; node.dispatchEvent(new Event('input', {bubbles: true}));});
    await page.$eval('[data-observation="observed_value"]', node => {node.value = '35'; node.dispatchEvent(new Event('input', {bubbles: true}));});
    await page.$eval('[data-observation="method"]', node => {node.value = 'Fictional browser journey sample'; node.dispatchEvent(new Event('input', {bubbles: true}));});
    await page.$eval('[data-observation="source_note"]', node => {node.value = 'Synthetic test record; not observed customer data'; node.dispatchEvent(new Event('input', {bubbles: true}));});
    await page.click('[data-action="saveObservation"]');
    await page.waitForFunction(() => S.obsLoaded && S.observations.length === 1 && !busy);
    assert((await page.evaluate(() => document.querySelector('#page').innerText)).includes('1 user-entered record(s), 1 reported samples'));
    await page.click('[data-tab="proof"]');
    let responsePromise = page.waitForResponse(r => r.url().endsWith('/api/v1/reports'));
    await page.click('[data-action="report"]');
    let response = await responsePromise;
    assert.equal(response.status(), 200);
    const report = await response.text();
    for (const detail of ['Synthetic report journey orders', '35.0', 'orders/day', 'Fictional browser journey sample', 'Synthetic test record; not observed customer data', 'synthetic_fixture']) assert(report.includes(detail), `Report missing ${detail}`);
    await page.waitForFunction(() => !busy);
    await page.click('[data-tab="finance"]');
    await page.$eval('[data-case="price"]', node => {node.value = String(Number(node.value) + 1); node.dispatchEvent(new Event('change', {bubbles: true}));});
    await page.click('[data-tab="evidence"]');
    await page.click('[data-action="missions"]');
    await page.waitForFunction(() => !!S.missions && !busy);
    assert((await page.evaluate(() => document.querySelector('#page').innerText)).includes('0 user-entered record(s)'));
    await page.click('[data-tab="proof"]');
    responsePromise = page.waitForResponse(r => r.url().endsWith('/api/v1/reports'));
    await page.click('[data-action="report"]');
    response = await responsePromise;
    assert.equal(response.status(), 200);
    assert(!(await response.text()).includes('Synthetic report journey orders'));
    assert.deepEqual(errors, []);
    console.log('PASS observation -> report -> changed case isolation');
  } finally { await browser.close(); }
})().catch(error => {console.error(error); process.exitCode = 1;});
