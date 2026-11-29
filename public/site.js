/* LiftLine site: enquiry modal + enquiry forms. No framework; ~2 KB.
   Every form[data-enquiry-form] posts JSON to the Worker's POST /contact,
   which forwards it to Telegram (see worker.js). */
(function () {
  var modal = document.getElementById("enquiry");
  var lastFocus = null;

  function openModal(e) {
    if (!modal) return;
    if (e) e.preventDefault();
    lastFocus = document.activeElement;
    var topic = e && e.currentTarget && e.currentTarget.getAttribute("data-topic");
    var sel = modal.querySelector("select[name=interest]");
    if (topic && sel) sel.value = topic;
    modal.hidden = false;
    document.body.style.overflow = "hidden";
    var first = modal.querySelector("input");
    if (first) setTimeout(function () { first.focus(); }, 50);
  }
  function closeModal() {
    if (!modal) return;
    modal.hidden = true;
    document.body.style.overflow = "";
    var f = modal.querySelector("form");
    var ok = modal.querySelector("[data-ok]");
    if (f) { f.hidden = false; f.reset(); }
    if (ok) ok.hidden = true;
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  document.querySelectorAll("[data-enquiry]").forEach(function (a) {
    a.addEventListener("click", openModal);
  });
  if (modal) {
    modal.querySelectorAll("[data-close]").forEach(function (el) { el.addEventListener("click", closeModal); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !modal.hidden) closeModal(); });
  }

  document.querySelectorAll("form[data-enquiry-form]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var fd = new FormData(form);
      var details = (fd.get("details") || "").toString().trim();
      var interest = (fd.get("interest") || "").toString();
      var lines = [];
      if (interest) lines.push("Interested in: " + interest);
      lines.push(details || "(no details supplied)");
      lines.push("", "Sent from: " + location.pathname);
      var payload = {
        name: fd.get("name"),
        email: fd.get("email"),
        phone: fd.get("phone") || "",
        building: fd.get("building") || "",
        message: lines.join("\n").slice(0, 2000)
      };
      var btn = form.querySelector("button[type=submit]");
      if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
      fetch("/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) })
        .then(function (r) { return r.ok; }, function () { return false; })
        .then(function (ok) {
          if (btn) { btn.disabled = false; btn.textContent = "Send enquiry"; }
          var err = form.querySelector(".form__err");
          if (ok) {
            if (window.llConversion) window.llConversion("form");
            form.hidden = true;
            var done = form.parentNode.querySelector("[data-ok]");
            if (done) done.hidden = false;
            if (err) err.remove();
          } else {
            if (!err) { err = document.createElement("p"); err.className = "form__err"; err.setAttribute("role", "alert"); form.prepend(err); }
            err.textContent = "Sorry, that did not send. Please email hello@myliftline.com instead.";
          }
        });
    });
  });

  /* ── Cookie consent (Google Consent Mode v2) ───────────────────────
     Defaults (all denied) are set inline in <head> before any tag. This
     only shows the banner, stores the choice and updates consent. */
  var banner = document.getElementById("cookie");
  var GRANT = { ad_storage: "granted", ad_user_data: "granted", ad_personalization: "granted", analytics_storage: "granted" };
  var DENY = { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied" };
  var opener = null;

  function showBanner(fromSettings) {
    if (!banner) return;
    opener = fromSettings ? document.activeElement : null;
    banner.hidden = false;
    banner.classList.toggle("cookie--reopened", !!fromSettings);
    if (fromSettings) { var b = banner.querySelector("button"); if (b) b.focus(); }
  }
  function hideBanner() {
    if (!banner) return;
    banner.hidden = true;
    if (opener && opener.focus) opener.focus();
    opener = null;
  }
  function choose(v) {
    try { localStorage.setItem("ll_consent", JSON.stringify({ v: v, t: Date.now() })); } catch (e) {}
    var was = window.LL_CONSENT;
    window.LL_CONSENT = v;
    if (typeof gtag === "function") {
      gtag("consent", "update", v === "granted" ? GRANT : DENY);
      gtag("set", "ads_data_redaction", v !== "granted");
    }
    if (v === "granted" && window.llLoadGtag) window.llLoadGtag();
    hideBanner();
    // Withdrawing consent after the tag ran: reload so nothing keeps running.
    if (v === "denied" && was === "granted" && window.llGtagLoaded) location.reload();
  }
  if (banner) {
    banner.querySelectorAll("[data-consent]").forEach(function (b) {
      b.addEventListener("click", function () { choose(b.getAttribute("data-consent")); });
    });
    banner.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && banner.classList.contains("cookie--reopened")) hideBanner();
    });
    if (window.LL_CONSENT !== "granted" && window.LL_CONSENT !== "denied") showBanner(false);
  }
  document.querySelectorAll("[data-cookie-settings]").forEach(function (b) {
    b.addEventListener("click", function () { showBanner(true); });
  });

  /* ── Conversion hook: fires only with consent AND a configured send_to ── */
  window.llConversion = function (kind) {
    var A = window.LL_ADS || {};
    var to = A.conv && A.conv[kind];
    if (!to || !A.id || window.LL_CONSENT !== "granted" || typeof gtag !== "function") return;
    gtag("event", "conversion", { send_to: to });
  };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href^='tel:'], a[href^='mailto:']");
    if (a) window.llConversion(a.getAttribute("href").indexOf("tel:") === 0 ? "phone" : "email");
  });
})();
