// Site settings. Only PUBLIC values belong here (the Supabase publishable key is safe to expose).
window.WHL_CONFIG = {
  BUSINESS_NAME: "Woods Hole Landscape Co.",
  // --- Contact details shown on the site. Blank = a clearly marked placeholder is displayed.
  PHONE_DISPLAY: "",                 // e.g. "(508) 555-0123"
  PHONE_TEL: "",                     // e.g. "+15085550123"
  EMAIL_DISPLAY: "",                 // public contact email, e.g. "info@your-domain.com" (blank = placeholder)
  // --- Form submissions are ALWAYS stored in Supabase (schema woodshole_landscape) through an edge function.
  API_URL: "https://oiousqgzqcjanikglkxl.supabase.co/functions/v1/woodshole-landscape-api",
  SUPABASE_PUBLISHABLE_KEY: "sb_publishable_IJHa5taHcttV2DSZq45fWQ_bVbRDbA2",
  // --- LEAD INBOX (the ONE place to change it). PLACEHOLDER: leads@healthandwellnessmaps.com does not receive mail yet.
  // Used only when the edge function did not email the lead itself (i.e. NOTIFY_TO / RESEND_API_KEY secrets are not set).
  // FormSubmit.co emails a one-time activation link to this address the first time it is used. Set "" to turn off.
  // See SETUP.md, "Point leads at your inbox".
  FORMSUBMIT_TO: "leads@healthandwellnessmaps.com",
  // --- Square Appointments: paste the booking-site URL to turn the placeholder button into a live one.
  SQUARE_APPOINTMENTS_URL: "",
  // --- Social links (blank = hidden)
  SOCIAL: { facebook: "", instagram: "" }
};
