/* Firmament overlay, loaded on every page by the integration. MIT. */
(() => {
if (window.__firmament) return;
window.__firmament = true;
// Also the drawing order, back to front
const KINDS = ['sun', 'stars', 'moon', 'eclipse', 'clouds', 'fog', 'meteors', 'rain', 'hail', 'snow', 'wind',
  'christmas', 'hearts', 'balloons', 'halloween', 'sinterklaas', 'lanterns', 'confetti', 'fireworks', 'thunder'];
// Animal of the Chinese year, rat first
const ZODIAC = ['🐀', '🐂', '🐅', '🐇', '🐉', '🐍', '🐎', '🐐', '🐒', '🐓', '🐕', '🐖'];
const rnd = (a, b) => a + Math.random() * (b - a);

// Where this device shows the moon and how: set by holding it, kept in this browser
const VIEW = 'firmament-view';
const plain = () => ({ x: null, y: null, size: 1, alpha: 1 });
let view = plain();
try { Object.assign(view, JSON.parse(localStorage.getItem(VIEW))); } catch (err) { /* keep defaults */ }
const saveView = () => { try { localStorage.setItem(VIEW, JSON.stringify(view)); } catch (err) { /* not kept */ } };
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

class Sky {
  constructor(cfg) {
    this.cfg = cfg;
    this.active = [];
    // An effect may be more visible than the rest, so the canvas takes the highest value
    this.top = Math.max(cfg.opacity, ...KINDS.map((k) => cfg[k]?.opacity || 0));
    this.canvas = document.createElement('canvas');
    this.canvas.className = 'firmament-overlay';
    Object.assign(this.canvas.style, { position: 'fixed', inset: '0', width: '100vw', height: '100vh',
      pointerEvents: 'none', zIndex: cfg.z_index, opacity: this.top });
    this.ctx = this.canvas.getContext('2d');
    document.body.appendChild(this.canvas);
    this.onResize = () => this.resize();
    window.addEventListener('resize', this.onResize);
    this.resize();
    this.reset();
    this.last = 0;
    this.push = 0;
    this.frame = requestAnimationFrame((t) => this.loop(t));
  }
  resize() {
    this.w = this.canvas.width = window.innerWidth;
    this.h = this.canvas.height = window.innerHeight;
    this.reset();
  }
  reset() {
    this.parts = {};
    const make = (kind, n, f) => Array.from({ length: Math.round(n * this.scale(kind)) }, f);
    this.flakes = make('snow', this.cfg.snow.amount, () => ({ x: rnd(0, this.w), y: rnd(0, this.h), r: rnd(1, 3.5), p: rnd(0, 7) }));
    this.drops = make('rain', this.cfg.rain.amount * (this.cfg.boost.rain || 1), () => ({ x: rnd(0, this.w), y: rnd(0, this.h), l: rnd(8, 18) }));
    this.shooting = []; this.sparks = []; this.flash = 0; this.bolts = []; this.boltLife = 0;
    this.nextFlash = 1; this.nextMeteor = 0.5; this.nextRocket = 0.2; this.t = 0;
  }
  // Number of particles: screen size times the intensity of this effect
  scale(kind) {
    return Math.min(1, (this.w * this.h) / 1e6 + 0.35) * (this.cfg[kind].intensity ?? this.cfg.general.intensity);
  }
  draw(kind, dt) {
    let alpha = (this.cfg[kind].opacity ?? this.cfg.opacity) / this.top;
    if (kind === 'moon' || kind === 'eclipse') alpha *= view.alpha;
    const main = this.ctx;
    if (alpha > 0.999) {
      main.save(); this[kind](dt, this.cfg[kind]); main.restore();
      return;
    }
    // Drawn apart first, so effects that set their own transparency keep working
    this.layer ||= document.createElement('canvas');
    if (this.layer.width !== this.w || this.layer.height !== this.h) { this.layer.width = this.w; this.layer.height = this.h; }
    this.ctx = this.layer.getContext('2d');
    this.ctx.clearRect(0, 0, this.w, this.h);
    this.ctx.save(); this[kind](dt, this.cfg[kind]); this.ctx.restore();
    this.ctx = main;
    main.save(); main.globalAlpha = alpha; main.drawImage(this.layer, 0, 0); main.restore();
  }
  loop(ts) {
    this.frame = requestAnimationFrame((t) => this.loop(t));
    if (ts - this.last < 1000 / this.cfg.fps - 2) return;
    const dt = Math.min((ts - (this.last || ts)) / 1000, 0.1);
    this.last = ts; this.t += dt;
    this.ctx.clearRect(0, 0, this.w, this.h);
    KINDS.forEach((k) => this.active.includes(k) && this.draw(k, dt));
  }
  snow(dt, c) {
    const x = this.ctx;
    x.fillStyle = '#fff'; x.shadowColor = 'rgba(70,110,170,.7)'; x.shadowBlur = 3;
    for (const f of this.flakes) {
      f.y = (f.y + (20 + f.r * 14) * c.speed * dt) % (this.h + 10);
      f.x = (f.x + (Math.sin(this.t + f.p) * 14 + (c.wind + this.push) * 40) * dt + this.w) % this.w;
      x.beginPath(); x.arc(f.x, f.y, f.r * c.size, 0, 7); x.fill();
    }
    x.shadowBlur = 0;
  }
  rain(dt, c) {
    const x = this.ctx;
    x.strokeStyle = 'rgba(120,170,235,.55)'; x.lineWidth = 1.2; x.beginPath();
    for (const d of this.drops) {
      d.y = (d.y + 620 * c.speed * dt) % (this.h + 20);
      const slant = 60 + this.push * 140;
      d.x = (d.x + slant * dt + this.w) % this.w;
      x.moveTo(d.x, d.y); x.lineTo(d.x - d.l * slant / 620, d.y - d.l);
    }
    x.stroke();
  }
  thunder(dt, c) {
    this.nextFlash -= dt;
    if (this.nextFlash <= 0) {
      this.flash = 1; this.boltLife = 0.6; this.bolts = [];
      this.bolt(rnd(this.w * 0.15, this.w * 0.85), -10, rnd(this.h * 0.55, this.h * 0.95), 3.5);
      this.nextFlash = Math.max(3, (c.interval / (c.intensity || 1)) * rnd(0.6, 1.6));
    }
    const x = this.ctx;
    if (this.flash > 0.01) {
      x.fillStyle = `rgba(190,200,255,${this.flash * c.brightness})`;
      x.fillRect(0, 0, this.w, this.h);
      this.flash *= Math.pow(0.02, dt);
    }
    if (this.boltLife <= 0) return;
    this.boltLife -= dt;
    // Short dip halfway gives the double strike of real lightning
    const a = this.boltLife > 0.35 || this.boltLife < 0.28 ? Math.min(1, this.boltLife * 2.5) : 0.15;
    x.save(); x.globalAlpha = Math.max(0, a); x.lineCap = 'round'; x.lineJoin = 'round';
    for (const [color, extra] of [['rgba(120,90,255,.85)', 2.5], ['#fff', 0]]) {
      x.strokeStyle = color; x.shadowColor = '#7a5cff'; x.shadowBlur = 18;
      for (const b of this.bolts) {
        x.lineWidth = b.width + extra; x.beginPath();
        b.points.forEach(([px, py], i) => (i ? x.lineTo(px, py) : x.moveTo(px, py)));
        x.stroke();
      }
    }
    x.restore();
  }
  bolt(startX, startY, endY, width) {
    let px = startX, py = startY;
    const points = [[px, py]];
    while (py < endY) {
      px += rnd(-32, 32); py += rnd(18, 45); points.push([px, py]);
      if (width > 2 && Math.random() < 0.18) this.bolt(px, py, py + rnd(80, 200), width * 0.45);
    }
    this.bolts.push({ points, width });
  }
  fog(dt, c) {
    const x = this.ctx, alpha = Math.min(0.85, c.density * 1.3);
    // A thin veil plus low, wide banks; blue-grey stays visible on light and dark themes
    const veil = x.createLinearGradient(0, 0, 0, this.h);
    veil.addColorStop(0, `rgba(140,154,172,${alpha * 0.15})`);
    veil.addColorStop(1, `rgba(140,154,172,${alpha * 0.6})`);
    x.fillStyle = veil; x.fillRect(0, 0, this.w, this.h);
    for (let i = 0; i < 7; i++) {
      const r = Math.max(260, this.w * 0.35), span = this.w + 2 * r;
      const cx = ((this.t * (12 + (i % 3) * 7) + i * span / 7) % span) - r;
      const cy = this.h * (0.3 + 0.11 * ((i * 3) % 7));
      x.save(); x.translate(cx, cy); x.scale(1, 0.32);
      const g = x.createRadialGradient(0, 0, 0, 0, 0, r);
      g.addColorStop(0, `rgba(150,164,182,${alpha})`);
      g.addColorStop(0.55, `rgba(150,164,182,${alpha * 0.55})`);
      g.addColorStop(1, 'rgba(150,164,182,0)');
      x.fillStyle = g; x.fillRect(-r, -r, 2 * r, 2 * r); x.restore();
    }
  }
  // The lit part of a moon of this phase (0 new, 90 first quarter, 180 full)
  litPath(cx, cy, r, phase) {
    const x = this.ctx, waxing = phase <= 180, half = Math.PI / 2;
    const bulge = Math.cos((phase * Math.PI) / 180);
    x.beginPath();
    x.arc(cx, cy, r, -half, half, !waxing);
    x.ellipse(cx, cy, Math.max(0.01, r * Math.abs(bulge)), r, 0, half, -half, (bulge > 0) === waxing);
    x.closePath();
  }
  // Place of the moon (or the eclipsed disc) on this device
  disc(c) {
    const r = (c.size * view.size) / 2;
    if (view.x === null) return { r, cx: c.position === 'left' ? r + 40 : this.w - r - 40, cy: r + 70 };
    return { r, cx: clamp(view.x, 0, 1) * this.w, cy: clamp(view.y, 0, 1) * this.h };
  }
  moon(dt, c, phase = this.phase ?? 180) {
    // An eclipse draws its own moon
    if (this.active.includes('eclipse') && this.active.includes('moon') && phase === this.phase
      && this.shadow().type === 'lunar') return;
    const x = this.ctx, { r, cx, cy } = this.disc(c);
    const halo = x.createRadialGradient(cx, cy, r * 0.95, cx, cy, r * (1.9 + 0.08 * Math.sin(this.t * 0.6)));
    const shine = (1 - Math.cos((phase * Math.PI) / 180)) / 2;
    halo.addColorStop(0, `rgba(170,190,235,${0.1 + 0.35 * shine})`); halo.addColorStop(1, 'rgba(170,190,235,0)');
    x.fillStyle = halo; x.fillRect(cx - r * 2, cy - r * 2, r * 4, r * 4);
    x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip();
    const body = x.createRadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r);
    body.addColorStop(0, '#fbfaf5'); body.addColorStop(0.7, '#dcdcd6'); body.addColorStop(1, '#a9adb6');
    x.fillStyle = body; x.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    // Maria: soft dark seas, roughly where they are on the real near side
    for (const [dx, dy, s, o] of [[-.32,-.38,.34,.42],[.14,-.34,.22,.4],[.38,-.08,.25,.38],[.56,.16,.17,.32],
      [-.56,.02,.3,.34],[-.36,.3,.2,.3],[.02,.04,.16,.22]]) {
      const g = x.createRadialGradient(cx + dx * r, cy + dy * r, 0, cx + dx * r, cy + dy * r, s * r);
      g.addColorStop(0, `rgba(92,98,112,${o})`); g.addColorStop(0.65, `rgba(92,98,112,${o * 0.75})`);
      g.addColorStop(1, 'rgba(92,98,112,0)');
      x.fillStyle = g; x.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    }
    // Small craters; the big one at the bottom (Tycho) has rays
    x.strokeStyle = 'rgba(255,255,255,.3)'; x.lineWidth = Math.max(0.6, r * 0.012);
    for (const a of [-2.7, -2.1, -1.1, -0.4, 0.3, 2.6, 3.5]) {
      x.beginPath(); x.moveTo(cx - r * 0.08, cy + r * 0.62);
      x.lineTo(cx - r * 0.08 + Math.cos(a) * r * 0.6, cy + r * 0.62 + Math.sin(a) * r * 0.6); x.stroke();
    }
    for (const [dx, dy, s] of [[-.08,.62,.07],[-.22,-.04,.06],[.3,.45,.045],[-.45,.55,.04],[.12,.3,.03],
      [.5,-.5,.035],[-.62,-.3,.03],[.22,.68,.03]]) {
      x.fillStyle = 'rgba(255,255,255,.75)'; x.beginPath(); x.arc(cx + dx * r, cy + dy * r, s * r, 0, 7); x.fill();
      x.fillStyle = 'rgba(110,114,126,.35)'; x.beginPath();
      x.arc(cx + (dx + s * 0.25) * r, cy + (dy + s * 0.25) * r, s * r * 0.6, 0, 7); x.fill();
    }
    // Shade the dark side; south of the equator the moon is seen mirrored
    if (Math.abs(phase - 180) > 6) {
      if (this.south) { x.translate(2 * cx, 0); x.scale(-1, 1); }
      x.fillStyle = 'rgba(16,24,48,.85)';
      this.litPath(cx, cy, r + 0.5, (phase + 180) % 360);
      x.fill();
    }
    x.restore();
  }
  // What the eclipse looks like; without a real one (demo) a partial lunar eclipse
  shadow() {
    return this.eclipseNow || { type: 'lunar', amount: 0.7, dx: 2.0, dy: -1.1, ratio: 2.7 };
  }
  eclipse(dt, c) {
    const x = this.ctx, e = this.shadow(), { r, cx, cy } = this.disc(c);
    if (e.type === 'lunar') {
      this.moon(dt, c, 180);
      x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip();
      // The earth's shadow; a totally eclipsed moon turns copper red
      x.fillStyle = e.amount >= 0.99 ? 'rgba(130,40,15,.72)' : 'rgba(45,14,12,.82)';
      x.shadowColor = x.fillStyle; x.shadowBlur = r * 0.25;
      x.beginPath(); x.arc(cx + e.dx * r, cy + e.dy * r, e.ratio * r, 0, 7); x.fill();
      x.restore();
      return;
    }
    x.fillStyle = `rgba(8,12,35,${0.45 * e.amount * e.amount})`;
    x.fillRect(0, 0, this.w, this.h);
    const glow = x.createRadialGradient(cx, cy, r * 0.9, cx, cy, r * 2.2);
    glow.addColorStop(0, 'rgba(255,220,130,.6)'); glow.addColorStop(1, 'rgba(255,220,130,0)');
    x.fillStyle = glow; x.fillRect(cx - r * 2.2, cy - r * 2.2, r * 4.4, r * 4.4);
    x.fillStyle = '#ffd35c'; x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fill();
    x.save(); x.beginPath(); x.arc(cx, cy, r, 0, 7); x.clip();
    x.fillStyle = '#141a30';
    x.beginPath(); x.arc(cx + e.dx * r, cy + e.dy * r, e.ratio * r, 0, 7); x.fill();
    x.restore();
  }
  meteors(dt, c) {
    const x = this.ctx;
    // More meteors in the sky (per hour) means more of them on screen, and faster
    const f = Math.min(2, Math.max(0.15, (this.rate ?? 100) / 100)), speed = 0.6 + 0.6 * f;
    this.nextMeteor = Math.min(this.nextMeteor - dt, 90 / (c.per_minute * f * (c.intensity || 1)));
    if (this.nextMeteor <= 0) {
      this.shooting.push({ x: rnd(this.w * 0.2, this.w * 1.1), y: rnd(0, this.h * 0.4), vx: -rnd(450, 750) * speed, vy: rnd(200, 380) * speed, life: 1 });
      this.nextMeteor = (60 / Math.max(0.1, c.per_minute * f * (c.intensity || 1))) * rnd(0.3, 1.7);
    }
    this.shooting = this.shooting.filter((m) => (m.life -= dt) > 0);
    for (const m of this.shooting) {
      m.x += m.vx * dt; m.y += m.vy * dt;
      const g = x.createLinearGradient(m.x, m.y, m.x - m.vx * 0.22, m.y - m.vy * 0.22);
      g.addColorStop(0, `rgba(255,250,225,${m.life})`); g.addColorStop(1, 'rgba(140,180,255,0)');
      x.strokeStyle = g; x.lineWidth = 2.2; x.beginPath();
      x.moveTo(m.x, m.y); x.lineTo(m.x - m.vx * 0.22, m.y - m.vy * 0.22); x.stroke();
    }
  }
  fireworks(dt, c) {
    this.nextRocket -= dt;
    if (this.nextRocket <= 0) {
      const cx = rnd(this.w * 0.1, this.w * 0.9), cy = rnd(this.h * 0.1, this.h * 0.5), hue = rnd(0, 360);
      for (let i = 0; i < 60; i++) {
        const a = rnd(0, 6.283), v = rnd(30, 190);
        this.sparks.push({ x: cx, y: cy, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: rnd(0.8, 1.6), hue });
      }
      this.nextRocket = (c.interval / (c.intensity || 1)) * rnd(0.5, 1.5);
    }
    this.sparks = this.sparks.filter((s) => (s.life -= dt) > 0);
    for (const s of this.sparks) {
      s.vy += 70 * dt; s.x += s.vx * dt; s.y += s.vy * dt;
      this.ctx.fillStyle = `hsla(${s.hue},95%,62%,${Math.min(1, s.life)})`;
      this.ctx.fillRect(s.x, s.y, 3, 3);
    }
  }
  // A fixed set of particles per effect, scaled to screen size and intensity
  set(key, n, make) {
    return this.parts[key] ||= Array.from({ length: Math.max(1, Math.round(n * this.scale(key))) },
      () => ({ x: rnd(0, this.w), y: rnd(0, this.h), p: rnd(0, 7), s: rnd(0.7, 1.3), k: Math.floor(rnd(0, 60)), ...make?.() }));
  }
  // Moves a particle and lets it come back on the other side
  drift(o, vx, vy, dt) {
    const m = 60, w = this.w + 2 * m, h = this.h + 2 * m;
    o.x = (((o.x + vx * dt + m) % w) + w) % w - m;
    o.y = (((o.y + vy * dt + m) % h) + h) % h - m;
  }
  hail(dt) {
    const x = this.ctx;
    x.fillStyle = 'rgba(235,245,255,.95)'; x.strokeStyle = 'rgba(70,110,170,.7)'; x.lineWidth = 1;
    for (const o of this.set('hail', 90)) {
      this.drift(o, this.push * 90, 700 * o.s, dt);
      x.beginPath(); x.arc(o.x, o.y, 3 * o.s, 0, 7); x.fill(); x.stroke();
    }
  }
  wind(dt) {
    const x = this.ctx, dir = this.push < 0 ? -1 : 1;
    for (const o of this.set('wind', 22)) {
      this.drift(o, dir * 260 * o.s, Math.sin(this.t * 2 + o.p) * 90 + 25, dt);
      x.save(); x.translate(o.x, o.y); x.rotate(this.t * 3 * o.s + o.p); x.scale(o.s, o.s);
      x.fillStyle = `hsl(${20 + (o.k % 4) * 14},75%,45%)`;
      x.beginPath(); x.moveTo(-10, 0); x.quadraticCurveTo(0, -8, 10, 0); x.quadraticCurveTo(0, 8, -10, 0); x.fill();
      x.restore();
    }
  }
  clouds(dt) {
    const x = this.ctx;
    for (const o of this.set('clouds', 6, () => ({ y: rnd(0, this.h * 0.22) }))) {
      o.x += (8 + this.push * 14) * o.s * dt;
      if (o.x > this.w + 200) o.x = -200; else if (o.x < -200) o.x = this.w + 200;
      for (const [dx, dy, r] of [[-70, 12, 55], [-15, -10, 75], [50, 5, 62], [95, 20, 40]]) {
        const cx = o.x + dx * o.s, cy = o.y + dy * o.s, g = x.createRadialGradient(cx, cy, 0, cx, cy, r * o.s);
        g.addColorStop(0, 'rgba(160,175,195,.34)'); g.addColorStop(1, 'rgba(160,175,195,0)');
        x.fillStyle = g; x.fillRect(cx - r * o.s, cy - r * o.s, 2 * r * o.s, 2 * r * o.s);
      }
    }
  }
  sun() {
    if (this.active.includes('eclipse') && this.shadow().type === 'solar') return;
    const x = this.ctx, cx = this.w - 60, cy = 40, far = Math.max(this.w, this.h) * 0.8;
    const glow = x.createRadialGradient(cx, cy, 0, cx, cy, far * 0.45);
    glow.addColorStop(0, 'rgba(255,210,80,.55)'); glow.addColorStop(1, 'rgba(255,210,80,0)');
    x.fillStyle = glow; x.fillRect(0, 0, this.w, this.h);
    x.fillStyle = 'rgba(255,215,110,.08)';
    for (let i = 0; i < 9; i++) {
      const a = i * 0.7 + this.t * 0.04;
      x.beginPath(); x.moveTo(cx, cy);
      x.lineTo(cx + Math.cos(a) * far, cy + Math.sin(a) * far);
      x.lineTo(cx + Math.cos(a + 0.16) * far, cy + Math.sin(a + 0.16) * far); x.fill();
    }
  }
  stars() {
    const x = this.ctx;
    for (const o of this.set('stars', 90, () => ({ y: rnd(0, this.h * 0.6) }))) {
      const a = 0.35 + 0.65 * Math.abs(Math.sin(this.t * o.s + o.p));
      x.fillStyle = `rgba(255,246,200,${a})`; x.shadowColor = 'rgba(80,100,180,.9)'; x.shadowBlur = 4;
      x.fillRect(o.x, o.y, 2 * o.s, 2 * o.s);
    }
    x.shadowBlur = 0;
  }
  christmas() {
    const x = this.ctx, span = 180, gap = 36;
    x.strokeStyle = 'rgba(40,90,50,.9)'; x.lineWidth = 2; x.beginPath(); x.moveTo(0, 4);
    for (let s = 0; s < this.w; s += span) x.quadraticCurveTo(s + span / 2, 44, s + span, 4);
    x.stroke();
    for (let i = 0, px = gap / 2; px < this.w; px += gap, i++) {
      const u = (px % span) / span, py = 4 + 80 * u * (1 - u) + 7;
      const on = (Math.floor(this.t * 1.5) + i) % 3 !== 0, hue = [0, 45, 130, 215][i % 4];
      x.fillStyle = `hsla(${hue},90%,${on ? 58 : 32}%,1)`; x.shadowColor = x.fillStyle; x.shadowBlur = on ? 14 : 0;
      x.beginPath(); x.ellipse(px, py, 4.5, 7, 0, 0, 7); x.fill();
    }
    x.shadowBlur = 0;
  }
  hearts(dt) {
    const x = this.ctx;
    for (const o of this.set('hearts', 24)) {
      this.drift(o, Math.sin(this.t + o.p) * 18, -45 * o.s, dt);
      x.save(); x.translate(o.x, o.y); x.scale(o.s, o.s);
      x.fillStyle = o.k % 2 ? 'rgba(232,50,90,.85)' : 'rgba(255,120,160,.85)';
      x.beginPath(); x.moveTo(0, 10);
      x.bezierCurveTo(-18, -4, -8, -16, 0, -6); x.bezierCurveTo(8, -16, 18, -4, 0, 10); x.fill();
      x.restore();
    }
  }
  balloons(dt) {
    const x = this.ctx;
    for (const o of this.set('balloons', 12)) {
      this.drift(o, Math.sin(this.t * 0.7 + o.p) * 16 + this.push * 12, -55 * o.s, dt);
      x.save(); x.translate(o.x, o.y); x.scale(o.s, o.s);
      x.strokeStyle = 'rgba(120,120,130,.7)'; x.lineWidth = 1;
      x.beginPath(); x.moveTo(0, 24); x.quadraticCurveTo(Math.sin(this.t * 2 + o.p) * 9, 45, 0, 66); x.stroke();
      x.fillStyle = `hsla(${(o.k % 6) * 60},80%,55%,.9)`;
      x.beginPath(); x.ellipse(0, 0, 17, 22, 0, 0, 7); x.fill();
      x.beginPath(); x.moveTo(0, 20); x.lineTo(-4, 26); x.lineTo(4, 26); x.fill();
      x.fillStyle = 'rgba(255,255,255,.45)'; x.beginPath(); x.ellipse(-6, -9, 4, 7, 0.5, 0, 7); x.fill();
      x.restore();
    }
  }
  halloween(dt) {
    const x = this.ctx;
    x.fillStyle = 'rgba(45,25,60,.92)';
    for (const o of this.set('halloween', 10, () => ({ dir: Math.random() < 0.5 ? -1 : 1 }))) {
      this.drift(o, o.dir * 120 * o.s, Math.sin(this.t * 3 + o.p) * 80, dt);
      const flap = Math.sin(this.t * 14 * o.s + o.p) * 9;
      x.save(); x.translate(o.x, o.y); x.scale(o.s, o.s);
      for (const side of [-1, 1]) {
        x.beginPath(); x.moveTo(0, -3);
        x.quadraticCurveTo(side * 14, -14 - flap, side * 30, -flap);
        x.quadraticCurveTo(side * 22, 0, side * 18, 6 - flap / 2);
        x.quadraticCurveTo(side * 12, 1, side * 8, 7); x.lineTo(0, 5); x.fill();
      }
      x.beginPath(); x.ellipse(0, 1, 5, 8, 0, 0, 7); x.fill();
      x.beginPath(); x.moveTo(-5, -5); x.lineTo(-3, -12); x.lineTo(0, -6); x.lineTo(3, -12); x.lineTo(5, -5); x.fill();
      x.restore();
    }
  }
  sinterklaas(dt) {
    const x = this.ctx;
    for (const o of this.set('sinterklaas', 40)) {
      this.drift(o, this.push * 30, 170 * o.s, dt);
      x.save(); x.translate(o.x, o.y); x.rotate(this.t * 2 + o.p); x.scale(o.s, o.s);
      x.fillStyle = o.k % 3 ? '#a9652a' : '#c98a45';
      x.beginPath(); x.ellipse(0, 0, 8, 6.5, 0, 0, 7); x.fill();
      x.fillStyle = 'rgba(80,40,10,.6)'; x.fillRect(-3, -2, 2, 2); x.fillRect(2, 1, 2, 2);
      x.restore();
    }
  }
  // The animal as a gold figure, made once from the emoji of this device
  animal() {
    const n = this.zodiac ?? 7;
    if (this.figure?.n === n) return this.figure;
    const c = document.createElement('canvas');
    c.width = c.height = 96;
    const x = c.getContext('2d');
    x.font = '72px "Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji", sans-serif';
    x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(ZODIAC[n], 48, 52);
    x.globalCompositeOperation = 'source-in'; x.fillStyle = '#ffe08a'; x.fillRect(0, 0, 96, 96);
    c.n = n;
    return (this.figure = c);
  }
  lanterns() {
    const x = this.ctx, figure = this.animal();
    const n = Math.max(2, Math.round((this.w / 190) * (this.cfg.lanterns.intensity ?? this.cfg.general.intensity)));
    const size = clamp(this.w / 520, 0.7, 1.1);
    for (let i = 0; i < n; i++) {
      const px = ((i + 0.5) * this.w) / n, cord = 22 + ((i * 53) % 90);
      const swing = Math.sin(this.t * 0.9 + i * 1.7) * 0.07;
      const light = 0.85 + 0.1 * Math.sin(this.t * 3.1 + i * 2.3) + 0.05 * Math.sin(this.t * 8.3 + i);
      x.save(); x.translate(px, -4); x.rotate(swing);
      x.strokeStyle = 'rgba(150,100,40,.9)'; x.lineWidth = 1.5;
      x.beginPath(); x.moveTo(0, 0); x.lineTo(0, cord); x.stroke();
      x.translate(0, cord); x.scale(size, size);
      const halo = x.createRadialGradient(0, 45, 10, 0, 45, 85);
      halo.addColorStop(0, `rgba(255,150,50,${0.45 * light})`); halo.addColorStop(1, 'rgba(255,150,50,0)');
      x.fillStyle = halo; x.fillRect(-85, -40, 170, 170);
      // Paper lit from the inside
      const paper = x.createRadialGradient(0, 45, 4, 0, 45, 46);
      paper.addColorStop(0, `rgba(255,${Math.round(190 * light)},80,1)`);
      paper.addColorStop(0.55, '#e0301e'); paper.addColorStop(1, '#9c120d');
      x.fillStyle = paper; x.beginPath(); x.ellipse(0, 45, 40, 36, 0, 0, 7); x.fill();
      x.strokeStyle = 'rgba(255,200,90,.35)'; x.lineWidth = 1;
      for (const rib of [15, 29]) { x.beginPath(); x.ellipse(0, 45, rib, 36, 0, 0, 7); x.stroke(); }
      x.drawImage(figure, -23, 22, 46, 46);
      x.fillStyle = '#d9a520';
      x.fillRect(-17, 3, 34, 8); x.fillRect(-17, 79, 34, 8);
      x.strokeStyle = '#e8b830'; x.lineWidth = 1.4;
      for (let k = -3; k <= 3; k++) {
        x.beginPath(); x.moveTo(k * 2, 87);
        x.quadraticCurveTo(k * 3, 100, k * 3 + Math.sin(this.t * 1.6 + i + k / 3) * 3, 114); x.stroke();
      }
      x.restore();
    }
  }
  confetti(dt) {
    const x = this.ctx;
    for (const o of this.set('confetti', 110)) {
      this.drift(o, Math.sin(this.t + o.p) * 30 + this.push * 40, 90 * o.s, dt);
      x.save(); x.translate(o.x, o.y); x.rotate(this.t * 4 * o.s + o.p); x.scale(1, Math.cos(this.t * 5 + o.p));
      // Mostly orange, with some colour in between
      x.fillStyle = `hsl(${o.k % 3 ? 28 : (o.k % 6) * 60},95%,55%)`; x.fillRect(-4, -6, 8, 12);
      x.restore();
    }
  }
  destroy() {
    cancelAnimationFrame(this.frame);
    window.removeEventListener('resize', this.onResize);
    this.canvas.remove();
  }
}

let data = { active: [], settings: null };
let sky = null;

/* Hold the moon to move it. The overlay itself never catches a tap. */
const HOLD = 450; // just before the hold action of Home Assistant cards (500 ms)
const WORDS = {
  nl: ['Kleiner', 'Groter', 'Vager', 'Feller', 'Standaard', 'Klaar'],
  en: ['Smaller', 'Larger', 'Fainter', 'Brighter', 'Reset', 'Done'],
  de: ['Kleiner', 'Größer', 'Blasser', 'Kräftiger', 'Standard', 'Fertig'],
  fr: ['Plus petit', 'Plus grand', 'Plus pâle', 'Plus vif', 'Par défaut', 'OK'],
};
let press = null;  // waiting for the hold
let drag = null;   // finger is moving the moon
let editor = null; // layer with the buttons

const moonAt = (px, py) => {
  const kind = sky && ['eclipse', 'moon'].find((k) => sky.active.includes(k));
  if (!kind) return null;
  const d = sky.disc(sky.cfg[kind]);
  return Math.hypot(px - d.cx, py - d.cy) <= Math.max(d.r, 24) ? d : null;
};

const closeEditor = () => { editor?.remove(); editor = null; drag = null; };

// The buttons sit on the side away from the moon, clear of the header and of bars at the bottom
const placeBar = () => {
  const bar = editor?.firstChild;
  const kind = sky && ['eclipse', 'moon'].find((k) => sky.active.includes(k));
  if (!bar || !kind) return;
  const high = sky.disc(sky.cfg[kind]).cy < sky.h / 2;
  Object.assign(bar.style, high ? { top: 'auto', bottom: '22%' } : { top: '18%', bottom: 'auto' });
};

const openEditor = () => {
  if (editor) return;
  editor = document.createElement('div');
  editor.className = 'firmament-editor';
  Object.assign(editor.style, { position: 'fixed', inset: '0', zIndex: 2147483647, touchAction: 'none', cursor: 'move' });
  const bar = document.createElement('div');
  Object.assign(bar.style, { position: 'absolute', left: '50%', bottom: '22%', transform: 'translateX(-50%)',
    display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '8px', width: 'max-content', maxWidth: '92vw',
    padding: '10px', borderRadius: '16px', background: 'rgba(20,24,38,.92)', cursor: 'default' });
  const lang = document.querySelector('home-assistant')?.hass?.language || navigator.language;
  const changes = [
    () => { view.size = clamp(view.size - 0.15, 0.25, 2); },
    () => { view.size = clamp(view.size + 0.15, 0.25, 2); },
    () => { view.alpha = clamp(view.alpha - 0.15, 0.15, 1); },
    () => { view.alpha = clamp(view.alpha + 0.15, 0.15, 1); },
    () => { view = plain(); },
    closeEditor,
  ];
  (WORDS[lang.slice(0, 2)] || WORDS.en).forEach((word, i) => {
    const button = document.createElement('button');
    button.textContent = word;
    Object.assign(button.style, { font: '14px sans-serif', padding: '10px 14px', border: '0', borderRadius: '10px',
      background: i === 5 ? '#4c6ef5' : '#39415c', color: '#fff', cursor: 'pointer' });
    button.onclick = () => { changes[i](); saveView(); placeBar(); };
    bar.appendChild(button);
  });
  bar.addEventListener('pointerdown', (e) => e.stopPropagation());
  editor.appendChild(bar);
  editor.addEventListener('pointerdown', (e) => {
    const d = moonAt(e.clientX, e.clientY);
    if (d) drag = { dx: d.cx - e.clientX, dy: d.cy - e.clientY };
  });
  document.body.appendChild(editor);
  placeBar();
};

window.addEventListener('pointerdown', (e) => {
  if (editor || !e.isPrimary || e.button) return;
  const d = moonAt(e.clientX, e.clientY);
  if (!d) return;
  press = { x: e.clientX, y: e.clientY, timer: setTimeout(() => {
    drag = { dx: d.cx - press.x, dy: d.cy - press.y };
    press = null;
    // Tells Home Assistant to drop the tap or hold of the card underneath
    document.dispatchEvent(new Event('touchcancel'));
    const swallow = (ev) => { ev.stopPropagation(); ev.preventDefault(); };
    window.addEventListener('click', swallow, true);
    window.addEventListener('pointerup', () => setTimeout(() => window.removeEventListener('click', swallow, true), 50), { once: true });
    openEditor();
  }, HOLD) };
}, true);

const release = () => {
  if (press) { clearTimeout(press.timer); press = null; }
  if (drag) { drag = null; saveView(); placeBar(); }
};
window.addEventListener('pointerup', release, true);
window.addEventListener('pointercancel', release, true);
window.addEventListener('pointermove', (e) => {
  if (press && Math.hypot(e.clientX - press.x, e.clientY - press.y) > 10) release();
  if (!drag || !sky) return;
  view.x = clamp((e.clientX + drag.dx) / sky.w, 0, 1);
  view.y = clamp((e.clientY + drag.dy) / sky.h, 0, 1);
}, true);
// Keep the page from scrolling or opening a menu under a held finger
window.addEventListener('touchmove', (e) => { if (drag) e.preventDefault(); }, { capture: true, passive: false });
window.addEventListener('contextmenu', (e) => { if (press || editor) e.preventDefault(); }, true);
let subscribed = null;
let started = 0;
let shownFor = '';
// ?firmament=off switches this device off until ?firmament=on
const remember = (value) => {
  try {
    if (value === 'off') localStorage.setItem('firmament-off', '1');
    if (value === 'on') localStorage.removeItem('firmament-off');
    return localStorage.getItem('firmament-off') === '1';
  } catch (err) {
    return value === 'off';
  }
};

const update = () => {
  const cfg = data.settings;
  let url = new URLSearchParams(window.location.search).get('firmament');
  const off = remember(url);
  if (url === 'on' || url === 'off') url = null;
  const page = window.location.pathname.replace(/^\/+|\/+$/g, '');
  let active = data.active;
  if (off) active = [];
  const user = document.querySelector('home-assistant')?.hass?.user?.id;
  if (cfg?.general.hidden_users?.includes(user)) active = [];
  if (url) active = url === 'all' ? KINDS : url.split(',').filter((k) => KINDS.includes(k));
  // Short mode: play after opening a page or when the weather changes
  const now = `${page}|${active.join()}`;
  if (now !== shownFor) { shownFor = now; started = Date.now(); }
  // Each effect may have its own play time and dashboards
  active = active.filter((k) => {
    const seconds = cfg?.[k]?.play_seconds ?? cfg?.general.play_seconds;
    if (seconds && Date.now() - started > seconds * 1000) return false;
    // An effect with its own list replaces both general lists
    const own = cfg?.[k];
    const rule = own?.dashboards?.length || own?.exclude_dashboards?.length ? own : cfg?.general;
    const here = (list) => (list || []).some((o) => page === o || page.startsWith(`${o}/`));
    return (!rule?.dashboards?.length || here(rule.dashboards)) && !here(rule?.exclude_dashboards);
  });
  const still = cfg?.general.reduced_motion && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!cfg || document.hidden || still || !active.length) {
    sky?.destroy(); sky = null;
    closeEditor();
    return;
  }
  const key = JSON.stringify([cfg, data.boost]);
  if (sky && sky.key !== key) { sky.destroy(); sky = null; }
  if (!sky) {
    sky = new Sky({ ...cfg, boost: data.boost || {}, fps: cfg.general.fps, opacity: cfg.general.opacity, z_index: 5 });
    sky.key = key;
  }
  sky.active = active;
  sky.push = data.wind || 0;
  sky.phase = data.phase ?? 180;
  sky.zodiac = data.zodiac;
  sky.south = data.south;
  sky.eclipseNow = data.eclipse;
  const preview = new URLSearchParams(window.location.search).get('rate');
  sky.rate = preview ? Number(preview) || 0 : data.meteor_rate;
};

const connect = async () => {
  const hass = document.querySelector('home-assistant')?.hass;
  if (!hass?.connection || subscribed === hass.connection) return;
  subscribed = hass.connection;
  try {
    await subscribed.subscribeMessage((msg) => { data = msg; update(); }, { type: 'firmament/subscribe' });
  } catch (err) {
    subscribed = null;
  }
};

setInterval(() => { connect(); update(); }, 2000);
window.addEventListener('location-changed', () => { closeEditor(); update(); });
document.addEventListener('visibilitychange', update);
connect();
})();
