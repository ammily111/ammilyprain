/* Orbit — AI Spend Tracker orbit diagram as a drop-in hero visual.
   Usage: <div class="orbit" data-ink="#1A1A1A" style="width:100%;aspect-ratio:1"></div>
          <script src="/orbit.js" defer></script>
   Options (data- attributes): data-ink (line colour), data-labels="off" to hide shop labels, data-speed (spin, default 1). */
(function () {
  var ORBITS = [
    { mark: 'c', r: 95, tx: 1.15, tz: 0.35, sp: 0.0009, shops: [['TECH', 900, 0], ['RESEARCH', 900, 0]] },
    { mark: 't', r: 150, tx: 0.55, tz: -0.8, sp: 0.0006, shops: [['CRAFT', 900, 0]] },
    { mark: 's', r: 196, tx: 1.45, tz: 1.0, sp: 0.00045, shops: [['DESIGN', 900, 0]] }
  ];
  var CARDS = ['TECH', 'CRAFT', 'DESIGN', 'RESEARCH'], CR = { r: 70, tx: 0.25, tz: 0.1 }, R = 214;

  function orbitPt(o, a) {
    var x = Math.cos(a) * o.r, z = Math.sin(a) * o.r;
    var y1 = -z * Math.sin(o.tx), z1 = z * Math.cos(o.tx);
    return [x * Math.cos(o.tz) - y1 * Math.sin(o.tz), x * Math.sin(o.tz) + y1 * Math.cos(o.tz), z1];
  }

  function mount(el) {
    var ink = el.getAttribute('data-ink') || '#1A1A1A';
    var labels = el.getAttribute('data-labels') !== 'off';
    var speed = parseFloat(el.getAttribute('data-speed') || '1');
    var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var cv = document.createElement('canvas');
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', 'Orbit diagram of what Ammily Prain is interested in: tech, craft, design and research.');
    cv.style.cssText = 'display:block;width:100%;height:100%;touch-action:pan-y;cursor:grab';
    el.appendChild(cv);
    var g = cv.getContext('2d'), yaw = 0.4, pitch = -0.3, t = 0, drag = null, last = 0, W = 0, S = 1, CX = 0, CY = 0;

    function size() {
      var r = el.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1);
      W = r.width; var H = r.height || r.width;
      cv.width = Math.round(W * d); cv.height = Math.round(H * d);
      g.setTransform(d, 0, 0, d, 0, 0);
      S = Math.min(W, H) / 342; CX = W / 2; CY = H / 2;
    }
    function proj(p) {
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      var x = p[0] * cy - p[2] * sy, z = p[0] * sy + p[2] * cy, y2 = p[1] * cp - z * sp, z2 = p[1] * sp + z * cp;
      var f = 900 / (900 + z2) * 0.7 * S;
      return [CX + x * f, CY - y2 * f, z2];
    }
    function poly(pts) { g.beginPath(); pts.forEach(function (p, i) { var q = proj(p); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); }); g.stroke(); }
    function rgba(a) { g.globalAlpha = a; }

    function draw() {
      g.clearRect(0, 0, cv.width, cv.height);
      g.strokeStyle = ink; g.fillStyle = ink;
      rgba(0.45); g.lineWidth = 0.9; g.setLineDash([3*S,3*S]);
      for (var i = 0; i < 6; i++) { var lon = i / 6 * Math.PI, pts = []; for (var j = 0; j <= 48; j++) { var a = j / 48 * Math.PI * 2; pts.push([Math.cos(a) * R * Math.cos(lon), Math.sin(a) * R, Math.cos(a) * R * Math.sin(lon)]); } poly(pts); }
      for (var k = -2; k <= 2; k++) { var lat = k * 0.5, rr = Math.cos(lat) * R, yy = Math.sin(lat) * R, p2 = []; for (var j2 = 0; j2 <= 48; j2++) { var a2 = j2 / 48 * Math.PI * 2; p2.push([Math.cos(a2) * rr, yy, Math.sin(a2) * rr]); } poly(p2); }
      rgba(1); g.lineWidth = 0.9; g.beginPath(); g.arc(CX, CY, R * 0.7 * S, 0, Math.PI * 2); g.stroke();
      g.lineWidth = 2.2; for (var m = 0; m < 6; m++) { var am = m / 6 * Math.PI * 2 + 0.3, r1 = (R * 0.7 - 4) * S, r2 = (R * 0.7 + 4) * S; g.beginPath(); g.moveTo(CX + Math.cos(am) * r1, CY + Math.sin(am) * r1); g.lineTo(CX + Math.cos(am) * r2, CY + Math.sin(am) * r2); g.stroke(); }
      var fs = Math.min(10, Math.max(8, 7 * S));
      g.font = fs + "px 'IBM Plex Mono', ui-monospace, monospace";
      g.font = fs + "px 'IBM Plex Mono', ui-monospace, monospace";
      var cp=[[CX,CY]];
      var marks = [];
      ORBITS.forEach(function (o) {
        var pts = []; for (var j = 0; j <= 72; j++) pts.push(orbitPt(o, j / 72 * Math.PI * 2));
        g.setLineDash([6*S,4*S]); g.lineWidth = 1.4; poly(pts); g.setLineDash([]);
        o.shops.forEach(function (s, i) { var a0 = i / o.shops.length * Math.PI * 2 + t * o.sp + o.r; for (var k = 9; k >= 1; k--) { var qb = proj(orbitPt(o, a0 - k * 0.15)); var d0 = Math.max(0.35, Math.min(1, (260 - qb[2]) / 420)); var rb = (5 + (9 - k) * 0.6) * S; g.globalAlpha = d0; g.beginPath(); g.arc(qb[0], qb[1], rb, 0, Math.PI * 2); g.fill(); g.save(); g.globalCompositeOperation='destination-out'; g.lineWidth=1.6*S; g.stroke(); g.restore(); } g.globalAlpha = 1; var q = proj(orbitPt(o, a0)); marks.push({ q: q, s: s, o: o }); });
      });
      marks.sort(function (a, b) { return b.q[2] - a.q[2]; });
      marks.forEach(function (mk) {
        var q = mk.q, depth = Math.max(0.3, Math.min(1, (260 - q[2]) / 420)), cq = cp[mk.s[2]];
        rgba(depth);
        g.setLineDash([1.5, 3]); g.lineWidth = 0.7; g.beginPath(); g.moveTo(CX, CY); g.lineTo(q[0], q[1]); g.stroke(); g.setLineDash([]);
        var s = 12 * S; g.beginPath();
        if (mk.o.mark === 'c') g.arc(q[0], q[1], s, 0, Math.PI * 2);
        else if (mk.o.mark === 't') { g.moveTo(q[0], q[1] - s * 1.2); g.lineTo(q[0] + s, q[1] + s * 0.8); g.lineTo(q[0] - s, q[1] + s * 0.8); g.closePath(); }
        else g.rect(q[0] - s * 0.85, q[1] - s * 0.85, s * 1.7, s * 1.7);
        g.fill();
        if (labels) { g.textAlign = 'center'; var f1=g.font; g.font='500 '+Math.round(fs*1.4)+"px 'IBM Plex Mono', ui-monospace, monospace"; g.fillText(mk.s[0], q[0], q[1] - s - 8 * S); g.font=f1;  g.textAlign = 'left'; }
      });
      rgba(1);
      if (!grain) { grain = document.createElement('canvas'); grain.width = grain.height = 256; var gc = grain.getContext('2d'), id = gc.createImageData(256, 256); for (var z = 0; z < id.data.length; z += 4) { var v = Math.random() * 255; id.data[z] = id.data[z+1] = id.data[z+2] = v; id.data[z+3] = Math.random() < 0.5 ? 0 : 160; } gc.putImageData(id, 0, 0); }
      g.save(); g.globalCompositeOperation = 'destination-out'; g.globalAlpha = 0.6; g.fillStyle = g.createPattern(grain, 'repeat'); g.fillRect(0, 0, W, W); g.restore();
    }
    var grain = null;
    function tick(now) {
      requestAnimationFrame(tick);
      if (now - last < 33) return; last = now;
      if (!visible) return;
      if (!drag && !still) { yaw += 0.004 * speed; t += 33 * speed; }
      draw();
    }
    var visible = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { visible = e[0].isIntersecting; }).observe(el);
    cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, yaw: yaw, pitch: pitch }; cv.style.cursor = 'grabbing'; cv.setPointerCapture && cv.setPointerCapture(e.pointerId); });
    cv.addEventListener('pointermove', function (e) { if (!drag) return; yaw = drag.yaw + (e.clientX - drag.x) * 0.01; pitch = Math.max(-1.3, Math.min(1.3, drag.pitch + (e.clientY - drag.y) * 0.01)); if (still) draw(); });
    function up() { drag = null; cv.style.cursor = 'grab'; }
    cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); cv.addEventListener('pointerleave', up);
    if ('ResizeObserver' in window) new ResizeObserver(function () { size(); draw(); }).observe(el); else window.addEventListener('resize', function () { size(); draw(); });
    size(); draw(); requestAnimationFrame(tick);
  }
  function init() { [].forEach.call(document.querySelectorAll('.orbit:not([data-mounted])'), function (el) { el.setAttribute('data-mounted', ''); mount(el); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  window.Orbit = { init: init };
})();
