// Vercel function: turns a cart into a Stripe Checkout page.
// Prices always come from products.json, never from the browser.
const catalog = require('../products.json');

module.exports = async (req, res) => {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Use POST' });
  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return res.status(503).json({ error: 'Checkout is not connected yet.' });

  const items = Array.isArray(req.body?.items) ? req.body.items : [];
  const lines = [];
  for (const { id, qty } of items.map((i) => i || {})) {
    const p = catalog.products.find((x) => x.id === id);
    if (!p || !Number.isInteger(qty) || qty < 1 || qty > 10 || lines.some((l) => l.p === p))
      return res.status(400).json({ error: 'Something in the cart is not valid.' });
    lines.push({ p, qty });
  }
  if (!lines.length) return res.status(400).json({ error: 'The cart is empty.' });

  const subtotal = lines.reduce((s, l) => s + l.p.price * l.qty, 0);
  const shipping = subtotal >= catalog.freeShippingOverCents ? 0 : catalog.shippingCents;
  const site = (process.env.SITE_URL || `https://${req.headers.host}`).replace(/\/$/, '');

  const f = new URLSearchParams({
    mode: 'payment',
    success_url: `${site}/#thanks`,
    cancel_url: `${site}/#shop`,
    'phone_number_collection[enabled]': 'true',
    'shipping_options[0][shipping_rate_data][type]': 'fixed_amount',
    'shipping_options[0][shipping_rate_data][display_name]': shipping ? 'Standard shipping' : 'Free shipping',
    'shipping_options[0][shipping_rate_data][fixed_amount][amount]': shipping,
    'shipping_options[0][shipping_rate_data][fixed_amount][currency]': catalog.currency,
  });
  catalog.shipTo.forEach((c, i) => f.set(`shipping_address_collection[allowed_countries][${i}]`, c));
  lines.forEach(({ p, qty }, i) => {
    f.set(`line_items[${i}][quantity]`, qty);
    f.set(`line_items[${i}][price_data][currency]`, catalog.currency);
    f.set(`line_items[${i}][price_data][unit_amount]`, p.price);
    f.set(`line_items[${i}][price_data][product_data][name]`, p.name);
    f.set(`line_items[${i}][price_data][product_data][metadata][sku]`, p.id);
  });

  try {
    const r = await fetch('https://api.stripe.com/v1/checkout/sessions', {
      method: 'POST',
      headers: { Authorization: `Bearer ${key}` },
      body: f,
    });
    const s = await r.json();
    if (!r.ok) throw new Error(s.error?.message);
    return res.status(200).json({ url: s.url });
  } catch (e) {
    console.error('Stripe error:', e.message);
    return res.status(502).json({ error: 'Checkout is having trouble. Please try again.' });
  }
};
