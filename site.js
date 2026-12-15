/* Mobile menu */
(function () {
  var b = document.getElementById('burger'), m = document.getElementById('mnav');
  if (!b || !m) return;
  function set(open) {
    b.setAttribute('aria-expanded', open ? 'true' : 'false');
    b.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
    if (open) m.removeAttribute('hidden'); else m.setAttribute('hidden', '');
    document.body.classList.toggle('menu-open', open);
  }
  b.addEventListener('click', function () { set(b.getAttribute('aria-expanded') !== 'true'); });
  m.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
})();

/* Hero: profundidad (eje Z) con parallax al hacer scroll y al mover el cursor */
(function () {
  var v = document.getElementById('h2v');
  if (!v || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var raf = 0, mx = 0, my = 0, sy = 0;
  function apply() { raf = 0; v.style.setProperty('--mx', mx.toFixed(3)); v.style.setProperty('--my', my.toFixed(3)); v.style.setProperty('--sy', sy.toFixed(1)); }
  function req() { if (!raf) raf = requestAnimationFrame(apply); }
  addEventListener('scroll', function () { sy = Math.min(Math.max(scrollY, 0), 700); req(); }, { passive: true });
  if (matchMedia('(hover: hover)').matches) {
    var hero = v.closest('.hero');
    hero.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); mx = ((e.clientX - r.left) / r.width - .5) * 2; my = ((e.clientY - r.top) / r.height - .5) * 2; req(); });
    hero.addEventListener('pointerleave', function () { mx = 0; my = 0; req(); });
  }
  sy = scrollY; req();
})();
