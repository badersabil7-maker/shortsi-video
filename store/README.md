# Softwatt store

A small dropshipping storefront: static page, one JSON catalogue, one Stripe Checkout function. No build step.

- `products.json`: products, prices (in cents), shipping price and countries
- `index.html`: the shop
- `api/checkout.js`: creates the Stripe payment page

## Go live

1. **Pick real products.** Find suppliers (CJ Dropshipping, Zendrop, AliExpress), order samples, and replace the sample entries in `products.json`. To use a photo, add `"image": "images/moon.jpg"` to a product and put the file in `store/images/`. Use only photos you have permission to use.
2. **Check safety papers.** Lamps are electrical goods. Ask suppliers for the certificates your selling countries require (for example CE, UKCA, or a UL/ETL test report).
3. **Check your margin.** Price minus product cost, supplier shipping, payment fees, ads and refunds must leave a profit.
4. **Fix the sample text** in `index.html`: contact email, delivery times, returns, the preview line in the footer. Add full terms and privacy pages. Check the store name is free to use.
5. **Deploy on Vercel**: import this repo and set Root Directory to `store`.
6. **Connect Stripe**: add `STRIPE_SECRET_KEY` in Vercel's environment variables. Start with a test key (`sk_test_`), place a test order, then switch to the live key. Set `SITE_URL` to your domain. Sales tax/VAT is not calculated; set that up before selling.

## When an order comes in

Orders appear in the Stripe dashboard with items and address. Buy each item from its supplier with the customer's address, then email the customer the tracking number. This step is manual.
