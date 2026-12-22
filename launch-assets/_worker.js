// Ontario Supported Living — launch form endpoint (Cloudflare Pages, advanced mode).
//
// Source of truth: this file lives in the repo at launch-assets/_worker.js and is
// copied into launch-site/ by `python3 build.py --launch`. Do not edit the copy.
//
// Behaviour:
//   - POST /api/apply  -> the application/contact endpoint described below.
//   - Everything else  -> served from the static assets (env.ASSETS).
//
// INERT WITHOUT SECRETS: if BREVO_API_KEY is not set in the Pages project's
// environment, /api/apply answers 503 {"ok":false,"error":"applications_not_open"}
// and sends nothing. The site's form script treats any non-OK response as
// "not received" and keeps the visitor's answers saved on their own device
// with an honest message — capture first, never fail closed.
//
// Secrets / environment (set in the Cloudflare Pages dashboard at launch —
// see LAUNCH-FLIP.md; never commit values here):
//   BREVO_API_KEY  Brevo API key (business email goes through Brevo — house rule)
//   BREVO_LIST_ID  numeric Brevo list id for applicants (optional)
//   NOTIFY_EMAIL   inbox that receives each application notification
//   FROM_EMAIL     verified Brevo sender address for the notification
//
// When configured, a submission:
//   1. creates/updates the applicant as a Brevo contact (email + form fields
//      as attributes, added to BREVO_LIST_ID when set), and
//   2. emails a plain-text notification with the submitted fields to NOTIFY_EMAIL.
// The applicant is told "Received" by the page only when this worker returns 200.

const APPLY_PATH = "/api/apply";

function json(status, obj) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== APPLY_PATH) {
      return env.ASSETS.fetch(request);
    }
    if (request.method !== "POST") {
      return json(405, { ok: false, error: "method_not_allowed" });
    }
    if (!env.BREVO_API_KEY || !env.NOTIFY_EMAIL || !env.FROM_EMAIL) {
      // Not wired yet: honest closed door, nothing sent, nothing stored here.
      return json(503, { ok: false, error: "applications_not_open" });
    }

    let form;
    try {
      form = await request.formData();
    } catch {
      return json(400, { ok: false, error: "bad_form" });
    }

    // Honeypot: no real form on the site has this field. A submission that
    // fills it is a bot posting directly; accept-and-drop so it learns nothing.
    if ((form.get("company_website") || "").toString().trim() !== "") {
      return json(200, { ok: true });
    }

    const fields = {};
    for (const [k, v] of form.entries()) {
      if (typeof v === "string" && v.trim() !== "") fields[k] = v.trim();
    }
    const email = (fields.email || "").toLowerCase();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
      return json(400, { ok: false, error: "email_required" });
    }

    const headers = {
      "api-key": env.BREVO_API_KEY,
      "content-type": "application/json",
      accept: "application/json",
    };

    // 1) Brevo contact (the system of record for applicants).
    const attributes = {};
    for (const [k, v] of Object.entries(fields)) {
      if (k !== "email") attributes[k.toUpperCase().replace(/[^A-Z0-9]/g, "_").slice(0, 40)] = v.slice(0, 500);
    }
    const contact = { email, attributes, updateEnabled: true };
    if (env.BREVO_LIST_ID) contact.listIds = [Number(env.BREVO_LIST_ID)];
    let cRes;
    try { cRes = await fetch("https://api.brevo.com/v3/contacts", {
      method: "POST",
      headers,
      body: JSON.stringify(contact),
    }); } catch (e) { return json(502, { ok: false, error: "delivery_failed" }); }
    if (!cRes.ok && cRes.status !== 400) {
      // 400 from Brevo here is typically "contact already exists" race noise
      // with updateEnabled; anything else means delivery failed — say so.
      return json(502, { ok: false, error: "delivery_failed" });
    }

    // 2) Notification email to the host inbox, via Brevo transactional mail.
    const lines = Object.entries(fields)
      .map(([k, v]) => `${k}: ${v}`)
      .join("\n");
    const mail = {
      sender: { email: env.FROM_EMAIL, name: "Ontario Supported Living — website form" },
      to: [{ email: env.NOTIFY_EMAIL }],
      replyTo: { email },
      subject: `New website application — ${fields.name || email}`,
      textContent:
        `A form was submitted on ontariosupportedliving (launch site).\n\n${lines}\n\n` +
        `The applicant is also saved as a Brevo contact. Review in batches; ` +
        `a human replies. Do not forward identifying detail beyond the review.`,
    };
    let mRes;
    try { mRes = await fetch("https://api.brevo.com/v3/smtp/email", {
      method: "POST",
      headers,
      body: JSON.stringify(mail),
    }); } catch (e) { return json(502, { ok: false, error: "delivery_failed" }); }
    if (!mRes.ok) {
      return json(502, { ok: false, error: "delivery_failed" });
    }

    return json(200, { ok: true });
  },
};
