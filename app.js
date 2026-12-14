"use strict";

/* OpenAdvent frontend — no framework, no CDN.
   All user-supplied data is rendered with textContent / createElement,
   never via innerHTML, so stored content cannot inject markup (XSS). */

const I18N = {
  cs: {
    footer: "Každý den jedno malé překvapení 🎁",
    loading: "Načítám kalendář…",
    forRecipient: (name) => "Pro: " + name,
    subtitle: "Každý den se odemkne jedno políčko. Klikni na odemčené a podívej se, co tě čeká.",
    bonusSection: "🎁 Bonusová políčka",
    daysSection: "🎄 Políčka",
    locked: "Zamčeno",
    unlocked: "Odemčeno — klikni",
    bonus: "Bonus",
    today: "Dnes",
    emptyCalendar: "Kalendář je zatím prázdný. Zkus to později. 🎄",
    loadError: "Kalendář se nepodařilo načíst. Zkus obnovit stránku.",
    close: "Zavřít",
    noBlocks: "V tomhle políčku zatím nic není.",
    blockLetter: "✉️ Dopis",
    blockClue: "🔍 Nápověda ke schovce",
    blockVoucher: "🎟️ Poukaz",
    blockRiddle: "❓ Hádanka",
    blockMedia: "🖼️ Fotka / video",
    riddlePlaceholder: "Tvoje odpověď…",
    riddleCheck: "Ověřit",
    riddleCorrect: "🎉 Správně!",
    riddleWrong: "🙈 To není ono, zkus to znovu.",
    riddleError: "Ověření se nepodařilo. Zkus to znovu.",
    watchVideo: "▶️ Otevřít video / odkaz",
    openLink: "🔗 Otevřít odkaz",
    // Admin
    adminTitle: "Správa kalendáře",
    setupTitle: "První nastavení",
    setupHint: "Zadej setup token (najdeš ho v logu kontejneru / v souboru setup-token.txt v datovém adresáři) a zvol si heslo správce.",
    setupToken: "Setup token",
    password: "Heslo",
    passwordAgain: "Heslo znovu",
    setupButton: "Nastavit a přihlásit se",
    passwordMismatch: "Hesla se neshodují.",
    passwordTooShort: "Heslo musí mít aspoň 12 znaků.",
    loginTitle: "Přihlášení správce",
    loginButton: "Přihlásit se",
    logout: "Odhlásit se",
    backToCalendar: "← Zpět na kalendář",
    calendarSettings: "Nastavení kalendáře",
    calTitle: "Název kalendáře",
    calRecipient: "Pro koho",
    startDate: "Začátek",
    endDate: "Konec",
    unlockTime: "Čas odemykání",
    timezone: "Časové pásmo",
    save: "Uložit",
    saved: "Uloženo ✅",
    saveError: "Uložení se nepodařilo.",
    days: "Políčka",
    addDay: "➕ Přidat políčko",
    edit: "Upravit",
    delete: "Smazat",
    noDays: "Zatím žádná políčka. Přidej první tlačítkem výše.",
    newDay: "Nové políčko",
    editDay: "Upravit políčko",
    dayDate: "Datum",
    dayTitle: "Nadpis políčka",
    isBonus: "Bonusové políčko (samostatná sekce)",
    blocks: "Bloky obsahu",
    addBlock: "➕ Přidat blok",
    removeBlock: "Odebrat blok",
    blockType: "Typ bloku",
    blockTitle: "Nadpis",
    blockText: "Text",
    blockUrl: "URL fotky / videa",
    blockAnswer: "Správná odpověď (hádanka)",
    cancel: "Zrušit",
    create: "Vytvořit",
    confirmDelete: "Opravdu smazat tohle políčko?",
    deleted: "Smazáno 🗑️",
    typeLetter: "Dopis",
    typeClue: "Nápověda ke schovce",
    typeVoucher: "Poukaz",
    typeRiddle: "Hádanka",
    typeMedia: "Fotka / video (odkaz)",
    genericError: "Něco se pokazilo. Zkus to znovu.",
    blocksCount: (n) => n + (n === 1 ? " blok" : n >= 2 && n <= 4 ? " bloky" : " bloků"),
  },
  en: {
    footer: "One small surprise every day 🎁",
    loading: "Loading the calendar…",
    forRecipient: (name) => "For: " + name,
    subtitle: "One door unlocks every day. Click an unlocked one to see what's inside.",
    bonusSection: "🎁 Bonus doors",
    daysSection: "🎄 Doors",
    locked: "Locked",
    unlocked: "Unlocked — click to open",
    bonus: "Bonus",
    today: "Today",
    emptyCalendar: "The calendar is empty for now. Check back later. 🎄",
    loadError: "Could not load the calendar. Please refresh the page.",
    close: "Close",
    noBlocks: "There's nothing in this door yet.",
    blockLetter: "✉️ Letter",
    blockClue: "🔍 Hiding-place clue",
    blockVoucher: "🎟️ Voucher",
    blockRiddle: "❓ Riddle",
    blockMedia: "🖼️ Photo / video",
    riddlePlaceholder: "Your answer…",
    riddleCheck: "Check",
    riddleCorrect: "🎉 Correct!",
    riddleWrong: "🙈 Not quite — try again.",
    riddleError: "Could not check the answer. Please try again.",
    watchVideo: "▶️ Open video / link",
    openLink: "🔗 Open link",
    // Admin
    adminTitle: "Calendar admin",
    setupTitle: "First-time setup",
    setupHint: "Enter the setup token (see the container log or the setup-token.txt file in the data directory) and choose an admin password.",
    setupToken: "Setup token",
    password: "Password",
    passwordAgain: "Password again",
    setupButton: "Set up and sign in",
    passwordMismatch: "Passwords do not match.",
    passwordTooShort: "Password must be at least 12 characters.",
    loginTitle: "Admin sign-in",
    loginButton: "Sign in",
    logout: "Log out",
    backToCalendar: "← Back to calendar",
    calendarSettings: "Calendar settings",
    calTitle: "Calendar title",
    calRecipient: "Recipient",
    startDate: "Start date",
    endDate: "End date",
    unlockTime: "Unlock time",
    timezone: "Timezone",
    save: "Save",
    saved: "Saved ✅",
    saveError: "Saving failed.",
    days: "Doors",
    addDay: "➕ Add door",
    edit: "Edit",
    delete: "Delete",
    noDays: "No doors yet. Add the first one with the button above.",
    newDay: "New door",
    editDay: "Edit door",
    dayDate: "Date",
    dayTitle: "Door title",
    isBonus: "Bonus door (separate section)",
    blocks: "Content blocks",
    addBlock: "➕ Add block",
    removeBlock: "Remove block",
    blockType: "Block type",
    blockTitle: "Title",
    blockText: "Text",
    blockUrl: "Photo / video URL",
    blockAnswer: "Correct answer (riddle)",
    cancel: "Cancel",
    create: "Create",
    confirmDelete: "Really delete this door?",
    deleted: "Deleted 🗑️",
    typeLetter: "Letter",
    typeClue: "Hiding-place clue",
    typeVoucher: "Voucher",
    typeRiddle: "Riddle",
    typeMedia: "Photo / video (link)",
    genericError: "Something went wrong. Please try again.",
    blocksCount: (n) => n + (n === 1 ? " block" : " blocks"),
  },
};

