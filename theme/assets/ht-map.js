/* ht-map.js: the city map engine (Leaflet 1.9.4, vendored as theme/assets/leaflet.js, loaded on first use).
   Python wraps it in client_code/Components/LeafMap:
     var m = HTMap.mount(el, onOpen)   onOpen(findingId) when a pin's "Open the case" link is pressed
     m.set(json)                       {center: [lat, lng], pins: [{id, lat, lng, title, ref, address, topic_label, level}],
                                        watches: [{name, lat, lng, radius}], focus: {lat, lng, zoom} (optional)}
     m.destroy()
   Tiles: OpenStreetMap; dark mode inverts them in CSS (app.css .ht-map). Pins are drawn as circle markers (no images). */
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
  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim() || '#555';
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  HT.mount = function (el, onOpen) {
    var api = { map: null, layer: null, data: null, dead: false };
    var clickHandler = function (ev) {
      var a = ev.target.closest && ev.target.closest('[data-open]');
      if (a) { ev.preventDefault(); if (onOpen) onOpen(a.getAttribute('data-open')); }
    };
    el.addEventListener('click', clickHandler);

    function draw() {
      if (!api.map || !api.data) return;
      var L = window.L, d = api.data;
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
      (d.pins || []).forEach(function (p) {
        var col = cssVar(COLORS[p.level || ''] || '--ht-pin');
        var m = L.circleMarker([p.lat, p.lng], { radius: p.level ? 9 : 7, color: cssVar('--c-surface'), weight: 2,
          fillColor: col, fillOpacity: 0.95 }).addTo(api.layer);
        m.bindPopup('<div class="ht-pop"><span class="ht-pop-ref">' + esc(p.ref) + ' · ' + esc(p.topic_label) + '</span>' +
          '<b>' + esc(p.title) + '</b><span>' + esc(p.address) + '</span>' +
          '<a href="#case/' + encodeURIComponent(p.id) + '" data-open="' + esc(p.id) + '">Open the case</a></div>',
          { maxWidth: 260 });
        bounds.push([p.lat, p.lng]);
      });
      if (d.focus) api.map.setView([d.focus.lat, d.focus.lng], d.focus.zoom || 16, { animate: false });
      else if ((d.watches || []).length) {
        var wb = L.latLngBounds(d.watches.map(function (w) { return [w.lat, w.lng]; }));
        api.map.fitBounds(wb.pad(0.6), { maxZoom: 15, animate: false });
      } else if (bounds.length) api.map.fitBounds(L.latLngBounds(bounds).pad(0.1), { maxZoom: 14, animate: false });
      else api.map.setView(d.center, 13, { animate: false });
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
      draw();
      setTimeout(function () { if (api.map) api.map.invalidateSize(); }, 200);
    }).catch(function () {
      el.classList.add('ht-map-failed');
      el.setAttribute('data-msg', 'The map could not load. The list still works.');
    });

    api.set = function (json) {
      api.data = typeof json === 'string' ? JSON.parse(json) : json;
      draw();
    };
    api.pins = function () { return api.layer ? api.layer.getLayers().length : 0; };
    api.destroy = function () {
      api.dead = true;
      el.removeEventListener('click', clickHandler);
      if (api.map) { api.map.remove(); api.map = null; }
    };
    return api;
  };
})();
