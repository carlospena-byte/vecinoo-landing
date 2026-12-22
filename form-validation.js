/* Inline form validation (Spanish messages). Usage: if (!VForm.validate(form)) return; */
(function () {
  var EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  function labelOf(el) {
    var l = el.closest('label');
    var s = l && l.querySelector('span');
    return s ? s.textContent.trim().toLowerCase() : 'este campo';
  }

  function check(el) {
    var v = (el.value || '').trim();
    var tag = el.tagName, type = (el.type || '').toLowerCase(), name = el.name;
    if (type === 'checkbox') return el.checked || !el.required ? '' : 'Debes aceptar para continuar.';
    if (tag === 'SELECT') return el.value || !el.required ? '' : 'Selecciona una opción.';
    if (!v) return el.required ? 'Este campo es obligatorio.' : '';
    if (el.vcheck) return el.vcheck(v);
    if (type === 'email' && !EMAIL.test(v)) return 'Escribe un correo válido, por ejemplo nombre@empresa.com.';
    if (type === 'number') {
      var n = Number(v);
      if (!isFinite(n) || n < (el.min ? Number(el.min) : 1)) return 'Ingresa un número mayor o igual a ' + (el.min || 1) + '.';
      if (n % 1 !== 0) return 'Ingresa un número entero.';
    }
    if (name === 'nombre') {
      if (v.length < 3 || v.split(/\s+/).length < 2) return 'Escribe tu nombre y apellido.';
    } else if (type === 'text' && v.length < 2) return 'Escribe al menos 2 caracteres.';
    return '';
  }

  function holder(el) { return el.closest('.field') || el.closest('.check') || el.parentNode; }

  function show(el, msg) {
    var h = holder(el), err = h.querySelector('.ferr');
    if (!msg) {
      h.classList.remove('invalid');
      el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby');
      if (err) err.remove();
      return;
    }
    h.classList.add('invalid');
    if (!err) {
      err = document.createElement('small');
      err.className = 'ferr';
      err.id = 'err-' + (el.name || Math.random().toString(36).slice(2));
      err.setAttribute('role', 'alert');
      h.appendChild(err);
    }
    err.textContent = msg;
    el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', err.id);
  }

  function fields(form) {
    return [].slice.call(form.querySelectorAll('input, select, textarea')).filter(function (el) {
      return el.name && el.name !== 'website' && el.type !== 'hidden' && el.type !== 'submit' && el.tabIndex !== -1;
    });
  }

  function validate(form) {
    var first = null, bad = 0;
    fields(form).forEach(function (el) {
      var msg = check(el);
      show(el, msg);
      if (msg) { bad++; if (!first) first = el; }
    });
    if (first) {
      first.focus({ preventScroll: true });
      first.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    form.dispatchEvent(new CustomEvent('vform:result', { detail: { invalid: bad } }));
    return bad === 0;
  }

  function reset(form) { fields(form).forEach(function (el) { show(el, ''); }); }

  // Live feedback: validate a field after it has been touched, clear as soon as it is fixed.
  function attach(form) {
    var touched = new WeakSet();
    function run(el) { show(el, check(el)); }
    form.addEventListener('focusout', function (e) {
      if (fields(form).indexOf(e.target) > -1) { touched.add(e.target); run(e.target); }
    });
    form.addEventListener('input', function (e) {
      var el = e.target;
      if (fields(form).indexOf(el) > -1 && (touched.has(el) || holder(el).classList.contains('invalid'))) run(el);
    });
    form.addEventListener('change', function (e) {
      if (fields(form).indexOf(e.target) > -1 && (touched.has(e.target) || holder(e.target).classList.contains('invalid'))) run(e.target);
    });
  }

  window.VForm = { validate: validate, reset: reset, attach: attach };
  document.addEventListener('DOMContentLoaded', function () {
    [].forEach.call(document.querySelectorAll('form[novalidate]'), attach);
  });
})();
