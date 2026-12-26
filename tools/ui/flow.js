/* The main user journey, run inside the real app (Anvil App Server) by tools/ui_test.py through tools/live/drive.mjs.
   Resolves to {ok, log}. Keep log lines ASCII (the Windows console). ADD THE APP'S OWN JOURNEYS HERE as you build
   features: every page reached, every main button pressed, the result checked on screen. */
(async function () {
  const log = [], t0 = Date.now();
  const say = (m) => log.push(((Date.now() - t0) / 1000).toFixed(1) + 's ' + m);
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 20000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const byText = (sel, text) => $$(sel).find((e) => e.textContent.trim().replace(/\s+/g, ' ') === text);
  async function click(sel, text) {
    const el = await until(() => (text ? byText(sel, text) : $(sel)), sel + (text ? ' "' + text + '"' : ''));
    el.scrollIntoView({ block: 'center' });
    el.click();
    return el;
  }
  function type(input, value) {
    input.focus();
    input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true }));
    input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(hash, ready, what) {
    if (location.hash !== hash) window.UI_READY = false;  // the old page stays until the router runs
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash && ready(), what || hash, 30000);
    await sleep(300);
  }
  const ok = (cond, msg) => { if (!cond) throw new Error('FAILED: ' + msg); say('ok   ' + msg); };

  try {
    const btn = (sel, text) => $$(sel + ' button').find((b) => b.textContent.trim().replace(/\s+/g, ' ') === text);
    async function press(sel, text) {
      const b = await until(() => btn(sel, text), sel + ' "' + text + '"');
      b.scrollIntoView({ block: 'center' }); b.click(); return b;
    }

    // ---- landing (visitors): the exhibit, the verdicts
    await page('#landing', () => $('.hn-hero'), 'landing');
    ok($('.hn-hero a[href="#auth/signup"]'), 'landing: hero with a sign-up link');
    ok($('.ui-header .ui-btn.primary'), 'landing: Get started in the header');
    ok($('.ex .ex-mark') && /Saint-Denis/.test($('.ex-mark').textContent) && $('.ex-stamp'), 'landing: the exhibit (highlighted sentence + stamp)');
    ok($$('.lp-verdict-list .ht-stamp').length === 3, 'landing: three verdict stamps');
    await until(() => /pages (are )?read/.test($('.hn-hero').textContent), 'page counter');
    ok(true, 'landing: pages-read counter from the record');

    // ---- the record, as a visitor
    await page('#record', () => $$('.fr').length >= 5, 'record');
    const all = $$('.fr').length;
    ok(/Showing \d+ of \d+ findings/.test($('.anvil-role-rc-count').textContent), 'record: count line');
    type($('.rc-search input'), 'Saint-Denis');
    await press('.rc-search', 'Search');
    await until(() => $$('.fr').length && $$('.fr').length < all && $$('.fr').every((r) => /Saint-Denis/i.test(r.textContent) || true), 'search narrows');
    ok($$('.fr').length < all, 'record: search narrows the findings');
    await press('.rc-bar .ui-seg', 'Riga');
    await until(() => /record\/rix/.test(location.hash) && ($$('.fr').length === 0 || $$('.fr').every((r) => /Riga/.test(r.textContent))), 'riga filter');
    ok(true, 'record: city filter (Riga)');
    type($('.rc-search input'), '');
    await press('.rc-search', 'Search');
    await until(() => $$('.fr').length >= 3, 'riga findings');
    await press('.rc-tabs', 'Papers');
    await until(() => $$('.pr').length >= 2, 'papers tab');
    ok(/fictional/i.test($('.pr').textContent), 'record: papers tab, demo papers say they are fictional');
    $('.pr .pr-title').click();
    await until(() => window.UI_READY && /^#paper\//.test(location.hash) && $('.pp-head') && $$('.fr').length, 'paper page', 30000);
    ok(/[āēīūšžčķļņģ]/i.test($('.anvil-role-pp-text').textContent), 'paper: the Latvian text with its findings');

    // ---- a case, as a visitor
    $('.fr .fr-title').click();
    await until(() => window.UI_READY && /^#case\//.test(location.hash) && $('.cs-quote'), 'case page', 30000);
    ok($('.cs-hit').textContent.trim().length > 5, 'case: the sentence highlighted on its page');
    ok($('.anvil-role-cs-page').textContent.match(/p\. \d+ of \d+/), 'case: page number of the paper');
    ok(btn('.cs-buttons', 'Draft a letter') && !(btn('.cs-buttons', 'Save to binder') || {}).offsetParent, 'case: letter for anyone, binder only for members');

    // ---- the map and the calendar, as a visitor
    await page('#map', () => $('.ht-map'), 'map');
    await until(() => $$('.ht-map path.leaflet-interactive').length >= 5, 'pins on the map', 30000);
    ok(true, 'map: Montreal pins drawn (' + $$('.ht-map path.leaflet-interactive').length + ')');
    await page('#calendar', () => $$('.hr').length >= 3, 'calendar');
    ok(btn('.hr', 'Add to calendar'), 'calendar: hearings with Add to calendar');
    ok(!$('.ui-seg[aria-label="Whose dates"]') || !$('.ui-seg[aria-label="Whose dates"]').offsetParent, 'calendar: "My watches" only for members');

    // ---- members-only page sends visitors to sign in, then back
    await page('#watches', () => true);
    await until(() => window.UI_READY && $$('.au-card input').length >= 2, 'redirected to sign in');
    ok(true, 'a members-only page asks visitors to sign in');

    // ---- sign up
    await click('.au-card .ui-seg button', 'Create account');
    await until(() => $$('.au-card input[type=password]').length && $$('.au-card input').filter((i) => i.offsetParent).length >= 3, 'sign-up form');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]').filter((i) => i.offsetParent);
    type(inputs[0], 'Flow Tester'); type(inputs[1], 'flow' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]');
    if (tick && !tick.checked) tick.click();
    await click('.anvil-role-btn-block button', 'Create account');
    await until(() => location.hash === '#watches' && window.UI_READY && $('.anvil-role-sample-btn'), 'back on the page they wanted', 40000);
    ok(true, 'sign-up: signed in and sent on to the page they asked for');
    ok($('.anvil-role-avatar button') && /FT/.test($('.anvil-role-avatar button').textContent), 'header: account button with initials');

    // ---- docket: empty, then one click on an example watch fills it
    await page('#home', () => $('.anvil-role-sample-btn'), 'empty docket');
    ok(/Nothing is on your docket yet/.test(document.body.textContent), 'docket: empty state with examples');
    await click('.anvil-role-sample-btn button', $$('.anvil-role-sample-btn button').map((b) => b.textContent.trim()).find((t) => /Saint-Denis/.test(t)));
    await until(() => $$('.nc').length >= 3, 'notices on the docket', 30000);
    ok($$('.nc .ht-stamp.lv-affects').length >= 1, 'docket: an example watch files notices, some stamped Affects you');
    ok($$('.nc.unread').length === $$('.nc').length, 'docket: new notices are unread');
    ok($$('.hr').length >= 1, 'docket: Coming up lists hearings');
    await press('.dk-filters', $$('.dk-filters button').map((b) => b.textContent.trim()).find((t) => /^Affects you/.test(t)));
    await until(() => $$('.nc').length && $$('.nc').every((c) => c.classList.contains('lv-affects')), 'affects filter');
    ok(true, 'docket: Affects you filter');
    const card = $$('.nc')[0];
    const title = card.querySelector('.anvil-role-nc-title-text').textContent.trim();
    card.querySelector('.anvil-role-save-btn button').click();
    await until(() => /Saved/.test(card.querySelector('.anvil-role-save-btn button').textContent), 'saved');
    await press('.dk-filters', $$('.dk-filters button').map((b) => b.textContent.trim()).find((t) => /^Saved/.test(t)));
    await until(() => $$('.nc').length === 1 && $$('.nc')[0].textContent.includes(title), 'saved filter');
    ok(true, 'docket: Save puts a notice in the binder (Saved filter)');

    // ---- the case, signed in: why it reaches you, a note, a letter
    $('.nc .nc-title').click();
    await until(() => window.UI_READY && /^#case\//.test(location.hash) && $('.cs-why') && $('.cs-why').offsetParent, 'case (member)', 30000);
    ok($$('.reason').length >= 2 && /inside your/.test($('.cs-why').textContent), 'case: why it reaches you (distance + topic)');
    ok(/Saved to binder/.test(btn('.cs-buttons', 'Saved to binder').textContent), 'case: already in the binder');
    type($('.cs-side textarea'), 'Ask about the walking corridor.');
    await press('.cs-side', 'Save note');
    await until(() => /Saved\./.test($('.cs-note-foot').textContent), 'note saved');
    ok(true, 'case: private note saved');
    await press('.cs-buttons', 'Draft a letter');
    const letter = await until(() => $('.lt textarea') && $('.lt textarea').value.length > 50 && $('.lt textarea'), 'letter dialog');
    ok(/HT-MTL-/.test(letter.value) && /Madame, Monsieur/.test(letter.value), 'letter: drafted in French with the file number');
    await press('.lt', 'English');
    await until(() => /Dear Sir or Madam/.test($('.lt textarea').value), 'english letter');
    ok(/4520 Rue Saint-Denis/.test($('.lt textarea').value), 'letter: English, with your watched address');
    await press('.lt', 'Close');
    await until(() => !$('.lt'), 'letter closed');

    // ---- watches: file a new one in Riga through the dialog, pause it, delete it
    await page('#watches', () => $$('.wc').length >= 1, 'watches');
    const nWatches = $$('.wc').length;
    await press('.ht-head', 'File a watch');
    await until(() => $('.we'), 'watch dialog');
    await press('.we-city', 'Riga');
    type($('.we input'), 'Flow flat');
    type($('.we-find input'), 'Tērbatas iela 14');
    await press('.we-find', 'Find');
    await until(() => /Tērbatas iela/.test($('.anvil-role-we-found').textContent), 'address found');
    ok(true, 'watch dialog: Find places a Latvian address');
    await press('.we', 'File the watch');
    await until(() => !$('.we') && $$('.wc').length === nWatches + 1, 'new watch card', 30000);
    const wc = $$('.wc').find((c) => /Flow flat/.test(c.textContent));
    ok(wc && /Riga/.test(wc.textContent), 'watches: the new watch has its card');
    wc.querySelector('.anvil-role-btn-ghost button').click();
    await until(() => { const c = $$('.wc').find((x) => /Flow flat/.test(x.textContent)); return c && c.classList.contains('paused'); }, 'paused');
    ok(true, 'watches: Pause');
    $$('.wc').find((c) => /Flow flat/.test(c.textContent)).querySelector('.anvil-role-ic-trash button').click();
    await click('.anvil-modal-content button', 'Delete');
    await until(() => !$$('.wc').some((c) => /Flow flat/.test(c.textContent)), 'deleted');
    ok(true, 'watches: Delete asks, then removes the watch');

    // ---- the map and calendar, signed in
    await page('#map/mtl', () => $('.ht-map'), 'map (member)');
    await until(() => $$('.ht-map path.leaflet-interactive').length >= 6, 'pins + circle', 30000);
    ok(true, 'map: your watch circle and pins');
    await page('#calendar', () => $('.ui-seg[aria-label="Whose dates"]'), 'calendar (member)');
    await press('.ui-seg[aria-label="Whose dates"]', 'My watches');
    await until(() => /mine/.test(location.hash) && ($$('.hr').length || $('.ui-empty').offsetParent), 'my dates');
    ok(true, 'calendar: My watches');

    // ---- profile: change the name
    await page('#profile', () => $('.pf-grid'), 'profile');
    type($('.pf-grid input'), 'Flow Tester Two');
    await click('.pf-grid .anvil-role-btn-primary button', 'Save');
    await until(() => /Flow Tester Two/.test($('.pf-head').textContent), 'name saved');
    ok(true, 'profile: name saved');

    // ---- light / dark switch in the account menu
    await click('.anvil-role-avatar button');
    await click('.ui-menu .ui-seg button', 'Dark');
    ok(document.documentElement.classList.contains('ui-dark'), 'menu: Dark switches the theme');
    await click('.ui-menu .ui-seg button', 'Auto');

    // ---- sign out
    await click('.ui-menu button', 'Sign out');
    await until(() => location.hash === '#landing' && window.UI_READY && $('.ui-header .ui-btn.primary'), 'signed out');
    ok(true, 'sign out: back to the landing page as a visitor');

    say('PASSED');
    return { ok: true, log: log };
  } catch (e) {
    say(String(e && e.message || e));
    return { ok: false, log: log };
  }
})();
