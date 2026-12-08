// Woods Hole Landscape Co. — public API (Supabase Edge Function "woodshole-landscape-api", verify_jwt = false).
// Stores contact messages and estimate requests in the schema "woodshole_landscape", running each insert as role
// "anon" so Row Level Security applies (insert-only for the public). The service-role key is not used.
//
// EMAIL: if the function secrets RESEND_API_KEY and NOTIFY_TO (and optionally NOTIFY_FROM) are set, each
// submission is also emailed through Resend (https://resend.com). NOTIFY_TO is where leads go; the placeholder
// planned address is leads@healthandwellnessmaps.com (a catch-all lead inbox the owner will create later). If they are not set, nothing is emailed from
// here and the response says emailed:false, so the website falls back to its FormSubmit.co copy (see config.js).
import postgres from "npm:postgres@3.4.5";

const sql = postgres(Deno.env.get("SUPABASE_DB_URL")!, { prepare: false, max: 2, idle_timeout: 20 });
const SALT = Deno.env.get("WHL_HASH_SALT") ?? "whl-v1";
const RESEND_KEY = Deno.env.get("RESEND_API_KEY") ?? "";
const NOTIFY_TO = Deno.env.get("NOTIFY_TO") ?? "";
const NOTIFY_FROM = Deno.env.get("NOTIFY_FROM") ?? "Woods Hole Landscape Co. <onboarding@resend.dev>";

const ALLOWED = [
  /^https:\/\/platinum00001\.github\.io$/,
  /^https:\/\/([a-z0-9-]+\.)?healthandwellnessmaps\.com$/,
  /^https:\/\/(www\.)?woodsholelandscape\.com$/,
  /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/,
];
function cors(req: Request) {
  const o = req.headers.get("origin") ?? "";
  return {
    "Access-Control-Allow-Origin": ALLOWED.some((r) => r.test(o)) ? o : "https://platinum00001.github.io",
    "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
}

class UserError extends Error {}
const str = (v: unknown, max: number) => {
  if (v == null) return null;
  const s = String(v).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, max);
  return s === "" ? null : s;
};
const req_ = (v: unknown, max: number, label: string) => {
  const s = str(v, max);
  if (!s) throw new UserError(`Please fill in: ${label}.`);
  return s;
};
const emailRe = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const SERVICES = ["design", "installation", "maintenance", "hardscapes", "native_plantings", "not_sure"];

async function clientHash(req: Request) {
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim() || "unknown";
  const day = new Date().toISOString().slice(0, 10);
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(SALT + "|" + day + "|" + ip));
  return Array.from(new Uint8Array(buf)).slice(0, 16).map((b) => b.toString(16).padStart(2, "0")).join("");
}

function asAnon<T>(fn: (tx: postgres.TransactionSql) => Promise<T>) {
  return sql.begin(async (tx) => {
    await tx`select set_config('request.jwt.claims', ${JSON.stringify({ role: "anon" })}, true)`;
    await tx.unsafe("set local role anon");
    return await fn(tx);
  });
}

const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));

