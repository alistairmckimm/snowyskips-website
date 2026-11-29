# Snowy Skips online booking requests

Website page: https://snowyskips.com.au/book/ (built by `site/book_page.py`, hooked into `gen_pages.py`).

How it works
1. Customer fills in the request form (bin, address, dates, details, photos) and must tick "I agree to the hire conditions".
2. The page uploads photos to the private Supabase bucket `booking-requests` and adds a row to `public.booking_requests` (website can only add; it can't read anything back).
3. A Supabase Database Webhook on INSERT calls the Edge Function `notify-booking`, which sends a text to 0408 632 007 (ClickSend) and an email to bookings@snowyskips.com.au (VentraIP SMTP) at the same time.
4. The office checks a bin is free, then confirms with the customer by text or call and sends a payment link (Stripe or Xero "Pay now"). If booked out: offer another date or a couple of smaller bins.

Setup (one time)
1. Supabase → SQL Editor: run `01_booking_requests.sql` (new table + bucket only).
2. Supabase → Edge Functions → Deploy new function `notify-booking` with `notify-booking/index.ts`.
3. Supabase → Edge Functions → Secrets (Al enters): CLICKSEND_USERNAME, CLICKSEND_API_KEY, ALERT_MOBILE (+61408632007), SMTP_PASSWORD (bookings@ mailbox password).
4. Supabase → Database → Webhooks → Create: table `booking_requests`, event INSERT, type "Supabase Edge Functions" → `notify-booking`, and click "Add auth header with service key".
5. Submit a test request on /book/ and check the text + email arrive. Mark the test row `cancelled`.
6. Point the "Book a Skip" buttons at /book/ and add /book/ to the sitemap.

Later (when there are more bins): office app "Requests" tab (convert a request into a docket/job), live availability, pay on booking.
