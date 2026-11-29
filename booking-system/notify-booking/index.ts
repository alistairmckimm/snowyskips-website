// Supabase Edge Function: notify-booking
// Runs when a new row lands in public.booking_requests (Database Webhook → this function, with the
// webhook's "Add auth header with service key" option on).
// Sends Al a PHONE NOTIFICATION (ntfy app), plus a TEXT (ClickSend) and an EMAIL if those are set up — all at the same time.
// Each channel is skipped quietly if its settings aren't there yet.
//
// ntfy: Al installs the free ntfy app and subscribes to the private channel NTFY_TOPIC (default set below).
//
// Secrets (Supabase → Edge Functions → Secrets). Al enters these himself:
//   CLICKSEND_USERNAME    ClickSend account username
//   CLICKSEND_API_KEY     ClickSend API key
//   ALERT_MOBILE          +61408632007
//   SMTP_PASSWORD         password for bookings@snowyskips.com.au (VentraIP)
// Optional: SMTP_HOST (default ventraip.email), SMTP_PORT (465), SMTP_USER / ALERT_EMAIL (bookings@snowyskips.com.au)
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided automatically.

import { createClient } from "npm:@supabase/supabase-js@2";
import { SMTPClient } from "https://deno.land/x/denomailer@1.6.0/mod.ts";

const env = (k: string, d = "") => Deno.env.get(k) ?? d;

const SIZE: Record<string, string> = { "1.5": "1.5 m³", "2": "2 m³", "5": "5 m³", other: "other size (limited supply)" };

function fmtDate(d?: string | null) {
  if (!d) return "call when full";
  const dt = new Date(d + "T00:00:00");
  return dt.toLocaleDateString("en-AU", { weekday: "short", day: "numeric", month: "short", timeZone: "Australia/Sydney" });
}

function esc(s: unknown) {
  return String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));
}