async function sendEmail(subject: string, lines: [string, string][], replyTo: string | null) {
  if (!RESEND_KEY || !NOTIFY_TO) return "not_configured";
  const text = lines.map(([k, v]) => `${k}: ${v}`).join("\n");
  const html = `<table cellpadding="6" style="font-family:sans-serif">${lines.map(([k, v]) => `<tr><td><b>${esc(k)}</b></td><td>${esc(v).replace(/\n/g, "<br>")}</td></tr>`).join("")}</table>`;
  try {
    const r = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { "Authorization": `Bearer ${RESEND_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ from: NOTIFY_FROM, to: NOTIFY_TO.split(",").map((s) => s.trim()), subject, text, html, reply_to: replyTo ?? undefined }),
    });
    if (!r.ok) { console.error("resend failed", r.status, await r.text()); return "failed"; }
    return "sent";
  } catch (e) { console.error("resend error", e); return "failed"; }
}

async function handle(req: Request, b: Record<string, unknown>) {
  if (str(b.website, 200)) return { ok: true, emailed: true }; // honeypot: pretend success, store nothing
  const hash = await clientHash(req);
  const id = crypto.randomUUID();
  const email = req_(b.email, 200, "email").toLowerCase();
  if (!emailRe.test(email)) throw new UserError("That email address doesn't look right.");

  if (b.action === "contact") {
    const row = {
      name: req_(b.name, 120, "name"), email, phone: str(b.phone, 30),
      message: req_(b.message, 4000, "message"), page: str(b.page, 200),
    };
    if (row.phone && row.phone.length < 7) throw new UserError("That phone number looks too short.");
    await asAnon((tx) => tx`insert into woodshole_landscape.contact_messages (id,name,email,phone,message,page,client_hash)
      values (${id},${row.name},${row.email},${row.phone},${row.message},${row.page},${hash})`);
    const st = await sendEmail(`New website message from ${row.name}`, [["Name", row.name], ["Email", row.email], ["Phone", row.phone ?? "—"], ["Message", row.message], ["Page", row.page ?? "—"]], row.email);
    if (st !== "not_configured") await sql`update woodshole_landscape.contact_messages set email_status=${st} where id=${id}`;
    return { ok: true, id, emailed: st === "sent" };
  }

  if (b.action === "estimate") {
    const phone = req_(b.phone, 30, "phone");
    if (phone.replace(/\D/g, "").length < 7) throw new UserError("That phone number looks too short.");
    const services = (Array.isArray(b.services) ? b.services : []).map((s) => String(s)).filter((s) => SERVICES.includes(s)).slice(0, 10);
    const row = {
      name: req_(b.name, 120, "name"), property: req_(b.property, 300, "property address or town"),
      property_size: str(b.property_size, 60), sun_shade: str(b.sun_shade, 60), exposure: str(b.exposure, 80),
      preferred_date: str(b.preferred_date, 60), notes: str(b.notes, 3000),
      source: b.source === "form" ? "form" : "chatbot",
    };
    await asAnon((tx) => tx`insert into woodshole_landscape.estimate_requests
      (id,name,email,phone,property,property_size,sun_shade,exposure,services,preferred_date,notes,source,client_hash)
      values (${id},${row.name},${email},${phone},${row.property},${row.property_size},${row.sun_shade},${row.exposure},${services},${row.preferred_date},${row.notes},${row.source},${hash})`);
    const st = await sendEmail(`Free estimate request from ${row.name}`, [
      ["Name", row.name], ["Email", email], ["Phone", phone], ["Property", row.property], ["Size", row.property_size ?? "—"],
      ["Sun / shade", row.sun_shade ?? "—"], ["Coastal exposure", row.exposure ?? "—"], ["Services", services.join(", ") || "—"],
      ["Preferred date", row.preferred_date ?? "—"], ["Notes", row.notes ?? "—"],
    ], email);
    if (st !== "not_configured") await sql`update woodshole_landscape.estimate_requests set email_status=${st} where id=${id}`;
    return { ok: true, id, emailed: st === "sent" };
  }
  throw new UserError("Unknown request.");
}

Deno.serve(async (req) => {
  const h = { ...cors(req), "Content-Type": "application/json", "Cache-Control": "no-store", "Referrer-Policy": "no-referrer" };
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  if (req.method !== "POST") return new Response(JSON.stringify({ ok: true, service: "woodshole-landscape-api", email: Boolean(RESEND_KEY && NOTIFY_TO) }), { headers: h });
  try {
    const text = await req.text();
    if (text.length > 20000) throw new UserError("Request too large.");
    return new Response(JSON.stringify(await handle(req, JSON.parse(text || "{}"))), { headers: h });
  } catch (e) {
    const err = e as { code?: string; message?: string };
    let msg = "Something went wrong. Please try again.";
    let status = 500;
    if (e instanceof UserError) { msg = e.message; status = 400; }
    else if (err.code === "54000") { msg = err.message ?? msg; status = 429; }
    else if (err.code === "23514") { msg = "Please check the form and try again."; status = 400; }
    else if (err.code === "42501") { msg = "Not allowed."; status = 403; }
    else if (e instanceof SyntaxError) { msg = "Bad request."; status = 400; }
    else console.error(e);
    return new Response(JSON.stringify({ ok: false, error: msg }), { status, headers: h });
  }
});
