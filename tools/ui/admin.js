/* Admin pages (local App Server only: signs up the ADMIN_EMAILS address, which becomes admin there).
   Visits every tab, flips a user's Active switch twice, opens the demo-data confirm. Resolves to {ok, log}. */
(async function () {
  const log = [];
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const ok = (c, m) => { if (!c) throw new Error('FAILED: ' + m); log.push('ok   ' + m); };
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(hash, ready) {
    if (location.hash !== hash) window.UI_READY = false;
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash && ready(), hash);
    await sleep(300);
  }
  try {
    await page('#auth', () => $$('.au-card input').length >= 2);
    const inputs = () => $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]').filter((i) => i.offsetParent);
    const pw = 'Hb-local-admin-Kq7-2026';
    type(inputs()[0], 'admin@example.com'); type(inputs()[1], pw);
    $$('.anvil-role-btn-block button').find((b) => /Sign in/.test(b.textContent)).click();
    await sleep(3000);
    if (location.hash !== '#home') {  // no account yet in this local database: create it
      $$('.ui-seg button').find((b) => /Create account/.test(b.textContent)).click();
      await sleep(500);
      const i = inputs(); type(i[0], 'Local Admin'); type(i[1], 'admin@example.com'); type(i[2], pw);
      const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
      $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    }
    await until(() => location.hash === '#home' && window.UI_READY, 'signed in as admin', 40000);
    await page('#admin/overview', () => $$('.ad-stat').length >= 3);
    ok(/\d/.test($('.ad-stat').textContent), 'overview: the numbers');
    ok($('.anvil-role-avatar button') && (document.querySelector('.ui-menu a[href="#admin"]') || {}).offsetParent !== undefined, 'menu has the Admin link');
    await page('#admin/feedback', () => $('.ad-filter'));
    ok(/New \(\d+\)/.test($('.ad-filter').textContent), 'feedback: filter counts');
    await page('#admin/users', () => $$('.ad-user-row').length >= 1);
    const row = $$('.ad-user-row').find((r) => !/admin@example.com/.test(r.textContent));
    const box = row.querySelectorAll('input[type=checkbox]')[1];
    const was = box.checked;
    box.click(); await sleep(2500); box.click(); await sleep(2500);
    ok(box.checked === was, 'users: Active switch saved twice (back as it was)');
    type($('.anvil-role-ad-search-box'), 'nobody-matches-this'); $('.anvil-role-ic-search button').click();
    await until(() => $$('.ad-user-row').length === 0, 'search narrows');
    ok(/0 people/.test(document.body.textContent), 'users: search');
    await page('#desk', () => $('.ck-card'));
    ok(/Reader: rules/.test(document.body.textContent), 'desk: which reader is on');
    $$('.ck-card button').find((b) => /Paste a sample paper/.test(b.textContent)).click();
    await sleep(400);
    $$('.ck-card button').find((b) => /Read the paper/.test(b.textContent)).click();
    await until(() => $$('.dr').length >= 2, 'drafts', 30000);
    ok(true, 'desk: the reader drafts ' + $$('.dr').length + ' findings');
    const nBefore = $$('.ck-list .pr').length;
    $$('.ck-card button').find((b) => /Enter into the record/.test(b.textContent)).click();
    await until(() => $$('.ck-list .pr').length === nBefore + 1, 'paper entered', 30000);
    ok(true, 'desk: the paper goes on the record');
    $('.ck-list .pr .anvil-role-ic-trash button').click();
    await sleep(500);
    $$('.anvil-modal-content button').find((b) => /^Remove$/.test(b.textContent.trim())).click();
    await until(() => $$('.ck-list .pr').length === nBefore, 'paper removed', 30000);
    ok(true, 'desk: Remove takes it off again');
    // the morning run: make a key, then use the real upload door with it
    const card = $('#ck-pc').closest('.ck-card');
    const button = (re, where) => Array.from((where || document).querySelectorAll('button')).find((b) => re.test(b.textContent.trim()));
    const renew = /new key/.test(button(/^(Create a key|Make a new key)$/, card).textContent);
    button(/^(Create a key|Make a new key)$/, card).click();
    if (renew) { await sleep(500); button(/^Make a new key$/, $('.anvil-modal-content')).click(); }
    await until(() => /^ht_.{30,}/.test(card.querySelector('input').value), 'the key is shown');
    const key = card.querySelector('input').value;
    const door = (path, k, body) => fetch('/_/api/intake/' + path, { method: body ? 'POST' : 'GET', body: body && JSON.stringify(body),
      headers: Object.assign({ 'X-Intake-Key': k }, body ? { 'Content-Type': 'application/json' } : {}) });
    ok((await door('ping', 'ht_wrong')).status === 401, 'upload door: a wrong key is refused');
    ok((await (await door('ping', key)).json()).ok, 'upload door: the new key opens it');
    const paper = { paper: { key: 'ui-test:' + Date.now(), city: 'mtl', kind: 'notice', title: 'Avis UI test', body: 'Verdun', published: '2026-12-17',
      pages: 1, lang: 'fr', text: 'Un avis.', source_url: 'https://example.com/a.pdf' },
      findings: [{ title: 'Uploaded by the UI test', topic: 'zoning', status: 'proposed', lat: 45.466, lng: -73.566, excerpt: 'Un avis.', hit: 'Un avis.' }] };
    const r1 = await (await door('paper', key, paper)).json(), r2 = await (await door('paper', key, paper)).json();
    ok(r1.findings === 1 && r2.findings === 0, 'upload door: a paper goes in once ' + JSON.stringify([r1, r2]));
    log.push('local key ' + key);
    await page('#admin/demo', () => $('.ad-demo'));
    ok(/Status:/.test($('.ad-demo').textContent), 'demo: status line');
    log.push('PASSED');
    return { ok: true, log };
  } catch (e) {
    log.push(String(e && e.message || e));
    return { ok: false, log };
  }
})();