function detectLang() {
  try {
    const saved = localStorage.getItem("openadvent-lang");
    if (saved === "cs" || saved === "en") return saved;
  } catch (e) { /* localStorage unavailable */ }
  const nav = (navigator.language || "en").toLowerCase();
  return (nav.startsWith("cs") || nav.startsWith("sk")) ? "cs" : "en";
}
let lang = detectLang();
const t = (key, ...args) => {
  const v = I18N[lang][key] ?? I18N.en[key] ?? key;
  return typeof v === "function" ? v(...args) : v;
};

/* Escape helper — used anywhere a string must be interpolated.
   Rendering below prefers textContent, which needs no escaping. */
function esc(s) {
  return String(s ?? "")
    .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;").replaceAll("'", "&#39;");
}
void esc; // available for future templating; current rendering is textContent-based

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = String(text);
  return node;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
    body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
  });
  let data = null;
  try { data = await res.json(); } catch (e) { /* empty body */ }
  if (!res.ok) {
    const msg = (data && (data.error || data.message)) || ("HTTP " + res.status);
    const err = new Error(msg);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

let toastTimer = null;
function toast(message, isError = false) {
  const box = document.getElementById("toast");
  box.textContent = message;
  box.className = "toast" + (isError ? " error" : "");
  box.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { box.hidden = true; }, 3500);
}

