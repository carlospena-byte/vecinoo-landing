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
