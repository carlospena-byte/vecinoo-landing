/* Tour del portal: el scroll de la página desplaza una tira vertical de módulos;
   el clic en un enlace lleva la tira hasta su módulo. */
(function () {
  var track = document.getElementById('ptrack'), view = document.getElementById('pview'), strip = document.getElementById('pstrip');
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.ptab'));
  var items = Array.prototype.slice.call(document.querySelectorAll('.pitem'));
  var list = document.querySelector('.ptabs');
  if (!track || !strip || !tabs.length) return;
  var n = items.length, cur = -1, raf = 0, itemH = 0, step = 0;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mq = matchMedia('(max-width: 900px)');

  function measure() {
    if (mq.matches) { view.style.height = ''; return; }
    itemH = items[0].offsetHeight;
    step = itemH + (parseFloat(getComputedStyle(strip).rowGap) || 0);  // alto del módulo + espacio entre módulos
    view.style.height = itemH + 'px';
  }
  function metrics() {
    return { top: track.getBoundingClientRect().top + scrollY, span: Math.max(1, track.offsetHeight - innerHeight) };
  }
  function setActive(i) {
    if (i === cur) return; cur = i;
    tabs.forEach(function (t, k) {
      var on = k === i;
      if (on) t.setAttribute('aria-current', 'true'); else t.removeAttribute('aria-current');
    });
    if (list.scrollWidth > list.clientWidth) {
      var t = tabs[i];
      list.scrollTo({ left: t.offsetLeft - (list.clientWidth - t.offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' });
    }
  }
  function update() {
    raf = 0;
    if (mq.matches) { strip.style.transform = ''; return; }
    var m = metrics(), p = Math.min(1, Math.max(0, (scrollY - m.top) / m.span));
    var pos = p * (n - 1);                       // 0 … n-1, continuo
    strip.style.transform = 'translate3d(0,' + (-pos * step).toFixed(1) + 'px,0)';
    items.forEach(function (it, k) {             // el módulo que sale se atenúa, el que entra aparece
      it.style.opacity = (1 - .85 * Math.min(1, Math.abs(pos - k) * 1.3)).toFixed(2);
    });
    setActive(Math.round(pos));
  }
  function req() { if (!raf) raf = requestAnimationFrame(update); }
  function go(i) {
    var m = metrics();
    scrollTo({ top: m.top + (i / (n - 1)) * m.span, behavior: reduce ? 'auto' : 'smooth' });
  }
  addEventListener('scroll', req, { passive: true });
  addEventListener('resize', function () { measure(); req(); });
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () { go(i); });
    t.addEventListener('keydown', function (e) {
      var k = i;
      if (e.key === 'ArrowDown') k = Math.min(n - 1, i + 1);
      else if (e.key === 'ArrowUp') k = Math.max(0, i - 1);
      else return;
      e.preventDefault(); tabs[k].focus({ preventScroll: true }); go(k);
    });
  });
  function init() { measure(); update(); }
  init();
  addEventListener('load', init);
  mq.addEventListener('change', init);
})();