function safeUrl(url) {
  if (!url) return null;
  try {
    const u = new URL(String(url), window.location.origin);
    if (u.protocol === "http:" || u.protocol === "https:") return u.href;
  } catch (e) { /* invalid */ }
  return null;
}
function isImageUrl(url) {
  try {
    const path = new URL(url, window.location.origin).pathname.toLowerCase();
    return /\.(png|jpe?g|gif|webp|svg|avif|bmp)$/.test(path);
  } catch (e) { return false; }
}
function isVideoUrl(url) {
  try {
    const u = new URL(url, window.location.origin);
    return /\.(mp4|webm|mov|m4v)$/i.test(u.pathname) ||
      /(^|\.)youtube\.com$|(^|\.)youtu\.be$|(^|\.)vimeo\.com$/.test(u.hostname);
  } catch (e) { return false; }
}

function parseDateOnly(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || ""));
  if (!m) return null;
  return new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
}
function formatDate(s) {
  const d = parseDateOnly(s);
  if (!d) return String(s || "");
  return new Intl.DateTimeFormat(lang === "cs" ? "cs-CZ" : "en-GB",
    { day: "numeric", month: "long", year: "numeric" }).format(d);
}
function formatDateShort(s) {
  const d = parseDateOnly(s);
  if (!d) return String(s || "");
  return new Intl.DateTimeFormat(lang === "cs" ? "cs-CZ" : "en-GB",
    { day: "numeric", month: "numeric" }).format(d);
}
function todayString(timezone, serverNow) {
  try {
    const base = serverNow ? new Date(serverNow) : new Date();
    if (isNaN(base)) return null;
    // en-CA yields YYYY-MM-DD
    return new Intl.DateTimeFormat("en-CA", {
      timeZone: timezone || undefined, year: "numeric", month: "2-digit", day: "2-digit",
    }).format(base);
  } catch (e) { return null; }
}

/* ---------------- Recipient calendar view ---------------- */

const app = document.getElementById("app");

async function renderCalendar() {
  app.replaceChildren(el("p", "loading", t("loading")));
  let data;
  try {
    data = await api("/api/calendar");
  } catch (e) {
    app.replaceChildren(el("div", "error-box", t("loadError")));
    return;
  }
  const cal = data.calendar || {};
  const days = Array.isArray(data.days) ? [...data.days] : [];
  days.sort((a, b) => String(a.date).localeCompare(String(b.date)));
  const regular = days.filter((d) => !d.bonus);
  const bonus = days.filter((d) => d.bonus);
  const today = todayString(cal.timezone, data.server_now);

  if (cal.title) document.title = cal.title + " · OpenAdvent";

  const frag = document.createDocumentFragment();

  const hero = el("section", "hero");
  hero.append(el("div", null, "🎄 ✨ 🎁"));
  hero.append(el("h1", null, cal.title || "OpenAdvent"));
  if (cal.recipient) hero.append(el("p", "recipient", t("forRecipient", cal.recipient)));
  hero.append(el("p", "subtitle", t("subtitle")));
  if (cal.start_date && cal.end_date) {
    hero.append(el("p", "range", formatDate(cal.start_date) + " – " + formatDate(cal.end_date)));
  }
  frag.append(hero);

  if (!days.length) {
    frag.append(el("p", "empty", t("emptyCalendar")));
    app.replaceChildren(frag);
    return;
  }

  const makeCard = (day) => {
    const d = parseDateOnly(day.date);
    const card = el("button", "day-card" + (day.unlocked ? " unlocked" : " locked") +
      (day.bonus ? " bonus" : "") + (today && day.date === today ? " today" : ""));
    card.type = "button";
    card.disabled = !day.unlocked;
    card.setAttribute("aria-label",
      formatDate(day.date) + " — " + (day.unlocked ? t("unlocked") : t("locked")));
    card.append(el("span", "icon", day.unlocked ? "🎁" : "🔒"));
    card.append(el("span", "num", d ? String(d.getDate()) : "?"));
    card.append(el("span", "date", formatDateShort(day.date)));
    if (day.bonus) card.append(el("span", "badge", t("bonus")));
    if (today && day.date === today) card.append(el("span", "badge gold", t("today")));
    // Title is only shown once unlocked (backend may still send it when locked).
    if (day.unlocked && day.title) card.append(el("span", "day-title", day.title));
    if (!day.unlocked) card.append(el("span", "date", t("locked")));
    if (day.unlocked) card.addEventListener("click", () => openDay(day));
    return card;
  };

  if (regular.length) {
    frag.append(el("h2", "section-title", t("daysSection")));
    const grid = el("div", "grid");
    regular.forEach((day) => grid.append(makeCard(day)));
    frag.append(grid);
  }
  if (bonus.length) {
    frag.append(el("h2", "section-title", t("bonusSection")));
    const grid = el("div", "grid");
    bonus.forEach((day) => grid.append(makeCard(day)));
    frag.append(grid);
  }
  app.replaceChildren(frag);
}

