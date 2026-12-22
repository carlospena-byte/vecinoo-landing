// Vercel serverless function: receives the landing demo form and emails it
// to the sales inbox through Resend.
// Env vars (Vercel project settings): RESEND_API_KEY (required),
// RESEND_FROM_EMAIL (default hola@vecinoo.app), RESEND_FROM_NAME (default Vecinoo),
// DEMO_TO_EMAIL (default hola@vecinoo.app).

const OPTIONAL = new Set(['cargo', 'residenciales', 'prioridad', 'pais', 'horario', 'zona_horaria']);
const HORARIOS = new Set(['Cualquier momento', 'Mañana · 8:00 a 12:00', 'Tarde · 12:00 a 5:00 p. m.', 'Noche · 5:00 a 8:00 p. m.']);
const FIELDS = [
  ['nombre', 'Nombre'],
  ['correo', 'Correo'],
  ['telefono', 'Teléfono (internacional)'],
  ['pais', 'País del teléfono'],
  ['horario', 'Mejor horario de contacto'],
  ['zona_horaria', 'Zona horaria'],
  ['cargo', 'Cargo'],
  ['empresa', 'Residencial o empresa'],
  ['apartamentos', 'Apartamentos en total'],
  ['residenciales', 'Residenciales que administra'],
  ['prioridad', 'Prioridad'],
];

const escapeHtml = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// Strip CR/LF so user input can never inject headers into the subject.
const oneLine = (s) => String(s).replace(/[\r\n]+/g, ' ').trim();

module.exports = async (req, res) => {
  if (req.method !== 'POST') {
    res.setHeader('Allow', 'POST');
    return res.status(405).json({ error: 'method_not_allowed' });
  }

  const apiKey = process.env.RESEND_API_KEY;
  if (!apiKey) return res.status(500).json({ error: 'not_configured' });

  const body = typeof req.body === 'string' ? safeParse(req.body) : req.body || {};

  // Honeypot: bots fill the hidden field, humans never see it.
  if (body.website) return res.status(200).json({ ok: true });

  const data = {};
  for (const [key] of FIELDS) {
    const value = body[key];
    if (OPTIONAL.has(key) && (value === undefined || value === null || value === '')) { data[key] = '—'; continue; }
    if (typeof value !== 'string' && typeof value !== 'number') {
      return res.status(400).json({ error: 'invalid_field', field: key });
    }
    data[key] = oneLine(value).slice(0, key === 'prioridad' ? 400 : 200);
    if (!data[key]) return res.status(400).json({ error: 'invalid_field', field: key });
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.correo)) {
    return res.status(400).json({ error: 'invalid_field', field: 'correo' });
  }

  // E.164: "+" y 7 a 15 dígitos. La validación fina (por país) ocurre en el navegador con libphonenumber.
  if (!/^\+[1-9]\d{6,14}$/.test(data.telefono)) {
    return res.status(400).json({ error: 'invalid_field', field: 'telefono' });
  }
  if (data.horario !== '—' && !HORARIOS.has(data.horario)) data.horario = '—';

  const from = `${process.env.RESEND_FROM_NAME || 'Vecinoo'} <${process.env.RESEND_FROM_EMAIL || 'hola@vecinoo.app'}>`;
  const to = process.env.DEMO_TO_EMAIL || 'hola@vecinoo.app';

  const rows = FIELDS.map(([k, label]) => `<tr><td style="padding:4px 12px 4px 0;color:#666">${label}</td><td style="padding:4px 0"><strong>${escapeHtml(data[k])}</strong></td></tr>`).join('');
  const html = `<h2 style="margin:0 0 12px">Nueva solicitud de demo</h2><table style="font-family:sans-serif;font-size:14px">${rows}</table>`;
  const text = FIELDS.map(([k, label]) => `${label}: ${data[k]}`).join('\n');

  try {
    const r = await fetch('https://api.resend.com/emails', {
      method: 'POST',
      headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        from,
        to: [to],
        reply_to: data.correo,
        subject: `Solicitud de demo — ${data.empresa}`,
        html,
        text,
      }),
    });
    if (!r.ok) {
      console.error('resend_error', r.status, await r.text());
      return res.status(502).json({ error: 'send_failed' });
    }
    return res.status(200).json({ ok: true });
  } catch (err) {
    console.error('resend_exception', err);
    return res.status(502).json({ error: 'send_failed' });
  }
};

function safeParse(s) {
  try {
    return JSON.parse(s);
  } catch {
    return {};
  }
}
