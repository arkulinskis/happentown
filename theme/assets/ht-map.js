/* ht-map.js: the city map engine (Leaflet 1.9.4, vendored as theme/assets/leaflet.js, loaded on first use).
   Python wraps it in client_code/Components/LeafMap:
     var m = HTMap.mount(el, onOpen)   onOpen(findingId) when a pin's "Open the case" link is pressed
     m.set(json)                       {center: [lat, lng], pins: [{id, lat, lng, title, ref, address, topic_label, level, filed, status,
                                        status_label, starts, ends, numbers, demo, source}], watches: [{name, lat, lng, radius}],
                                        focus: {lat, lng, zoom} (optional)}
     m.time(iso, colour)               the map as it stood on that day; colour = "verdict" or "stage" (iso "" = everything, no time)
     m.counts()                        JSON {planned, underway, finished, decided, refused, shown} for that day
     m.pick(lat, lng, zoom, tell)      pin mode: the pin stays in the middle and the map moves under it (drag, tap or arrow keys)
     m.move(lat, lng)                  pin mode: jump there
     m.destroy()
   Stages use only days the paper prints: see HTMap.stage. Tiles: OpenStreetMap; dark mode inverts them in CSS (app.css .ht-map). */
(function () {
  var HT = window.HTMap = window.HTMap || {};
  var loading = null;

  function metaUrl(name) {
    var m = document.querySelector('meta[name="' + name + '"]');
    return m ? m.getAttribute('content') : '';
  }
  HT.load = function () {
    if (window.L && window.L.map) return Promise.resolve(window.L);
    if (loading) return loading;
    loading = new Promise(function (resolve, reject) {
      var css = document.createElement('link');
      css.rel = 'stylesheet'; css.href = metaUrl('ht-leaflet-css');
      document.head.appendChild(css);
      var s = document.createElement('script');
      s.src = metaUrl('ht-leaflet-js');
      s.onload = function () { window.L ? resolve(window.L) : reject(new Error('Leaflet did not load')); };
      s.onerror = function () { loading = null; reject(new Error('Leaflet did not load')); };
      document.head.appendChild(s);
    });
    return loading;
  };

  var COLORS = { affects: '--ht-seal', look: '--c-warn', record: '--c-brand', '': '--ht-pin' };
  var STAGES = { planned: '--ht-brass', underway: '--ht-seal', finished: '--c-brand', decided: '--c-ink', refused: '--ht-pin' };
  var OPEN = { requested: 1, proposed: 1, under_review: 1 };

  /* What a finding is on one day. "" = its paper wasn't out yet, or a newer paper of the same file has taken its place.
     A request stays planned until a paper decides it. Under way and finished need printed days; without them: decided. */
  HT.stage = function (p, iso, pins) {
    if (p.filed && p.filed > iso) return '';
    var mine = p.numbers || [];
    if (mine.length && (pins || []).some(function (o) {
      return o !== p && o.filed && o.filed > p.filed && o.filed <= iso && (o.numbers || []).some(function (n) { return mine.indexOf(n) >= 0; });
    })) return '';
    if (p.status === 'refused') return 'refused';
    if (OPEN[p.status]) return 'planned';
    if (p.starts && p.ends) return iso < p.starts ? 'planned' : iso > p.ends ? 'finished' : 'underway';
    return p.status === 'scheduled' ? 'planned' : 'decided';
  };

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#555';
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function cite(s) {
    if (!s || !s.sentence) return '';
    return '<q class="ht-pop-say" lang="' + esc(s.lang) + '">' + esc(s.sentence) + '</q><span class="ht-pop-ref">' +
      esc([s.body, s.page_text, s.published].filter(Boolean).join(', ')) + '</span>' +
      (/^https?:/.test(s.url || '') ? '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">Official paper</a>' : '');
  }

  HT.mount = function (el, onOpen) {
    var api = { map: null, layer: null, data: null, dead: false, day: '', colour: 'verdict', tally: {}, picking: null, fitted: false };
    var clickHandler = function (ev) {
      var a = ev.target.closest && ev.target.closest('[data-open]');
      if (a) { ev.preventDefault(); if (onOpen) onOpen(a.getAttribute('data-open')); }
    };
    el.addEventListener('click', clickHandler);

    function draw() {
      if (!api.data) return;
      var d = api.data, tally = { planned: 0, underway: 0, finished: 0, decided: 0, refused: 0, shown: 0 }, show = [];
      (d.pins || []).forEach(function (p) {
        var st = api.day ? HT.stage(p, api.day, d.pins) : 'all';
        if (!st) return;
        tally.shown += 1;
        if (st !== 'all') tally[st] += 1;
        show.push([p, st]);
      });
      api.tally = tally;
      if (!api.map || api.picking) return;
      var L = window.L;
      if (api.layer) api.layer.remove();
      api.layer = L.layerGroup().addTo(api.map);
      (d.watches || []).forEach(function (w) {
        L.circle([w.lat, w.lng], { radius: w.radius, color: cssVar('--c-brand'), weight: 2, dashArray: '6 6',
          fillColor: cssVar('--c-brand'), fillOpacity: 0.08 }).addTo(api.layer)
          .bindTooltip(esc(w.name), { direction: 'top' });
        L.circleMarker([w.lat, w.lng], { radius: 6, color: cssVar('--c-brand'), weight: 3, fillColor: cssVar('--c-surface'),
          fillOpacity: 1 }).addTo(api.layer);
      });
      var bounds = [];
      show.forEach(function (x) {
        var p = x[0], st = x[1], byStage = api.day && api.colour === 'stage', hollow = byStage && st === 'planned';
        var col = cssVar((byStage ? STAGES[st] : COLORS[p.level || '']) || '--ht-pin');
        var m = L.circleMarker([p.lat, p.lng], { radius: p.level ? 9 : 7, color: hollow ? col : cssVar('--c-surface'), weight: hollow ? 3 : 2,
          fillColor: hollow ? cssVar('--c-surface') : col, fillOpacity: 0.95 }).addTo(api.layer);
        m.bindPopup('<div class="ht-pop"><span class="ht-pop-ref">' + (p.demo ? 'Fictional example · ' : '') + esc(p.ref) + ' · ' + esc(p.topic_label) +
          (p.status_label ? ' · ' + esc(p.status_label) : '') + '</span>' +
          '<b>' + esc(p.title) + '</b><span>' + esc(p.address) + '</span>' + cite(p.source) +
          '<a href="#case/' + encodeURIComponent(p.id) + '" data-open="' + esc(p.id) + '">Open the case</a></div>',
          { maxWidth: 280 });
        bounds.push([p.lat, p.lng]);
      });
      if (api.fitted) return;   // the slider must not move the map
      api.fitted = true;
      if (d.focus) api.map.setView([d.focus.lat, d.focus.lng], d.focus.zoom || 16, { animate: false });
      else if ((d.watches || []).length) {
        var wb = L.latLngBounds(d.watches.map(function (w) { return [w.lat, w.lng]; }));
        api.map.fitBounds(wb.pad(0.6), { maxZoom: 15, animate: false });
      } else if (bounds.length) api.map.fitBounds(L.latLngBounds(bounds).pad(0.1), { maxZoom: 14, animate: false });
      else api.map.setView(d.center, 13, { animate: false });
    }

    function picking() {
      if (!api.map || !api.picking) return;
      var k = api.picking;
      el.classList.add('ht-picking');
      api.map.setView([k.lat, k.lng], k.zoom, { animate: false });
      api.map.on('moveend', function () { var c = api.map.getCenter(); k.tell(c.lat, c.lng); });
      api.map.on('click', function (e) { api.map.panTo(e.latlng); });
    }

    HT.load().then(function (L) {
      if (api.dead) return;
      api.map = L.map(el, { zoomControl: true, scrollWheelZoom: false, attributionControl: true });
      api.map.setView([45.5088, -73.5878], 12, { animate: false });
      L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      }).addTo(api.map);
      api.map.on('focus', function () { api.map.scrollWheelZoom.enable(); });
      api.map.on('blur', function () { api.map.scrollWheelZoom.disable(); });
      if (api.picking) picking(); else draw();
      setTimeout(function () { if (api.map) api.map.invalidateSize(); }, 200);
    }).catch(function (e) {
      if (api.dead) return;
      console.warn('map: ' + (e && e.stack || e));
      el.classList.add('ht-map-failed');
      el.setAttribute('data-msg', 'The map could not load. The list still works.');
    });

    api.set = function (json) {
      api.data = typeof json === 'string' ? JSON.parse(json) : json;
      api.fitted = false;
      draw();
    };
    api.time = function (iso, colour) { api.day = iso || ''; api.colour = colour || 'verdict'; draw(); };
    api.counts = function () { return JSON.stringify(api.tally); };
    api.pick = function (lat, lng, zoom, tell) { api.picking = { lat: lat, lng: lng, zoom: zoom || 16, tell: tell }; picking(); };
    api.move = function (lat, lng) { if (api.map && api.picking) api.map.setView([lat, lng], 17, { animate: false }); };
    api.pins = function () { return api.layer ? api.layer.getLayers().length : 0; };
    api.destroy = function () {
      api.dead = true;
      el.removeEventListener('click', clickHandler);
      if (api.map) { api.map.remove(); api.map = null; }
    };
    return api;
  };
})();
