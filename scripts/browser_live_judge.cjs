// Synthetic-only, real-browser release journey for the submitted public URL.
const assert = require('node:assert/strict');
const puppeteer = require(process.env.VT_PUPPETEER_MODULE || 'puppeteer');

const base = (process.env.VT_BASE_URL || 'https://venturetwin-demo.onrender.com').replace(/\/$/, '');
const chrome = process.env.VT_CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

async function setField(page, selector, value) {
  await page.$eval(selector, (node, next) => {
    node.value = String(next);
    node.dispatchEvent(new Event('input', {bubbles: true}));
    node.dispatchEvent(new Event('change', {bubbles: true}));
  }, value);
}

async function state(page, expression) {
  return page.evaluate(expression);
}

(async () => {
  let browser;
  const started = Date.now();
  const pageErrors = [];
  const consoleErrors = [];
  const badResponses = [];
  const simulationRuns = [];
  const timings = {};
  try {
    browser = await puppeteer.launch({headless: true, executablePath: chrome, args: ['--no-sandbox']});
    const page = await browser.newPage();
    page.on('pageerror', error => pageErrors.push(String(error)));
    page.on('console', message => {if (message.type() === 'error') consoleErrors.push(message.text())});
    page.on('request', request => {
      if (request.url().endsWith('/api/v1/simulation/run')) {
        simulationRuns.push(JSON.parse(request.postData()).runs);
      }
    });
    page.on('response', response => {
      if (response.status() >= 400 && !response.url().endsWith('/favicon.ico')) {
        badResponses.push(`${response.status()} ${response.url()}`);
      }
    });
    await page.setViewport({width: 1440, height: 900});
    await page.goto(base + '/', {waitUntil: 'domcontentloaded', timeout: 90000});
    await page.waitForSelector('.hero', {timeout: 45000});
    const firstView = await state(page, () => ({
      heroTop: document.querySelector('.hero').getBoundingClientRect().top,
      wizardTop: document.querySelector('.founder-wizard').getBoundingClientRect().top,
    }));
    assert(firstView.heroTop < firstView.wizardTop, 'Product story and demo action must precede the setup wizard');
    assert(await page.$('[data-wizard-step="0"]'), 'Founder Wizard did not render');
    assert((await state(page, () => document.querySelector('.release-scope')?.innerText || '')).includes('ULTIMATE ROADMAP'), 'Live Core scope is not visible');

    const idea = 'Synthetic coffee kiosk: ₹450000 starting capital, ₹240000 setup cost, 62 orders per day at ₹125 per order.';
    await setField(page, '#ideaText', idea);
    await page.click('[data-action="interpret"]');
    await page.waitForFunction(() => !!S.idea && !busy, {timeout: 45000});
    const interpreted = await state(page, () => S.idea);
    assert(interpreted.extracted_assumptions, 'Founder-number extraction missing');
    assert.equal(interpreted.source_type, 'unverified_hypothesis');

    await setField(page, '[data-wizard="capital"]', 450000);
    await setField(page, '[data-wizard="setup_cost"]', 240000);
    await setField(page, '[data-wizard="fixed_cost"]', 78000);
    await page.click('[data-action="wizardNext"]');
    assert(await page.$('[data-wizard-step="1"]'));
    await setField(page, '[data-wizard="daily_orders"]', 62);
    await setField(page, '[data-wizard="operating_days"]', 26);
    await setField(page, '[data-wizard="price"]', 125);
    await setField(page, '[data-wizard="variable_cost"]', 50);
    await page.click('[data-action="wizardNext"]');
    assert(await page.$('[data-wizard-step="2"]'));
    await setField(page, '[data-wizard="marketing"]', 16000);
    const forecastStart = Date.now();
    await page.click('[data-action="wizardFinish"]');
    await page.waitForFunction(() => S.tab === 'finance' && !!S.finance && !!S.sim && !busy, {timeout: 120000});
    timings.forecast_10000_ms = Date.now() - forecastStart;
    const baseline = await state(page, () => ({
      case: S.case, revenue: S.finance.monthly[0].revenue,
      profit: S.finance.monthly[0].operating_profit, lineage: S.sim.lineage,
      cash: S.finance.summary.closing_cash, runId: S.runId, runs: S.runs,
      visible: document.querySelector('main').innerText,
    }));
    assert.equal(baseline.runs, 10000);
    assert(simulationRuns.includes(10000), 'Browser never requested 10,000 simulation paths');
    assert.equal(baseline.case.daily_orders, 62);
    assert.equal(baseline.lineage.parent_run_id, null, 'First run should be a root scenario');
    assert.equal(baseline.lineage.model_version, 'core-0.1.0');
    assert(baseline.runId && baseline.visible.includes('Revenue') && baseline.visible.includes('Break-even'));
    assert(await page.$('.journey-next [data-action="openWarRoom"]'), 'Forecast did not guide the judge to the War Room');
    console.log('forecast', JSON.stringify({revenue: baseline.revenue, profit: baseline.profit, cash: baseline.cash, ms: timings.forecast_10000_ms}));

    await page.click('[data-tab="warroom"]');
    const attackStart = Date.now();
    await page.click('[data-action="attack"]');
    await page.waitForFunction(() => !!S.attack && !!S.autopsy && !!S.finance && !busy, {timeout: 120000});
    timings.attack_ms = Date.now() - attackStart;
    const stressed = await state(page, () => ({cash: S.finance.summary.closing_cash, month: S.autopsy.summary?.first_cash_shortfall_month, visible: document.querySelector('main').innerText}));
    assert.notEqual(stressed.cash, baseline.cash, 'Attack did not change modeled cash');
    assert(stressed.visible.includes('Failure') || stressed.visible.includes('Autopsy'), 'Failure explanation not visible');
    assert(await page.$('.autopsy-dependency .autopsy-node'), 'Failure autopsy dependency path did not render');
    const autopsyPath = await state(page, () => document.querySelector('.autopsy-edges')?.innerText || '');
    assert(autopsyPath.includes('Modeled dependency path') && autopsyPath.includes('Closing Cash'), 'Failure autopsy path does not identify its modeled output');
    assert(await page.$('.journey-next [data-action="rescue"]'), 'Attack did not guide the judge to rescue');
    const rescueStart = Date.now();
    await page.click('[data-action="rescue"]');
    await page.waitForFunction(() => !!S.rescue && !busy, {timeout: 120000});
    timings.rescue_ms = Date.now() - rescueStart;
    assert(await page.$('.frontier-panel'), 'Costed rescue trade-offs not visible');
    assert(await page.$('.journey-next [data-action="openEvidence"]'), 'Rescue did not guide the judge to evidence');

    await page.click('[data-tab="proof"]');
    assert((await state(page, () => document.querySelector('main').innerText)).includes('Root scenario'), 'Saved run scenario lineage is not visible');
    await page.click('[data-action="replay"]');
    await page.waitForFunction(() => S.tab === 'warroom' && !!S.finance && !busy, {timeout: 60000});

    await page.click('[data-tab="evidence"]');
    await page.click('[data-action="preview"]');
    await page.waitForFunction(() => !!S.preview && !busy, {timeout: 45000});
    const beforeEvidence = await state(page, () => S.case.daily_orders);
    await page.click('[data-action="apply"]');
    await page.waitForFunction(() => !!S.update && !!S.priorities && !!S.missions && !busy, {timeout: 60000});
    const afterEvidence = await state(page, () => S.case.daily_orders);
    assert.notEqual(afterEvidence, beforeEvidence, 'Synthetic pilot did not revise demand');
    assert.equal(await state(page, () => S.finance), null, 'Evidence retained stale forecast');
    assert(await page.$('.journey-next [data-action="openProof"]'), 'Evidence did not guide the judge to proof');

    await page.click('[data-tab="proof"]');
    await page.click('[data-action="proof"]');
    await page.waitForFunction(() => !!S.proof && !busy, {timeout: 60000});
    await page.click('[data-action="verify"]');
    await page.waitForFunction(() => !!S.verification && !busy, {timeout: 60000});
    assert.equal(await state(page, () => S.verification.valid), true);
    const reportResponse = page.waitForResponse(response => response.url().endsWith('/api/v1/reports'), {timeout: 60000});
    await page.click('[data-action="report"]');
    assert.equal((await reportResponse).status(), 200, 'Report API failed');
    await page.waitForFunction(() => !busy, {timeout: 60000});

    const mobile = await browser.newPage();
    mobile.on('pageerror', error => pageErrors.push('mobile: ' + String(error)));
    mobile.on('console', message => {if (message.type() === 'error') consoleErrors.push('mobile: ' + message.text())});
    await mobile.setViewport({width: 390, height: 844, isMobile: true, deviceScaleFactor: 1});
    await mobile.goto(base + '/', {waitUntil: 'domcontentloaded', timeout: 90000});
    await mobile.waitForSelector('.hero', {timeout: 45000});
    const width = await state(mobile, () => ({content: document.documentElement.scrollWidth, viewport: innerWidth}));
    assert(width.content <= width.viewport + 1, `Mobile horizontal overflow: ${JSON.stringify(width)}`);
    await mobile.click('#mobile-nav-toggle');
    assert(await mobile.$('[data-tab="finance"]'), 'Mobile navigation did not open');

    assert.deepEqual(pageErrors, [], 'Browser JavaScript errors');
    assert.deepEqual(consoleErrors, [], 'Browser console errors');
    assert.deepEqual(badResponses, [], 'Unexpected HTTP errors');

    const demoContext = await browser.createBrowserContext();
    const demoPage = await demoContext.newPage();
    demoPage.on('pageerror', error => pageErrors.push('demo: ' + String(error)));
    demoPage.on('console', message => {if (message.type() === 'error') consoleErrors.push('demo: ' + message.text())});
    await demoPage.goto(base + '/', {waitUntil: 'domcontentloaded', timeout: 90000});
    await demoPage.waitForSelector('.hero', {timeout: 45000});
    await demoPage.click('[data-action="startDemo"]');
    await demoPage.waitForFunction(() => S.tab === 'finance' && !!S.finance && !!S.sim && !busy, {timeout: 120000});
    assert((await state(demoPage, () => document.querySelector('main').innerText)).includes('Revenue'));
    const initialDemo = await state(demoPage, () => ({price: S.case.price, revenue: S.finance.monthly[0].revenue, runId:S.runId}));
    await setField(demoPage, '[data-case="price"]', 0);
    assert.equal(await state(demoPage, () => S.case.price), initialDemo.price, 'Invalid price changed the model');
    await setField(demoPage, '[data-case="price"]', 130);
    assert.equal(await state(demoPage, () => S.finance), null, 'Edited price retained a stale forecast');
    await demoPage.click('[data-action="forecast"]');
    await demoPage.waitForFunction(() => !!S.finance && !busy, {timeout: 120000});
    assert.notEqual(await state(demoPage, () => S.finance.monthly[0].revenue), initialDemo.revenue);
    assert.equal(await state(demoPage, () => S.sim.lineage.parent_run_id), initialDemo.runId, 'Updated scenario did not link to its prior saved run');
    await demoContext.close();

    assert.deepEqual(pageErrors, [], 'Browser JavaScript errors after demo rerun');
    assert.deepEqual(consoleErrors, [], 'Browser console errors after demo rerun');

    console.log('PASS live judge journey', JSON.stringify({
      revision: await page.evaluate(async () => (await (await fetch('/health')).json()).source_revision),
      timing_ms: timings, evidence_orders: [beforeEvidence, afterEvidence],
      mobile_width: width, total_ms: Date.now() - started,
      page_errors: pageErrors.length, console_errors: consoleErrors.length,
      bad_responses: badResponses.length,
    }));
  } finally {
    if (browser) await browser.close();
  }
})().catch(error => {console.error(error); process.exitCode = 1});
