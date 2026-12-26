/* For screenshots of member pages: sign up a fresh account and add one item. Resolves to window.SEED.
   Extend it so every member page has something to show (the app's own main objects). */
(async function () {
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  try {
    if (location.hash !== '#auth/signup') window.UI_READY = false;
    location.hash = '#auth/signup';
    await until(() => window.UI_READY && $$('.au-card input').length >= 3, 'sign-up');
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Sam Rivera'); type(inputs[1], 'shots' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const tick = $('.au-card input[type=checkbox]'); if (tick && !tick.checked) tick.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'home', 60000);
    // two example watches (a restaurant in Montreal, a hotel in Riga) so the docket, map and watches have content
    await until(() => $$('.anvil-role-sample-btn button').length, 'examples');
    $$('.anvil-role-sample-btn button').find((x) => /Saint-Denis/.test(x.textContent)).click();
    await until(() => $$('.nc').length, 'notices', 30000);
    window.UI_READY = false; location.hash = '#watches';
    await until(() => window.UI_READY && $$('.wc').length && $$('.anvil-role-sample-btn button').length, 'watches');
    const hotel = $$('.anvil-role-sample-btn button').find((x) => /Vecr/.test(x.textContent));
    if (hotel) { hotel.click(); await until(() => $$('.wc').length >= 2, 'second watch', 30000); }
    window.UI_READY = false; location.hash = '#home';
    await until(() => window.UI_READY && $$('.nc').length, 'docket', 30000);
    // a client with two addresses (inside the free limits)
    window.UI_READY = false; location.hash = '#clients';
    const btn = (box, words) => $$(box + ' button').find((b) => words.test(b.textContent));
    await until(() => window.UI_READY && btn('.hn-page', /Add a client/), 'clients');
    btn('.hn-page', /Add a client/).click();
    await until(() => $('.hn-dlg-client input'), 'client dialog');
    type($('.hn-dlg-client input'), 'Maple Property Management');
    btn('.hn-dlg-client', /^\s*Save\s*$/).click();
    await until(() => /^#clients\/./.test(location.hash) && window.UI_READY && !$('.hn-dlg-client'), 'client page', 30000);
    const client = location.hash;
    btn('.hn-page', /Add addresses/).click();
    await until(() => $('.hn-dlg-add textarea'), 'address dialog');
    type($('.hn-dlg-add textarea'), '4466 Rue Saint-Denis\n1187 Rue Marie-Anne Est');
    btn('.hn-dlg-add', /Add them/).click();
    await until(() => $$('.hn-place').length === 2, 'addresses', 30000);
    // follow a file, so the watches page has one
    window.UI_READY = false; location.hash = '#case/HT-MTL-0472';
    await until(() => window.UI_READY && btn('.hn-part', /Tell me what/), 'case');
    btn('.hn-part', /Tell me what/).click();
    await until(() => btn('.hn-part', /You follow/), 'following');
    window.SEED = { home: '#home', case: '#case/HT-MTL-0470', client: client };
    return window.SEED;
  } catch (e) {
    return { error: String(e && e.message || e) };
  }
})();
