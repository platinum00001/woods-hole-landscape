// Site settings. Only PUBLIC values belong here (the Supabase publishable key is safe to expose).
window.WHL_CONFIG = {
  BUSINESS_NAME: "Woods Hole Landscape Co.",
  // --- Contact details: leave blank until the owner supplies them. Blank = a clearly marked placeholder is shown.
  PHONE_DISPLAY: "",                 // e.g. "(508) 555-0123"
  PHONE_TEL: "",                     // e.g. "+15085550123"
  EMAIL_DISPLAY: "info@woodsholelandscape.com", // PLACEHOLDER address (domain not yet registered)
  // --- Form submissions: stored in Supabase (schema woodshole_landscape) through an edge function.
  API_URL: "https://oiousqgzqcjanikglkxl.supabase.co/functions/v1/woodshole-landscape-api",
  SUPABASE_PUBLISHABLE_KEY: "sb_publishable_IJHa5taHcttV2DSZq45fWQ_bVbRDbA2",
  // --- Email forwarding fallback. Used only when the edge function did NOT email the submission itself
  // (i.e. RESEND_API_KEY / NOTIFY_TO secrets are not set). Set to "" to turn off.
  // FormSubmit.co emails a one-time activation link to this address the first time it is used.
  FORMSUBMIT_TO: "info@woodsholelandscape.com",
  // --- Square Appointments: paste the booking-site URL here to turn the placeholder button into a live one.
  SQUARE_APPOINTMENTS_URL: "",
  // --- Social links (leave blank until real accounts exist; blanks are hidden)
  SOCIAL: { facebook: "", instagram: "" }
};
