/* hap-nd.js: a city block on a walnut table (three.js through ND.stage). Python wraps it in client_code/Components/BlockTable:
     var b = HapTable.mount(el, onOpen, onMove)   onOpen(ref) when a paper flag is pressed, onMove(key) when a building is pressed
     b.set(json)      {mode: "block"|"watch", flags: [{id, x, z, label, stamp, tone, filed, starts, ends, works}], marker: "cafe"|"hotel"|"home"}
     b.day(iso)       flags whose paper is out on that day stand up, later ones lie down; works show between their printed days
     b.marker(key)    the brass marker walks to that building; flags outside its ring turn pale
     b.destroy()
   It is a model, not a map: the page says so. Every press also exists as a normal button or link beside it. */
(function () {
  var HAP = window.HapTable = window.HapTable || {};
  var SPOT = { cafe: [-2.75, -1.45], hotel: [2.95, -1.55], home: [-0.55, 1.95], centre: [0, 0] };
  var RING = 1.95;

  HAP.mount = function (el, onOpen, onMove) {
    var data = { mode: 'block', flags: [], marker: 'cafe' }, day = '', key = 'cafe', eng = null, handle = null, watcher = null;

    function build(ctx) {
      var T = ctx.THREE, S = ctx.scene, dark = false, mats = {}, flags = [], crane, trench, marker, ring, target = new T.Vector3(), town = new T.Group();
      function lum(c) { return c.r * 0.3 + c.g * 0.6 + c.b * 0.1; }
      function mat(name, colour, rough, metal) {
        var m = mats[name] || (mats[name] = new T.MeshStandardMaterial({ roughness: rough == null ? 0.8 : rough, metalness: metal || 0 }));
        m.color.set(colour); return m;
      }
      function tint() {
        dark = lum(ctx.color('--c-bg', '#e9e5dd')) < 0.25;
        mat('wood', '#5a3a24', 0.55); mat('rail', '#3b2618', 0.5);
        mat('brass', '#c79a45', 0.32, 0.75); mat('sheet', dark ? '#cfc4ad' : '#efe8d8', 0.95);
        mat('road', dark ? '#8d8371' : '#c9bfab', 0.95); mat('line', '#f7f1e2', 0.9);
        mat('brick', '#a4583f', 0.85); mat('stone', '#c9bca2', 0.85); mat('cream', '#e6d9bd', 0.85); mat('slate', '#6f7c80', 0.8);
        mat('green', '#1f4a3a', 0.7); mat('leaf', '#4f7a55', 0.9); mat('leaf2', '#6b8f56', 0.9); mat('trunk', '#6a4a30', 0.9);
        mat('roof', '#54463a', 0.85); mat('glass', '#33444a', 0.3, 0.2); mat('lamp', '#f3cf83', 0.5); mat('seal', '#9b2a1d', 0.7);
        mat('dirt', '#8a6a49', 1); mat('cone', '#d5692a', 0.7); mat('awning', '#9b2a1d', 0.8);
        mats.lamp.emissive = new T.Color('#c98b2c'); mats.lamp.emissiveIntensity = dark ? 0.9 : 0.25;
        if (hemi) { hemi.intensity = dark ? 1.15 : 1.7; key3.intensity = dark ? 1.9 : 2.5; }
      }
      var hemi = new T.HemisphereLight('#fff4e0', '#7a6248', 1.7), key3 = new T.DirectionalLight('#fff1d8', 2.5), rim = new T.DirectionalLight('#bcd3e6', 0.7);
      key3.position.set(-5, 9, 5); rim.position.set(6, 5, -7);
      key3.castShadow = true; key3.shadow.mapSize.set(ctx.small ? 1024 : 2048, ctx.small ? 1024 : 2048);
      key3.shadow.camera.left = -7; key3.shadow.camera.right = 7; key3.shadow.camera.top = 6; key3.shadow.camera.bottom = -6; key3.shadow.camera.far = 24;
      key3.shadow.bias = -0.0006; key3.shadow.normalBias = 0.02; key3.shadow.radius = 4;
      ctx.renderer.shadowMap.enabled = true; ctx.renderer.shadowMap.type = T.PCFSoftShadowMap;
      ctx.renderer.toneMapping = T.ACESFilmicToneMapping; ctx.renderer.toneMappingExposure = 1.05;
      S.add(hemi, key3, rim);
      tint();

      function slab(w, h, d, r, m) {   // a box with rounded corners seen from above and a soft top edge
        var s = new T.Shape(), x = -w / 2, y = -d / 2;
        s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + d - r);
        s.quadraticCurveTo(x + w, y + d, x + w - r, y + d); s.lineTo(x + r, y + d); s.quadraticCurveTo(x, y + d, x, y + d - r);
        s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
        var b = Math.min(0.04, h / 3), g = new T.ExtrudeGeometry(s, { depth: h - b * 2, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 2, curveSegments: 6 });
        g.rotateX(-Math.PI / 2); g.translate(0, b, 0);
        var mesh = new T.Mesh(g, m); mesh.castShadow = mesh.receiveShadow = true; return mesh;
      }
      function put(o, x, y, z, parent) { o.position.set(x, y, z); (parent || town).add(o); return o; }
      function ball(r, m) { var o = new T.Mesh(new T.IcosahedronGeometry(r, 2), m); o.castShadow = true; return o; }
      function rod(r1, r2, h, m, n) { var o = new T.Mesh(new T.CylinderGeometry(r1, r2, h, n || 14), m); o.castShadow = true; return o; }

      // the table, its brass line, the paper plan
      put(slab(11.6, 0.42, 7.6, 0.35, mats.wood), 0, -0.52, 0, S);
      put(slab(11.05, 0.06, 7.05, 0.22, mats.brass), 0, -0.12, 0, S);
      put(slab(10.9, 0.09, 6.9, 0.2, mats.sheet), 0, -0.1, 0, S);
      S.add(town);
      function flat(w, d, m, x, z, y) { var o = new T.Mesh(new T.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.receiveShadow = true; return put(o, x, y || 0.004, z); }
      flat(10.8, 0.86, mats.road, 0, 0.12); flat(0.8, 6.8, mats.road, 1.2, 0, 0.006);
      for (var i = -5; i <= 4; i++) if (Math.abs(i + 0.4 - 1.2) > 0.75) flat(0.42, 0.035, mats.line, i + 0.4, 0.12, 0.012);
      for (i = -3; i <= 3; i++) if (Math.abs(i - 0.12) > 0.7) flat(0.035, 0.42, mats.line, 1.2, i, 0.012);
      for (i = 0; i < 6; i++) { flat(0.2, 0.06, mats.line, 0.62, -0.2 + i * 0.13, 0.013); flat(0.06, 0.2, mats.line, 0.88 + i * 0.13, 0.7, 0.013); }

      // houses: window panes are one instanced mesh for the whole block
      var panes = [], lit = [];
      function windows(w, h, d, x, z, floors, bays, skipGround) {
        for (var f = skipGround ? 1 : 0; f < floors; f++) for (var b = 0; b < bays; b++) {
          var px = x - w / 2 + (b + 0.5) * w / bays, py = 0.2 + f * (h - 0.16) / floors + 0.03;
          [1, -1].forEach(function (side) { ((f * 7 + b * 3 + Math.round(x * 5)) % 5 === 0 ? lit : panes).push([px, py + 0.08, z + side * (d / 2 + 0.046), side]); });
        }
      }
      function house(x, z, w, h, d, m, floors, bays, who, ground) {
        var g = new T.Group(), body = slab(w, h, d, 0.03, m); g.add(body);
        var roof = slab(w + 0.07, 0.07, d + 0.07, 0.03, mats.roof); roof.position.y = h - 0.01; g.add(roof);
        put(g, x, 0.0, z); windows(w, h, d, x, z, floors, bays, ground);
        if (who) g.traverse(function (o) { o.userData.go = who; if (o.isMesh) ctx.pickables.push(o); });
        return g;
      }
      house(-4.55, -1.45, 1.05, 1.15, 1.35, mats.stone, 3, 3);
      var cafe = house(-2.75, -1.45, 1.5, 0.98, 1.35, mats.brick, 2, 4, 'cafe', true);
      house(-1.1, -1.45, 1.25, 1.32, 1.35, mats.cream, 3, 3);
      house(0.12, -1.45, 0.85, 1.05, 1.35, mats.slate, 3, 2);
      var hotel = house(2.95, -1.55, 1.75, 2.0, 1.45, mats.cream, 5, 5, 'hotel', true);
      house(4.6, -1.45, 1.0, 1.2, 1.35, mats.brick, 3, 3);
      house(-4.4, 1.95, 1.2, 0.62, 1.1, mats.brick, 2, 3);
      house(-2.95, 1.95, 1.2, 0.74, 1.1, mats.stone, 2, 3);
      var home = house(-0.55, 1.95, 1.35, 0.7, 1.1, mats.slate, 2, 3, 'home');
      house(2.75, 1.95, 1.5, 0.62, 1.1, mats.stone, 2, 4);
      // café: striped awning, terrace with tables
      for (i = 0; i < 8; i++) { var st = new T.Mesh(new T.BoxGeometry(0.17, 0.02, 0.36), i % 2 ? mats.line : mats.awning); st.castShadow = true; put(st, -3.36 + i * 0.174, 0.46, -0.62).rotation.x = 0.38; }
      for (i = 0; i < 4; i++) { put(rod(0.012, 0.012, 0.16, mats.roof, 8), -3.2 + i * 0.32, 0.08, -0.44); put(rod(0.085, 0.085, 0.018, mats.line, 18), -3.2 + i * 0.32, 0.165, -0.44); }
      // hotel: brass canopy and a rooftop sign; home: front steps and a door
      put(slab(0.75, 0.05, 0.34, 0.05, mats.brass), 2.95, 0.42, -0.68); put(slab(0.42, 0.36, 0.04, 0.01, mats.green), 2.95, 0.01, -0.82);
      put(slab(1.05, 0.26, 0.05, 0.02, mats.green), 2.95, 2.06, -1.2);
      for (i = 0; i < 3; i++) put(slab(0.36, 0.06, 0.1, 0.01, mats.stone), -0.55, i * 0.04, 1.14 + i * 0.06);
      put(slab(0.24, 0.36, 0.03, 0.01, mats.seal), -0.55, 0.1, 1.33);

      function paneMesh(list, m) {
        var inst = new T.InstancedMesh(new T.PlaneGeometry(0.13, 0.2), m, Math.max(1, list.length)), o = new T.Object3D();
        list.forEach(function (p, n) { o.position.set(p[0], p[1], p[2]); o.rotation.y = p[3] > 0 ? 0 : Math.PI; o.updateMatrix(); inst.setMatrixAt(n, o.matrix); });
        town.add(inst);
      }
      paneMesh(panes, mats.glass); paneMesh(lit, mats.lamp);

      // trees, lamps
      [[-5.05, -0.48], [-3.9, 0.82], [-2.2, 0.82], [-1.7, -0.48], [0.45, 0.85], [2.0, -0.5], [4.2, -0.48], [4.0, 2.75], [4.7, 2.3], [4.35, 2.75], [5.0, 1.55], [1.85, 0.85]].forEach(function (p, n) {
        var s = 0.85 + (n * 37 % 10) / 28; put(rod(0.03, 0.045, 0.36 * s, mats.trunk, 8), p[0], 0.18 * s, p[1]);
        put(ball(0.21 * s, n % 3 ? mats.leaf : mats.leaf2), p[0], 0.5 * s, p[1]); put(ball(0.15 * s, mats.leaf2), p[0] + 0.1, 0.62 * s, p[1] + 0.05);
      });

      // the works: a trench with cones, and a crane that turns while a paper says the works are under way
      trench = new T.Group(); put(trench, 3.4, 0, 0.12);
      trench.add(slab(1.5, 0.03, 0.42, 0.06, mats.dirt));
      for (i = 0; i < 6; i++) { var cone = rod(0.012, 0.055, 0.14, mats.cone, 12); cone.position.set(-0.85 + i * 0.34, 0.08, i % 2 ? 0.32 : -0.32); trench.add(cone); }
      crane = new T.Group(); put(crane, 4.35, 0, 0.98);
      var mast = rod(0.045, 0.06, 2.5, mats.brass, 4); mast.position.y = 1.25; crane.add(mast);
      crane.add(slab(0.42, 0.1, 0.42, 0.03, mats.stone));
      var jib = new T.Group(); jib.position.y = 2.46; crane.add(jib);
      var arm = new T.Mesh(new T.BoxGeometry(2.3, 0.06, 0.07), mats.brass); arm.position.x = -0.7; arm.castShadow = true; jib.add(arm);
      var cab = new T.Mesh(new T.BoxGeometry(0.2, 0.2, 0.18), mats.green); cab.position.y = -0.1; jib.add(cab);
      var weight = new T.Mesh(new T.BoxGeometry(0.26, 0.2, 0.16), mats.stone); weight.position.set(0.42, -0.06, 0); jib.add(weight);
      var rope = rod(0.008, 0.008, 1.1, mats.roof, 6); rope.position.set(-1.45, -0.55, 0); jib.add(rope);
      var load = new T.Mesh(new T.BoxGeometry(0.3, 0.09, 0.12), mats.stone); load.position.set(-1.45, -1.12, 0); load.castShadow = true; jib.add(load);

      // the brass marker and its ring
      marker = new T.Group(); var foot = rod(0.15, 0.17, 0.06, mats.brass, 28); foot.position.y = 0.03; marker.add(foot);
      var pts = [[0.12, 0.06], [0.06, 0.14], [0.05, 0.3], [0.085, 0.37], [0.04, 0.4]].map(function (p) { return new T.Vector2(p[0], p[1]); });
      var body = new T.Mesh(new T.LatheGeometry(pts, 28), mats.brass); body.castShadow = true; marker.add(body);
      var head = new T.Mesh(new T.SphereGeometry(0.1, 24, 18), mats.brass); head.position.y = 0.47; head.castShadow = true; marker.add(head);
      S.add(marker);
      ring = new T.Mesh(new T.RingGeometry(RING - 0.05, RING, 96), new T.MeshBasicMaterial({ color: '#b8913f', transparent: true, opacity: 0.95 }));
      ring.rotation.x = -Math.PI / 2; ring.position.y = 0.02; S.add(ring);
      var disc = new T.Mesh(new T.CircleGeometry(RING - 0.05, 96), new T.MeshBasicMaterial({ color: '#d8b266', transparent: true, opacity: 0.16, depthWrite: false }));
      disc.rotation.x = -Math.PI / 2; disc.position.y = 0.016; S.add(disc);

      function slip(f) {   // the paper flag: a slip with two words and a stamp
        var c = document.createElement('canvas'), g = c.getContext('2d'), ink = { seal: '#9b2a1d', warn: '#8a5600', good: '#1f4a3a', soft: '#5c5349' }[f.tone] || '#5c5349';
        c.width = 320; c.height = 208; g.fillStyle = '#fffaf0'; g.fillRect(0, 0, 320, 208);
        g.fillStyle = '#e6dfd2'; for (var y = 96; y < 200; y += 26) g.fillRect(18, y, 284, 3);
        g.fillStyle = '#1d1915'; g.font = '700 42px Georgia, serif'; g.textBaseline = 'middle'; g.fillText(f.label, 18, 50, 284);
        g.save(); g.translate(168, 146); g.rotate(-0.09); g.strokeStyle = ink; g.lineWidth = 6; g.strokeRect(-130, -34, 260, 68);
        g.fillStyle = '#fffaf0'; g.fillRect(-126, -30, 252, 60); g.fillStyle = ink; g.font = '700 33px Georgia, serif'; g.textAlign = 'center'; g.fillText(f.stamp.toUpperCase(), 0, 2, 236); g.restore();
        var t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
      }
      function layFlags() {
        flags.forEach(function (f) { S.remove(f.g); f.face.material.map.dispose(); f.face.material.dispose(); f.face.geometry.dispose(); });
        flags = []; ctx.pickables = ctx.pickables.filter(function (o) { return !o.userData.open; });
        (data.flags || []).forEach(function (f) {
          var g = new T.Group(), pole = rod(0.016, 0.02, 1.34, mats.roof, 8); pole.position.y = 0.67; g.add(pole);
          var geo = new T.PlaneGeometry(1.02, 0.66, 10, 1), a = geo.attributes.position;
          for (var n = 0; n < a.count; n++) a.setZ(n, Math.sin((a.getX(n) + 0.51) * 3.2) * 0.035);
          geo.computeVertexNormals();
          var face = new T.Mesh(geo, new T.MeshStandardMaterial({ map: slip(f), side: T.DoubleSide, roughness: 0.9, emissive: '#fff4dc', emissiveIntensity: 0.18 }));
          face.position.set(0.53, 1.0, 0); face.castShadow = true; g.add(face);
          g.position.set(f.x, 0, f.z); g.userData.open = f.id;
          [pole, face].forEach(function (o) { o.userData.open = f.id; ctx.pickables.push(o); });
          S.add(g); flags.push({ f: f, g: g, face: face, up: 0 });
        });
      }
      function spot() { return data.mode === 'watch' ? SPOT.centre : (SPOT[key] || SPOT.cafe); }
      function near(f) { var s = spot(); return Math.hypot(f.x - s[0], f.z - s[1]) <= RING; }
      function works() {
        var on = data.mode === 'block' && flags.some(function (x) { return x.f.works && x.f.starts && x.f.starts <= day && x.f.ends >= day && x.f.filed <= day; });
        crane.visible = trench.visible = on; return on;
      }
      function place(dt) {
        var s = spot(), jump = ctx.still || dt == null;
        // the marker stands on the pavement in front of its building, never inside it
        target.set(s[0] + (data.mode === 'watch' ? 0 : 0.45), 0, data.mode === 'watch' ? 0 : s[1] + (s[1] < 0 ? 0.95 : -0.88));
        var k = jump ? 1 : 1 - Math.exp(-dt * 7);
        marker.position.x += (target.x - marker.position.x) * k; marker.position.z += (target.z - marker.position.z) * k;
        marker.position.y = jump ? 0 : Math.min(0.5, Math.hypot(target.x - marker.position.x, target.z - marker.position.z) * 0.35);
        ring.position.x += (s[0] - ring.position.x) * k; ring.position.z += (s[1] - ring.position.z) * k;
        disc.position.x = ring.position.x; disc.position.z = ring.position.z;
        flags.forEach(function (x) {
          var want = !day || (x.f.filed && x.f.filed <= day) ? 1 : 0;
          x.up += (want - x.up) * (jump ? 1 : 1 - Math.exp(-dt * 8));
          x.g.visible = x.up > 0.02; x.g.scale.set(1, Math.max(0.02, x.up), 1); x.g.rotation.z = (1 - x.up) * -1.1;
          var c = near(x.f) ? 1 : 0.62; x.face.material.color.setRGB(c, c, c);
        });
      }
      town.visible = data.mode === 'block';
      layFlags(); works(); place(null);
      eng = {
        refresh: function () { layFlags(); town.visible = data.mode === 'block'; works(); if (ctx.still) place(null); },
        move: function () { works(); if (ctx.still) place(null); },
        tint: tint
      };
      return {
        frame: function (t, dt) {
          if (ctx.still) { place(null); return; }
          place(dt);
          if (crane.visible) jib.rotation.y = 0.5 + Math.sin(t * 0.35) * 0.55;
          flags.forEach(function (x, n) { x.face.rotation.y = Math.sin(t * 1.3 + n) * 0.07; });
        },
        pick: function (o) {
          var n = o; while (n && !n.userData.open && !n.userData.go) n = n.parent;
          if (!n) return;
          if (n.userData.open) onOpen(n.userData.open); else onMove(n.userData.go);
        },
        resize: function (w, h) {
          var a = w / h, back = a < 1.6 ? 1.6 / a : 1;   // a narrow screen steps back so the whole table stays in view
          ctx.camera.position.set(0.5, 8.1 * back, 8.9 * back); ctx.camera.lookAt(0, 0.1, 0.4);
        }
      };
    }

    handle = window.ND.stage(el, { fov: 36, camera: [0.5, 8.1, 8.9], look: [0, 0.1, 0.05], build: build });
    watcher = new MutationObserver(function () { if (eng) { eng.tint(); handle.redraw(); } });
    watcher.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    function go() { if (eng) { eng.move(); handle.redraw(); } }
    return {
      set: function (json) { data = typeof json === 'string' ? JSON.parse(json) : json; key = data.marker || key; if (eng) { eng.refresh(); handle.redraw(); } },
      day: function (iso) { day = iso || ''; go(); },
      marker: function (k) { key = k; go(); },
      destroy: function () { watcher.disconnect(); handle.dispose(); eng = null; }
    };
  };
  HAP.SPOT = SPOT; HAP.RING = RING;
})();