const BLOCK_KIND_KEY = {
  letter: "blockLetter", clue: "blockClue", voucher: "blockVoucher",
  riddle: "blockRiddle", media: "blockMedia",
};

function renderBlock(day, block, index) {
  const type = BLOCK_KIND_KEY[block.type] ? block.type : "letter";
  const box = el("section", "block block-" + type);
  box.append(el("div", "block-kind", t(BLOCK_KIND_KEY[type])));
  if (block.title) box.append(el("h3", null, block.title));
  if (block.text) box.append(el("p", null, block.text));

  if (type === "media" && block.url) {
    const url = safeUrl(block.url);
    if (url && isImageUrl(url)) {
      const img = document.createElement("img");
      img.src = url;
      img.alt = block.title || "";
      img.loading = "lazy";
      box.append(img);
    } else if (url) {
      const a = el("a", "btn btn-red", isVideoUrl(url) ? t("watchVideo") : t("openLink"));
      a.href = url;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      const wrap = el("p");
      wrap.append(a);
      box.append(wrap);
    }
  }

  if (type === "riddle") {
    const row = el("div", "riddle-row");
    const input = document.createElement("input");
    input.type = "text";
    input.placeholder = t("riddlePlaceholder");
    input.autocomplete = "off";
    const btn = el("button", "btn btn-primary", t("riddleCheck"));
    btn.type = "button";
    const result = el("p", "riddle-result");
    result.hidden = true;
    const check = async () => {
      const answer = input.value.trim();
      if (!answer) { input.focus(); return; }
      btn.disabled = true;
      try {
        const res = await api("/api/riddle", {
          method: "POST",
          body: { day_id: day.id, block_index: index, answer },
        });
        result.hidden = false;
        result.className = "riddle-result " + (res && res.correct ? "ok" : "bad");
        result.textContent = res && res.correct ? t("riddleCorrect") : t("riddleWrong");
      } catch (e) {
        result.hidden = false;
        result.className = "riddle-result bad";
        result.textContent = t("riddleError");
      } finally {
        btn.disabled = false;
      }
    };
    btn.addEventListener("click", check);
    input.addEventListener("keydown", (ev) => { if (ev.key === "Enter") check(); });
    row.append(input, btn);
    box.append(row, result);
  }
  return box;
}

function closeModal() {
  document.getElementById("modal-root").replaceChildren();
  document.removeEventListener("keydown", onModalKey);
}
function onModalKey(ev) { if (ev.key === "Escape") closeModal(); }

function openDay(day) {
  const root = document.getElementById("modal-root");
  const backdrop = el("div", "modal-backdrop");
  const modal = el("div", "modal");
  modal.setAttribute("role", "dialog");
  modal.setAttribute("aria-modal", "true");

  const closeBtn = el("button", "modal-close", "✕");
  closeBtn.type = "button";
  closeBtn.setAttribute("aria-label", t("close"));
  closeBtn.addEventListener("click", closeModal);
  modal.append(closeBtn);

  modal.append(el("div", "modal-date", "🎄 " + formatDate(day.date) +
    (day.bonus ? " · " + t("bonus") : "")));
  modal.append(el("h2", null, day.title || formatDate(day.date)));

  const blocks = Array.isArray(day.blocks) ? day.blocks : [];
  if (!blocks.length) modal.append(el("p", "empty", t("noBlocks")));
  blocks.forEach((block, i) => modal.append(renderBlock(day, block, i)));

  backdrop.append(modal);
  backdrop.addEventListener("click", (ev) => { if (ev.target === backdrop) closeModal(); });
  root.replaceChildren(backdrop);
  document.addEventListener("keydown", onModalKey);
  closeBtn.focus();
}

