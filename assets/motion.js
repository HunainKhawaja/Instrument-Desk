/* Instrument Desk / projected 3D geometry, no external scripts or assets. */
(() => {
  'use strict';
  if (window.__instrumentMotion) return;
  const doc = document, root = doc.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  let stored = false;
  try { stored = localStorage.getItem('instrument-motion-paused') === 'true'; } catch (_) {}
  let paused = reduced.matches || stored, frame = 0, time = 0, last = 0;
  let current = null, pulse = 0, hue = 174, targetHue = 174, variant = 0;
  let width = innerWidth, height = innerHeight, dpr = 1;
  let pointer = {x: .55, y: .35}, eased = {...pointer}, activeCard = null;
  let hero = null, heroCtx = null, heroW = 0, heroH = 0;
  const rows = 24, cols = 48, count = rows * cols;
  const points = Array.from({length: count}, () => [0, 0, 0]);
  let targets = shape(0, 0);
  points.forEach((p, i) => p.splice(0, 3, ...targets[i]));
  const stars = Array.from({length: 72}, (_, i) => ({x: ((i * 317 + 127) % 997) / 997, y: ((i * 179 + 53) % 991) / 991, r: .5 + (i % 3) * .45}));
  const layer = doc.createElement('div');
  layer.id = 'desk-atmosphere'; layer.setAttribute('aria-hidden', 'true');
  layer.innerHTML = '<canvas id="desk-space"></canvas><div class="fx-ambient"></div><div class="fx-scan"></div>';
  doc.body.append(layer);
  const canvas = layer.querySelector('canvas'), ctx = canvas.getContext('2d');
  const controls = doc.createElement('div');
  controls.id = 'desk-motion-controls';
  controls.innerHTML = '<button type="button" class="fx-motion-toggle" aria-label="Pause visual animations"></button><button type="button" class="fx-replay" aria-label="Replay intro animation" title="Replay intro">↻</button>';
  doc.body.append(controls);
  const toggle = controls.querySelector('.fx-motion-toggle');
  const intro = doc.createElement('div');
  intro.id = 'desk-intro'; intro.setAttribute('role', 'status'); intro.setAttribute('aria-label', 'Preparing Instrument Desk');
  intro.innerHTML = '<div class="fx-intro-grid"></div><div class="fx-intro-content"><div class="fx-orbit"><span></span><span></span><span></span><b>i.</b></div><div class="fx-eyebrow">WELCOME TO YOUR WORKSPACE</div><h2>Instrument <span>Desk</span></h2><p>Bringing every dimension into focus.</p><div class="fx-loading-track"><i></i></div><small>PREPARING YOUR WORKSPACE</small><button type="button" class="fx-skip">Enter workspace <span>↗</span></button></div>';
  let introTimer, introStarted = performance.now();
  function dismissIntro() {
    clearTimeout(introTimer);
    if (!intro.isConnected) return;
    intro.classList.add('fx-intro-out');
    setTimeout(() => intro.remove(), paused ? 0 : 550);
  }
  function showIntro() {
    if (paused) return;
    intro.classList.remove('fx-intro-out');
    doc.body.append(intro); introStarted = performance.now();
    clearTimeout(introTimer); introTimer = setTimeout(dismissIntro, 2300);
  }
  intro.querySelector('button').addEventListener('click', dismissIntro);
  controls.querySelector('.fx-replay').addEventListener('click', showIntro);
  toggle.addEventListener('click', () => {
    paused = !paused;
    try { localStorage.setItem('instrument-motion-paused', String(paused)); } catch (_) {}
    applyMotion();
  });
  reduced.addEventListener('change', () => {
    if (reduced.matches) paused = true;
    else { try { paused = localStorage.getItem('instrument-motion-paused') === 'true'; } catch (_) { paused = false; } }
    applyMotion();
  });
  function applyMotion() {
    root.dataset.deskMotion = paused ? 'paused' : 'running';
    toggle.textContent = paused ? '◉  Motion off' : '◌  Motion on';
    toggle.setAttribute('aria-pressed', String(!paused));
    toggle.setAttribute('aria-label', paused ? 'Enable visual animations' : 'Pause visual animations');
    controls.querySelector('.fx-replay').disabled = paused;
    if (paused) { dismissIntro(); resetCard(); }
    cancelAnimationFrame(frame); frame = 0; last = 0;
    paint();
    if (!paused && !doc.hidden) frame = requestAnimationFrame(tick);
  }
  function shape(group, seed) {
    const result = [], twist = .12 * (seed % 7);
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const u = c / cols * Math.PI * 2, v = r / (rows - 1) * Math.PI * 2;
      let x, y, z;
      switch (group % 6) {
        case 0: { // Orbital torus: different root methods vary its twist.
          const ring = 1 + .08 * Math.sin(3 * u + twist), tube = .36 + twist * .1;
          x = (ring + tube * Math.cos(v)) * Math.cos(u);
          y = (ring + tube * Math.cos(v)) * Math.sin(u);
          z = tube * Math.sin(v) + .18 * Math.sin(2 * u + twist); break;
        }
        case 1: { // Spherical error/precision field.
          const phi = v / 2, radius = 1.12 + .12 * Math.sin(5 * u + twist) * Math.sin(phi);
          x = radius * Math.sin(phi) * Math.cos(u); y = radius * Math.cos(phi); z = radius * Math.sin(phi) * Math.sin(u); break;
        }
        case 2: { // Interpolation wave surface.
          x = (c / (cols - 1) - .5) * 2.7; y = (r / (rows - 1) - .5) * 2.2;
          z = .48 * Math.sin(x * 2.3 + twist) * Math.cos(y * 2); break;
        }
        case 3: { // Integral envelope.
          const rad = .85 + .25 * Math.cos(v * 2 + twist);
          x = rad * Math.cos(u); y = (r / (rows - 1) - .5) * 2.5; z = rad * Math.sin(u); break;
        }
        case 4: { // Helical differential flow.
          const a = u + v * 1.5 + twist;
          x = (1 + .2 * Math.cos(u)) * Math.cos(a); y = (r / (rows - 1) - .5) * 2.3; z = (1 + .2 * Math.sin(u)) * Math.sin(a); break;
        }
        default: { // Superellipsoid for matrix / linear-algebra groups.
          const power = n => Math.sign(n) * Math.pow(Math.abs(n), .45 + twist * .1);
          x = power(Math.sin(v / 2)) * power(Math.cos(u)); y = power(Math.cos(v / 2)); z = power(Math.sin(v / 2)) * power(Math.sin(u));
        }
      }
      result.push([x, y, z]);
    }
    return result;
  }
  function resize() {
    width = innerWidth; height = innerHeight; dpr = Math.min(devicePixelRatio || 1, width < 700 ? 1.25 : 1.6);
    canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr);
    canvas.style.width = width + 'px'; canvas.style.height = height + 'px';
    if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    measureHero(); syncIndicators(); if (paused) paint();
  }
  function measureHero() {
    const next = doc.getElementById('desk-hero-canvas');
    if (!next) return;
    if (next !== hero) { if (hero) resizeObserver.unobserve(hero); hero = next; heroCtx = hero.getContext('2d'); resizeObserver.observe(hero); }
    const box = hero.getBoundingClientRect();
    if (heroW !== box.width || heroH !== box.height || hero.width !== Math.round(box.width * dpr)) {
      heroW = box.width; heroH = box.height;
      hero.width = Math.round(heroW * dpr); hero.height = Math.round(heroH * dpr);
      heroCtx?.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
  }
  function project(p, spin, scale, cx, cy) {
    const ay = spin + (eased.x - .5) * .55, ax = .68 + (eased.y - .5) * .35;
    const x = p[0] * Math.cos(ay) + p[2] * Math.sin(ay), z = -p[0] * Math.sin(ay) + p[2] * Math.cos(ay);
    const y = p[1] * Math.cos(ax) - z * Math.sin(ax), depth = p[1] * Math.sin(ax) + z * Math.cos(ax);
    const perspective = 4.2 / (4.2 + depth);
    return [cx + x * scale * perspective, cy + y * scale * perspective, depth];
  }
  function paint() {
    if (ctx) {
      ctx.clearRect(0, 0, width, height);
      for (let i = 0; i < stars.length; i++) {
        const s = stars[i], a = .18 + .14 * Math.sin(time * .4 + i);
        ctx.fillStyle = `hsla(${hue},65%,78%,${a})`;
        ctx.beginPath(); ctx.arc(s.x * width + (eased.x - .5) * (i % 4) * 8, s.y * height + Math.sin(time * .16 + i) * 8, s.r, 0, 6.283); ctx.fill();
      }
      const horizon = height * .62;
      ctx.lineWidth = .65; ctx.strokeStyle = `hsla(${hue},62%,63%,.085)`;
      for (let j = -12; j <= 12; j++) {
        ctx.beginPath(); ctx.moveTo(width * .55 + j * 18, horizon); ctx.lineTo(width * .55 + j * 190, height); ctx.stroke();
      }
      for (let j = 0; j < 12; j++) {
        const t = ((j / 12 + time * .012) % 1), y = horizon + t * t * (height - horizon);
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(width, y); ctx.stroke();
      }
      // A wide projected wave changes phase and color with each method.
      for (let r = 0; r < 9; r++) {
        ctx.beginPath(); ctx.strokeStyle = `hsla(${hue},70%,65%,${.07 + pulse * .04})`;
        for (let c = 0; c <= 64; c++) {
          const x = c / 64 * width, y = height * .78 + r * 18 + Math.sin(c * .12 + time * .3 + variant * .6) * (20 + r * 4);
          if (c === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    }
    if (!heroCtx || !hero?.isConnected || !heroW) return;
    const b = hero.getBoundingClientRect();
    if (b.bottom < 0 || b.top > height) return;
    const g = heroCtx, cx = heroW * .5, cy = heroH * .49, scale = Math.min(heroW * .27, heroH * .30);
    g.clearRect(0, 0, heroW, heroH);
    const halo = g.createRadialGradient(cx, cy, 0, cx, cy, scale * 1.9);
    halo.addColorStop(0, `hsla(${hue},80%,55%,.14)`); halo.addColorStop(1, `hsla(${hue},70%,55%,0)`);
    g.fillStyle = halo; g.fillRect(0, 0, heroW, heroH);
    const projected = points.map(p => project(p, time * .18, scale * (1 + pulse * .06), cx, cy));
    g.lineWidth = .65;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const i = r * cols + c, a = projected[i];
      const alpha = Math.max(.08, .64 - (a[2] + 1) * .16);
      const tone = c % 8 < 2 ? 30 : hue;
      g.strokeStyle = `hsla(${tone},85%,70%,${alpha})`;
      if (r % 2 === 0) { const b = projected[r * cols + (c + 1) % cols]; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
      if (r < rows - 1 && c % 2 === 0) { const b = projected[i + cols]; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
      if (c % 6 === 0 && r % 3 === 0) { g.fillStyle = `hsla(${tone},90%,82%,${alpha + .2})`; g.beginPath(); g.arc(a[0], a[1], a[2] < 0 ? 1.7 : 1, 0, 6.283); g.fill(); }
    }
    // Thin orbital path and its moving tracer.
    g.strokeStyle = `hsla(${hue},70%,65%,.2)`; g.beginPath(); g.ellipse(cx, cy + scale * .12, scale * 1.7, scale * .55, -.25, 0, 6.283); g.stroke();
    const a = time * .7, ex = Math.cos(a) * scale * 1.7, ey = Math.sin(a) * scale * .55;
    g.fillStyle = '#ffbd80'; g.shadowColor = '#ffa66c'; g.shadowBlur = 12;
    g.beginPath(); g.arc(cx + ex * Math.cos(-.25) - ey * Math.sin(-.25), cy + scale * .12 + ex * Math.sin(-.25) + ey * Math.cos(-.25), 3, 0, 6.283); g.fill(); g.shadowBlur = 0;
  }
  function tick(now) {
    if (paused || doc.hidden) { frame = 0; return; }
    frame = requestAnimationFrame(tick);
    if (last && now - last < (width < 700 ? 40 : 32)) return;
    const dt = Math.min((now - (last || now)) / 1000, .06); last = now; time += dt;
    eased.x += (pointer.x - eased.x) * .07; eased.y += (pointer.y - eased.y) * .07;
    hue += (targetHue - hue) * .055; pulse *= .94;
    for (let i = 0; i < count; i++) for (let j = 0; j < 3; j++) points[i][j] += (targets[i][j] - points[i][j]) * .065;
    paint();
  }
  function animateIn(el, delay = 0) {
    if (!el || paused || !el.animate) return;
    el.getAnimations().forEach(a => a.cancel());
    el.animate([{opacity: .35, transform: 'translateY(12px) scale(.992)', filter: 'blur(3px)'}, {opacity: 1, transform: 'none', filter: 'blur(0)'}], {duration: 520, delay, easing: 'cubic-bezier(.2,.8,.2,1)'});
  }
  function syncIndicators() {
    const groups = [...doc.querySelectorAll('.st-key-navigation [role="radiogroup"], [data-testid="stSidebar"] [role="radiogroup"], .st-key-result_panel [role="tablist"]')];
    groups.forEach(group => {
      const selected = group.querySelector('label:has(input:checked), [role="tab"][aria-selected="true"]');
      if (!selected) return;
      const a = group.getBoundingClientRect(), b = selected.getBoundingClientRect();
      group.classList.add('fx-track');
      group.style.setProperty('--pill-x', `${b.left - a.left + group.scrollLeft}px`);
      group.style.setProperty('--pill-y', `${b.top - a.top + group.scrollTop}px`);
      group.style.setProperty('--pill-w', `${b.width}px`); group.style.setProperty('--pill-h', `${b.height}px`);
    });
  }
  let refreshQueued = false;
  function refreshDOM() {
    if (refreshQueued) return;
    refreshQueued = true;
    requestAnimationFrame(() => { refreshQueued = false; measureHero(); syncIndicators(); if (paused) paint(); });
  }
  const observer = new MutationObserver(refreshDOM);
  // Observe only state-changing attributes, never style (which we update ourselves).
  observer.observe(doc.body, {childList: true, subtree: true, attributes: true, attributeFilter: ['aria-selected', 'checked', 'data-state', 'hidden']});
  const resizeObserver = new ResizeObserver(refreshDOM);
  const app = doc.querySelector('.stApp'); if (app) resizeObserver.observe(app);
  function resetCard() {
    if (activeCard) { activeCard.style.removeProperty('--rx'); activeCard.style.removeProperty('--ry'); activeCard.classList.remove('fx-hovered'); activeCard = null; }
  }
  doc.addEventListener('pointermove', e => {
    if (paused || !fine.matches) return;
    pointer.x = e.clientX / width; pointer.y = e.clientY / height;
    const card = e.target.closest?.('.fx-hero, .readout, .stat, .library-card, .stButton button, .stFormSubmitButton button');
    if (card !== activeCard) { resetCard(); activeCard = card; }
    if (!card) return;
    const b = card.getBoundingClientRect(), x = (e.clientX - b.left) / b.width, y = (e.clientY - b.top) / b.height;
    card.style.setProperty('--mx', `${x * 100}%`); card.style.setProperty('--my', `${y * 100}%`);
    card.style.setProperty('--rx', `${(y - .5) * -3}deg`); card.style.setProperty('--ry', `${(x - .5) * 4}deg`);
    card.classList.add('fx-hovered');
  }, {passive: true});
  doc.addEventListener('pointerleave', resetCard);
  doc.addEventListener('change', refreshDOM, true);
  doc.addEventListener('click', e => {
    const tab = e.target.closest?.('[role="tab"]');
    const button = e.target.closest?.('button, [role="radiogroup"] label');
    if (button && !paused && !button.closest('#desk-intro, #desk-motion-controls')) {
      const b = button.getBoundingClientRect(), ripple = doc.createElement('span');
      ripple.className = 'fx-click-ring';
      ripple.style.left = `${e.detail ? e.clientX : b.left + b.width / 2}px`; ripple.style.top = `${e.detail ? e.clientY : b.top + b.height / 2}px`;
      doc.body.append(ripple); setTimeout(() => ripple.remove(), 650); pulse = .8;
    }
    if (tab) requestAnimationFrame(() => {
      syncIndicators();
      const panel = doc.getElementById(tab.getAttribute('aria-controls')); animateIn(panel);
    });
  }, true);
  // Keyboard tab selection also animates via aria-selected mutation.
  doc.addEventListener('keydown', e => {
    if (e.key === 'Escape') dismissIntro();
    if (e.target.closest?.('[role="tablist"]') && ['ArrowLeft', 'ArrowRight', 'Home', 'End', 'Enter', ' '].includes(e.key)) {
      requestAnimationFrame(() => { syncIndicators(); const tab = doc.querySelector('.st-key-result_panel [role="tab"][aria-selected="true"]'); animateIn(tab && doc.getElementById(tab.getAttribute('aria-controls'))); });
    }
  });
  window.addEventListener('resize', resize, {passive: true});
  doc.addEventListener('visibilitychange', () => {
    cancelAnimationFrame(frame); frame = 0; last = 0;
    if (!doc.hidden && !paused) frame = requestAnimationFrame(tick);
  });
  window.__instrumentMotion = {
    update(next) {
      const changed = current && (current.method !== next.method || current.view !== next.view);
      if (!current || current.method !== next.method) {
        variant = [...next.method].reduce((n, c) => n + c.charCodeAt(0), 0);
        targets = shape((next.index ?? next.group) % 6, variant);
        targetHue = [174, 203, 266, 158, 190, 32, 220, 285, 170][next.group % 9] + ((next.index ?? 0) % 4) * 9;
        root.style.setProperty('--fx-accent', `hsl(${targetHue} 76% 70%)`);
        if (paused) { hue = targetHue; points.forEach((p, i) => p.splice(0, 3, ...targets[i])); }
      }
      current = next; refreshDOM();
      if (changed) {
        pulse = 1.5;
        doc.querySelectorAll('.st-key-page_content, .st-key-workspace_header, .fx-hero-copy').forEach((el, i) => animateIn(el, i * 45));
        if (!paused) layer.querySelector('.fx-scan').animate([{transform: 'translateY(-100vh)', opacity: 0}, {opacity: .35, offset: .2}, {transform: 'translateY(100vh)', opacity: 0}], {duration: 850, easing: 'ease-out'});
      }
      if (intro.isConnected) { clearTimeout(introTimer); introTimer = setTimeout(dismissIntro, Math.max(150, 1100 - (performance.now() - introStarted))); }
    }
  };
  resize(); applyMotion(); showIntro();
})();

export default function(component) {
  if (component.data) window.__instrumentMotion?.update(component.data);
}