Deno.serve(async (req) => {
  if (req.method !== "POST") return new Response("ok");
  // Only the Database Webhook may call this. It sends the project's service_role token. We check the
  // token claims service_role AND that Supabase itself accepts it (the database rejects forged or anon tokens).
  const tok = (req.headers.get("authorization") ?? "").replace(/^Bearer\s+/i, "");
  let role = "";
  try { role = JSON.parse(atob(tok.split(".")[1].replace(/-/g, "+").replace(/_/g, "/"))).role ?? ""; } catch { /* not a JWT */ }
  let ok = role === "service_role";
  if (ok) {
    const chk = await fetch(`${env("SUPABASE_URL")}/rest/v1/booking_requests?select=id&limit=1`, {
      headers: { apikey: tok, Authorization: `Bearer ${tok}` },
    }).catch(() => null);
    ok = !!chk && chk.ok;
  }
  if (!ok) return new Response("forbidden", { status: 403 });
  const payload = await req.json().catch(() => null);
  const r = payload?.record;
  if (!r || payload?.table !== "booking_requests" || payload?.type !== "INSERT") return new Response("ignored");

  const ref = String(r.id).slice(0, 8).toUpperCase();
  const qty = r.bin_qty && r.bin_qty !== "1" ? `${r.bin_qty} x ` : "";
  const flags = [r.urgent ? "URGENT" : "", r.wants_loading ? "wants loading quote" : "", r.on_road ? "on road/footpath" : ""]
    .filter(Boolean).join(", ");

  // ---- text message (kept short) ----
  const sms = `Snowy Skips booking request ${ref}: ${qty}${SIZE[r.bin_size] ?? r.bin_size}, ${r.waste_type}. ` +
    `${r.address}, ${r.town}. Deliver ${fmtDate(r.delivery_date)}${r.delivery_time && r.delivery_time !== "Any time" ? " " + r.delivery_time.toLowerCase() : ""}, ` +
    `pickup ${fmtDate(r.pickup_date)}. ${r.name} ${r.phone}${flags ? ". " + flags : ""}. Full details in bookings@ email.`;

  // ---- photo links for the email (valid 14 days) ----
  let photoLinks: string[] = [];
  if (Array.isArray(r.photo_paths) && r.photo_paths.length) {
    const admin = createClient(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"));
    const { data } = await admin.storage.from("booking-requests").createSignedUrls(r.photo_paths, 60 * 60 * 24 * 14);
    photoLinks = (data ?? []).map((x) => x.signedUrl).filter(Boolean) as string[];
  }

  const rows: [string, unknown][] = [
    ["Reference", ref], ["Name", r.name], ["Mobile", r.phone], ["Email", r.email],
    ["Business / organisation", r.business_name], ["PO number", r.po_number],
    ["Address", `${r.address}, ${r.town}`], ["Zone", r.zone],
    ["Bin", `${qty}${SIZE[r.bin_size] ?? r.bin_size}`], ["Waste", r.waste_type],
    ["Wants us to load it", r.wants_loading ? "Yes" : "No"],
    ["Delivery", `${fmtDate(r.delivery_date)} (${r.delivery_time ?? "Any time"})`],
    ["Pickup", fmtDate(r.pickup_date)], ["Urgent (24 h)", r.urgent ? "YES" : "No"],
    ["Bin placement", r.placement_notes], ["On road / footpath", r.on_road ? "Yes (permit?)" : "No"],
    ["Access", r.access_notes], ["Notes", r.notes],
    ["Indicative price shown", r.indicative_price ? `${r.indicative_price} inc GST + landfill` : "by quote"],
    ["Hire conditions", r.terms_accepted ? `Agreed (version ${r.terms_version}) at ${new Date(r.terms_accepted_at ?? r.created_at).toLocaleString("en-AU", { timeZone: "Australia/Sydney" })}` : "NOT agreed"],
  ];
  const htmlRows = rows.filter(([, v]) => v !== null && v !== undefined && v !== "")
    .map(([k, v]) => `<tr><td style="padding:4px 12px 4px 0;color:#666;vertical-align:top">${esc(k)}</td><td style="padding:4px 0"><b>${esc(v)}</b></td></tr>`).join("");
  const photosHtml = photoLinks.length
    ? `<p><b>Photos (${photoLinks.length}):</b><br>${photoLinks.map((u, i) => `<a href="${esc(u)}">Photo ${i + 1}</a>`).join(" · ")}<br><span style="color:#888">Links work for 14 days.</span></p>`
    : `<p style="color:#888">No photos attached.</p>`;
  const html = `<div style="font-family:Arial,sans-serif;font-size:15px">
<h2 style="color:#52372A;margin:0 0 8px">New booking request ${esc(ref)}${r.urgent ? " (URGENT)" : ""}</h2>
<p>Check a bin is free, then confirm with the customer by text or call (we told them usually within the hour).</p>
<table>${htmlRows}</table>${photosHtml}
<p><a href="tel:${esc(String(r.phone).replace(/\s/g, ""))}">Call ${esc(r.name)}</a> · <a href="sms:${esc(String(r.phone).replace(/\s/g, ""))}">Text ${esc(r.name)}</a></p></div>`;
  const text = rows.filter(([, v]) => v !== null && v !== undefined && v !== "").map(([k, v]) => `${k}: ${v}`).join("\n") +
    (photoLinks.length ? `\n\nPhotos:\n${photoLinks.join("\n")}` : "");

  const sendPush = async () => {
    const topic = env("NTFY_TOPIC", "PRIVATE-TOPIC-SET-IN-DEPLOYED-COPY");
    const res = await fetch(`https://ntfy.sh/${topic}`, {
      method: "POST",
      headers: {
        "Title": `${r.urgent ? "URGENT " : ""}Booking request ${ref}: ${qty}${SIZE[r.bin_size] ?? r.bin_size}, ${r.town}`,
        "Priority": r.urgent ? "urgent" : "high",
        "Tags": "truck",
        "Click": `tel:${String(r.phone).replace(/\s/g, "")}`,
      },
      body: (`${qty}${SIZE[r.bin_size] ?? r.bin_size}, ${r.waste_type}. ${r.address}, ${r.town}.\n` +
        `Deliver ${fmtDate(r.delivery_date)} (${r.delivery_time ?? "Any time"}), pickup ${fmtDate(r.pickup_date)}.\n` +
        `${r.name} ${r.phone}${r.email ? " " + r.email : ""}${flags ? "\n" + flags : ""}` +
        `${r.business_name ? "\nBusiness: " + r.business_name : ""}${r.po_number ? " PO " + r.po_number : ""}` +
        `${r.placement_notes ? "\nPlacement: " + r.placement_notes : ""}${r.access_notes ? "\nAccess: " + r.access_notes : ""}` +
        `${r.notes ? "\nNotes: " + r.notes : ""}` +
        `${photoLinks.length ? "\nPhotos: " + photoLinks.map((u, i) => `[${i + 1}] ${u}`).join(" ") : ""}` +
        `\nTap to call.`).slice(0, 3800),
    });
    if (!res.ok) throw new Error(`ntfy ${res.status}: ${await res.text()}`);
  };

  const sendSms = async () => {
    if (!env("CLICKSEND_API_KEY")) return "skipped (no ClickSend key yet)";
    const auth = btoa(`${env("CLICKSEND_USERNAME")}:${env("CLICKSEND_API_KEY")}`);
    const res = await fetch("https://rest.clicksend.com/v3/sms/send", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Basic ${auth}` },
      body: JSON.stringify({ messages: [{ source: "snowyskips-web", to: env("ALERT_MOBILE", "+61408632007"), body: sms.slice(0, 600) }] }),
    });
    if (!res.ok) throw new Error(`ClickSend ${res.status}: ${await res.text()}`);
  };

  const sendEmail = async () => {
    if (!env("SMTP_PASSWORD")) return "skipped (no email password yet)";
    const user = env("SMTP_USER", "bookings@snowyskips.com.au");
    const client = new SMTPClient({
      connection: { hostname: env("SMTP_HOST", "ventraip.email"), port: Number(env("SMTP_PORT", "465")), tls: true, auth: { username: user, password: env("SMTP_PASSWORD") } },
    });
    await client.send({
      from: `Snowy Skips website <${user}>`,
      to: env("ALERT_EMAIL", user),
      replyTo: r.email || undefined,
      subject: `${r.urgent ? "URGENT " : ""}Booking request ${ref}: ${qty}${SIZE[r.bin_size] ?? r.bin_size}, ${r.town}, ${fmtDate(r.delivery_date)}`,
      content: text,
      html,
    });
    await client.close();
  };

  // all at exactly the same time; one failing doesn't stop the others
  const out = await Promise.allSettled([sendPush(), sendSms(), sendEmail()]);
  const show = (x: PromiseSettledResult<unknown>) => x.status === "rejected" ? `failed: ${String(x.reason)}` : (x.value ? String(x.value) : "sent");
  const result = { push: show(out[0]), sms: show(out[1]), email: show(out[2]) };
  console.log(JSON.stringify({ ref, ...result }));
  return new Response(JSON.stringify(result), { headers: { "Content-Type": "application/json" }, status: out.every((x) => x.status === "rejected") ? 500 : 200 });
});