/* ---------------- Admin ---------------- */

function field(labelText, input) {
  const wrap = document.createDocumentFragment();
  const label = el("label", null, labelText);
  if (input.id) label.htmlFor = input.id;
  wrap.append(label, input);
  return wrap;
}
function textInput(id, value, type = "text") {
  const input = document.createElement("input");
  input.type = type;
  if (id) input.id = id;
  input.value = value ?? "";
  return input;
}
function errorLine() {
  const p = el("p", "form-error");
  p.hidden = true;
  return p;
}
function showError(p, message) { p.textContent = message; p.hidden = false; }

async function renderAdmin() {
  document.title = t("adminTitle") + " · OpenAdvent";
  app.replaceChildren(el("p", "loading", t("loading")));
  let auth;
  try {
    auth = await api("/api/auth");
  } catch (e) {
    app.replaceChildren(el("div", "error-box", t("loadError")));
    return;
  }
  if (auth.setup_required) return renderSetup();
  if (!auth.authenticated) return renderLogin();
  return renderAdminPanel();
}

function authPanel(title, hint) {
  const panel = el("section", "panel");
  panel.append(el("h1", null, "🎄 " + title));
  if (hint) panel.append(el("p", "hint", hint));
  const back = el("p");
  const a = el("a", null, t("backToCalendar"));
  a.href = "/";
  back.append(a);
  return { panel, back };
}

function renderSetup() {
  const { panel, back } = authPanel(t("setupTitle"), t("setupHint"));
  const token = textInput("setup-token", "", "text");
  token.autocomplete = "off";
  const pass = textInput("setup-password", "", "password");
  pass.autocomplete = "new-password";
  const pass2 = textInput("setup-password2", "", "password");
  pass2.autocomplete = "new-password";
  const err = errorLine();
  const btn = el("button", "btn btn-primary", t("setupButton"));
  btn.type = "button";
  btn.addEventListener("click", async () => {
    err.hidden = true;
    if (pass.value.length < 12) return showError(err, t("passwordTooShort"));
    if (pass.value !== pass2.value) return showError(err, t("passwordMismatch"));
    btn.disabled = true;
    try {
      await api("/api/setup", { method: "POST", body: { token: token.value.trim(), password: pass.value } });
      // Setup does not start a session by itself — sign in right away.
      await api("/api/login", { method: "POST", body: { password: pass.value } });
      await renderAdmin();
    } catch (e) {
      showError(err, e.message || t("genericError"));
      btn.disabled = false;
    }
  });
  panel.append(field(t("setupToken"), token), field(t("password"), pass),
    field(t("passwordAgain"), pass2), err);
  const actions = el("div", "actions");
  actions.append(btn);
  panel.append(actions, back);
  app.replaceChildren(panel);
  token.focus();
}

function renderLogin() {
  const { panel, back } = authPanel(t("loginTitle"), null);
  const pass = textInput("login-password", "", "password");
  pass.autocomplete = "current-password";
  const err = errorLine();
  const btn = el("button", "btn btn-primary", t("loginButton"));
  btn.type = "button";
  const submit = async () => {
    err.hidden = true;
    btn.disabled = true;
    try {
      await api("/api/login", { method: "POST", body: { password: pass.value } });
      await renderAdmin();
    } catch (e) {
      showError(err, e.message || t("genericError"));
      btn.disabled = false;
    }
  };
  btn.addEventListener("click", submit);
  pass.addEventListener("keydown", (ev) => { if (ev.key === "Enter") submit(); });
  panel.append(field(t("password"), pass), err);
  const actions = el("div", "actions");
  actions.append(btn);
  panel.append(actions, back);
  app.replaceChildren(panel);
  pass.focus();
}

const TIMEZONES = [
  "Europe/Prague", "Europe/Bratislava", "Europe/Vienna", "Europe/Berlin",
  "Europe/Warsaw", "Europe/London", "Europe/Paris", "Europe/Madrid",
  "Europe/Rome", "Europe/Amsterdam", "Europe/Brussels", "Europe/Zurich",
  "Europe/Budapest", "Europe/Ljubljana", "Europe/Zagreb", "Europe/Bucharest",
  "Europe/Sofia", "Europe/Athens", "Europe/Helsinki", "Europe/Stockholm",
  "Europe/Oslo", "Europe/Copenhagen", "Europe/Dublin", "Europe/Lisbon",
  "UTC", "America/New_York", "America/Chicago", "America/Denver",
  "America/Los_Angeles", "America/Toronto", "America/Sao_Paulo",
  "Asia/Dubai", "Asia/Kolkata", "Asia/Singapore", "Asia/Tokyo",
  "Australia/Sydney", "Pacific/Auckland",
];

async function renderAdminPanel() {
  app.replaceChildren(el("p", "loading", t("loading")));
  let state;
  try {
    state = await api("/api/admin/state");
  } catch (e) {
    if (e.status === 401) return renderLogin();
    app.replaceChildren(el("div", "error-box", t("loadError")));
    return;
  }
  const cal = state.calendar || {};
  const days = (Array.isArray(state.days) ? [...state.days] : [])
    .sort((a, b) => String(a.date).localeCompare(String(b.date)));

  const frag = document.createDocumentFragment();

  const head = el("div", "admin-head");
  head.append(el("h1", null, "🎄 " + t("adminTitle")));
  const backLink = el("a", "btn btn-ghost btn-small", t("backToCalendar"));
  backLink.href = "/";
  const logoutBtn = el("button", "btn btn-ghost btn-small", t("logout"));
  logoutBtn.type = "button";
  logoutBtn.addEventListener("click", async () => {
    try { await api("/api/logout", { method: "POST", body: {} }); } catch (e) { /* ignore */ }
    renderAdmin();
  });
  head.append(backLink, logoutBtn);
  frag.append(head);

  /* Calendar settings */
  const settings = el("section", "panel wide");
  settings.append(el("h2", null, t("calendarSettings")));
  const fTitle = textInput("cal-title", cal.title);
  const fRecipient = textInput("cal-recipient", cal.recipient);
  const fStart = textInput("cal-start", cal.start_date, "date");
  const fEnd = textInput("cal-end", cal.end_date, "date");
  const fUnlock = textInput("cal-unlock", (cal.unlock_time || "00:00").slice(0, 5), "time");
  let browserTz = "";
  try { browserTz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) { /* ignore */ }
  const fTz = textInput("cal-timezone", cal.timezone || browserTz);
  const tzList = document.createElement("datalist");
  tzList.id = "tz-list";
  [...new Set([browserTz, ...TIMEZONES].filter(Boolean))]
    .forEach((z) => { const o = document.createElement("option"); o.value = z; tzList.append(o); });
  fTz.setAttribute("list", "tz-list");

  const grid = el("div", "form-grid");
  const cell = (...nodes) => { const d = el("div"); d.append(...nodes); return d; };
  grid.append(
    cell(field(t("calTitle"), fTitle)),
    cell(field(t("calRecipient"), fRecipient)),
    cell(field(t("startDate"), fStart)),
    cell(field(t("endDate"), fEnd)),
    cell(field(t("unlockTime"), fUnlock)),
    cell(field(t("timezone"), fTz), tzList),
  );
  const setErr = errorLine();
  const saveBtn = el("button", "btn btn-primary", t("save"));
  saveBtn.type = "button";
  saveBtn.addEventListener("click", async () => {
    setErr.hidden = true;
    saveBtn.disabled = true;
    try {
      await api("/api/admin/calendar", {
        method: "PUT",
        body: {
          title: fTitle.value.trim(),
          recipient: fRecipient.value.trim(),
          start_date: fStart.value,
          end_date: fEnd.value,
          unlock_time: fUnlock.value || "00:00",
          timezone: fTz.value.trim() || browserTz || "UTC",
        },
      });
      toast(t("saved"));
    } catch (e) {
      showError(setErr, e.message || t("saveError"));
    } finally {
      saveBtn.disabled = false;
    }
  });
  const setActions = el("div", "actions");
  setActions.append(saveBtn);
  settings.append(grid, setErr, setActions);
  frag.append(settings);

  /* Days list + editor host */
  const daysPanel = el("section", "panel wide");
  const daysHead = el("div", "admin-head");
  daysHead.append(el("h2", null, t("days")));
  const addBtn = el("button", "btn btn-red btn-small", t("addDay"));
  addBtn.type = "button";
  daysHead.append(addBtn);
  daysPanel.append(daysHead);

  const editorHost = el("div");
  daysPanel.append(editorHost);

  if (!days.length) daysPanel.append(el("p", "hint", t("noDays")));
  const list = el("div", "day-list");
  days.forEach((day) => {
    const row = el("div", "day-row");
    const grow = el("div", "grow");
    grow.append(el("strong", null, (day.title || "—")));
    const meta = formatDate(day.date) + " · " +
      t("blocksCount", Array.isArray(day.blocks) ? day.blocks.length : 0);
    grow.append(el("span", null, meta));
    row.append(grow);
    if (day.bonus) row.append(el("span", "badge", t("bonus")));
    const editBtn = el("button", "btn btn-ghost btn-small", t("edit"));
    editBtn.type = "button";
    editBtn.addEventListener("click", () => {
      editorHost.replaceChildren(buildDayEditor(day, () => renderAdminPanel()));
      editorHost.scrollIntoView({ behavior: "smooth", block: "start" });
    });
    const delBtn = el("button", "btn btn-danger btn-small", t("delete"));
    delBtn.type = "button";
    delBtn.addEventListener("click", async () => {
      if (!window.confirm(t("confirmDelete"))) return;
      delBtn.disabled = true;
      try {
        await api("/api/admin/days/" + encodeURIComponent(day.id), { method: "DELETE" });
        toast(t("deleted"));
        renderAdminPanel();
      } catch (e) {
        toast(e.message || t("genericError"), true);
        delBtn.disabled = false;
      }
    });
    row.append(editBtn, delBtn);
    list.append(row);
  });
  daysPanel.append(list);
  frag.append(daysPanel);

  addBtn.addEventListener("click", () => {
    const blank = {
      id: null, date: cal.start_date || "", title: "", bonus: false,
      blocks: [{ type: "letter", title: "", text: "", url: "", answer: "" }],
    };
    editorHost.replaceChildren(buildDayEditor(blank, () => renderAdminPanel()));
    editorHost.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  app.replaceChildren(frag);
}

const BLOCK_TYPES = ["letter", "clue", "voucher", "riddle", "media"];
const BLOCK_TYPE_KEY = {
  letter: "typeLetter", clue: "typeClue", voucher: "typeVoucher",
  riddle: "typeRiddle", media: "typeMedia",
};

function buildDayEditor(day, onSaved) {
  const isNew = day.id === null || day.id === undefined;
  const box = el("section", "block-editor");
  box.append(el("h3", null, isNew ? t("newDay") : t("editDay")));

  const fDate = textInput(null, day.date, "date");
  const fTitle = textInput(null, day.title);
  const bonusLabel = el("label", "checkbox");
  const fBonus = document.createElement("input");
  fBonus.type = "checkbox";
  fBonus.checked = !!day.bonus;
  bonusLabel.append(fBonus, document.createTextNode(t("isBonus")));

  const grid = el("div", "form-grid");
  const cell = (...nodes) => { const d = el("div"); d.append(...nodes); return d; };
  grid.append(cell(field(t("dayDate"), fDate)), cell(field(t("dayTitle"), fTitle)));
  box.append(grid, bonusLabel);
  box.append(el("h4", null, t("blocks")));

  const blocksHost = el("div");
  box.append(blocksHost);

  const blockEditors = [];
  const addBlockEditor = (block) => {
    const wrap = el("div", "block-editor");
    const head = el("div", "block-editor-head");
    head.append(el("strong", null, "🧩"));
    const removeBtn = el("button", "btn btn-danger btn-small", t("removeBlock"));
    removeBtn.type = "button";
    head.append(removeBtn);
    wrap.append(head);

    const typeSelect = document.createElement("select");
    BLOCK_TYPES.forEach((type) => {
      const opt = document.createElement("option");
      opt.value = type;
      opt.textContent = t(BLOCK_TYPE_KEY[type]);
      typeSelect.append(opt);
    });
    typeSelect.value = BLOCK_TYPES.includes(block.type) ? block.type : "letter";
    const bTitle = textInput(null, block.title);
    const bText = document.createElement("textarea");
    bText.value = block.text ?? "";
    const bUrl = textInput(null, block.url, "url");
    bUrl.placeholder = "https://…";
    const bAnswer = textInput(null, block.answer);

    const urlField = el("div");
    urlField.append(field(t("blockUrl"), bUrl));
    const answerField = el("div");
    answerField.append(field(t("blockAnswer"), bAnswer));
    const syncVisibility = () => {
      urlField.classList.toggle("hidden", typeSelect.value !== "media");
      answerField.classList.toggle("hidden", typeSelect.value !== "riddle");
    };
    typeSelect.addEventListener("change", syncVisibility);

    wrap.append(field(t("blockType"), typeSelect), field(t("blockTitle"), bTitle),
      field(t("blockText"), bText), urlField, answerField);
    syncVisibility();

    const entry = { wrap, typeSelect, bTitle, bText, bUrl, bAnswer };
    removeBtn.addEventListener("click", () => {
      wrap.remove();
      const i = blockEditors.indexOf(entry);
      if (i >= 0) blockEditors.splice(i, 1);
    });
    blockEditors.push(entry);
    blocksHost.append(wrap);
  };
  (Array.isArray(day.blocks) && day.blocks.length ? day.blocks : [])
    .forEach((b) => addBlockEditor(b || {}));

  const addBlockBtn = el("button", "btn btn-ghost btn-small", t("addBlock"));
  addBlockBtn.type = "button";
  addBlockBtn.addEventListener("click", () =>
    addBlockEditor({ type: "letter", title: "", text: "", url: "", answer: "" }));

  const err = errorLine();
  const saveBtn = el("button", "btn btn-primary", isNew ? t("create") : t("save"));
  saveBtn.type = "button";
  saveBtn.addEventListener("click", async () => {
    err.hidden = true;
    const payload = {
      date: fDate.value,
      title: fTitle.value.trim(),
      bonus: fBonus.checked,
      blocks: blockEditors.map((e) => ({
        type: e.typeSelect.value,
        title: e.bTitle.value.trim(),
        text: e.bText.value,
        url: e.bUrl.value.trim(),
        answer: e.bAnswer.value.trim(),
      })),
    };
    saveBtn.disabled = true;
    try {
      if (isNew) {
        await api("/api/admin/days", { method: "POST", body: payload });
      } else {
        await api("/api/admin/days/" + encodeURIComponent(day.id),
          { method: "PUT", body: payload });
      }
      toast(t("saved"));
      onSaved();
    } catch (e) {
      showError(err, e.message || t("saveError"));
      saveBtn.disabled = false;
    }
  });
  const cancelBtn = el("button", "btn btn-ghost", t("cancel"));
  cancelBtn.type = "button";
  cancelBtn.addEventListener("click", () => box.remove());

  const actions = el("div", "actions");
  actions.append(addBlockBtn, el("span", "spacer"), cancelBtn, saveBtn);
  box.append(err, actions);
  return box;
}

/* ---------------- Boot / language switch ---------------- */

const isAdmin = window.location.pathname.startsWith("/admin");

function applyLang() {
  document.documentElement.lang = lang === "cs" ? "cs" : "en";
  document.getElementById("footer-text").textContent = t("footer");
  document.querySelectorAll(".lang-switch button").forEach((btn) => {
    btn.setAttribute("aria-pressed", btn.dataset.lang === lang ? "true" : "false");
  });
}

document.querySelectorAll(".lang-switch button").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (btn.dataset.lang === lang) return;
    lang = btn.dataset.lang;
    try { localStorage.setItem("openadvent-lang", lang); } catch (e) { /* ignore */ }
    applyLang();
    closeModal();
    if (isAdmin) renderAdmin(); else renderCalendar();
  });
});

applyLang();
if (isAdmin) renderAdmin(); else renderCalendar();
