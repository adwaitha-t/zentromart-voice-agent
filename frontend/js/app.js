// ZentroMart Support Console - talks to the FastAPI backend with fetch().
// No keys or credentials live here; they stay in the backend .env file.
"use strict";

const API = location.port === "8000" ? "" : "http://localhost:8000";
const $ = (id) => document.getElementById(id);

/* ---------- helpers ---------- */
async function api(path, options = {}) {
  let res;
  try {
    res = await fetch(API + path, options);
  } catch {
    throw new Error("Cannot reach the server. Is the backend running?");
  }
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") msg = body.detail;
      else if (Array.isArray(body.detail))
        msg = body.detail.map((d) => d.msg.replace("Value error, ", "")).join(" ");
    } catch { /* keep default */ }
    throw new Error(msg);
  }
  return res;
}
const getJSON = async (path) => (await api(path)).json();
const sendJSON = async (path, method, data) =>
  (await api(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })).json();

// Build elements safely (textContent only, so user text can never inject HTML).
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === "class") node.className = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const c of children) node.append(c instanceof Node ? c : document.createTextNode(c ?? ""));
  return node;
}
const badge = (v) => el("span", { class: `badge ${v}` }, String(v ?? "").replace(/_/g, " "));
const inr = (n) => (n == null ? "–" : "₹" + Number(n).toLocaleString("en-IN"));
const fmtDate = (s) => (s ? s.replace("T", " ") : "–");

let toastTimer;
function toast(msg, bad = false) {
  const t = $("toast");
  t.textContent = msg;
  t.className = "toast show" + (bad ? " bad" : "");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (t.className = "toast"), 3500);
}

/* ---------- navigation ---------- */
const pages = ["dashboard", "orders", "tickets", "chat", "voice"];
const loaders = { dashboard: loadDashboard, tickets: loadTickets, voice: initVoicePage };

function showPage() {
  const name = pages.includes(location.hash.slice(1)) ? location.hash.slice(1) : "dashboard";
  pages.forEach((p) => ($("page-" + p).hidden = p !== name));
  document.querySelectorAll("nav a").forEach((a) =>
    a.classList.toggle("active", a.dataset.page === name));
  $("sidebar").classList.remove("open");
  if (loaders[name]) loaders[name]();
}
window.addEventListener("hashchange", showPage);
$("menuBtn").addEventListener("click", () => $("sidebar").classList.toggle("open"));

async function checkApi() {
  const s = $("apiState");
  try {
    await getJSON("/api/health");
    s.textContent = "Server connected";
    s.className = "api-state ok";
  } catch {
    s.textContent = "Server offline";
    s.className = "api-state bad";
  }
}

/* ---------- dashboard ---------- */
async function loadDashboard() {
  try {
    const d = await getJSON("/api/dashboard");
    $("statOrders").textContent = d.total_orders.toLocaleString("en-IN");
    $("statCustomers").textContent = d.total_customers.toLocaleString("en-IN");
    $("statTickets").textContent = d.total_tickets.toLocaleString("en-IN");
    $("statOpen").textContent = d.open_tickets.toLocaleString("en-IN");

    const bars = $("statusBars");
    bars.replaceChildren();
    const max = Math.max(1, ...Object.values(d.tickets_by_status));
    for (const status of ["open", "in_progress", "resolved", "closed"]) {
      const n = d.tickets_by_status[status] || 0;
      const fill = el("i");
      fill.style.width = (n / max) * 100 + "%";
      bars.append(el("div", { class: "bar" }, badge(status), el("div", {}, fill), String(n)));
    }

    const tickets = (await getJSON("/api/tickets?limit=5"));
    const body = $("recentTickets");
    body.replaceChildren();
    if (!tickets.length) body.append(el("tr", {}, el("td", { colspan: "4" }, "No tickets yet.")));
    tickets.forEach((t) => body.append(el("tr", {},
      el("td", {}, t.ticket_id), el("td", {}, t.order_id || "–"),
      el("td", { class: "issue" }, t.issue), el("td", {}, badge(t.status)))));
  } catch (e) { toast(e.message, true); }
}

/* ---------- orders ---------- */
let pendingOrderId = null;
const orderError = $("orderError");

function resetOrderForm() {
  pendingOrderId = null;
  $("orderStep1").hidden = false;
  $("orderStep2").hidden = true;
  $("orderId").value = "";
  $("verifyValue").value = "";
  orderError.textContent = "";
}
$("orderBack").addEventListener("click", resetOrderForm);

$("orderForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  orderError.textContent = "";
  if (!pendingOrderId) {
    const id = $("orderId").value.replace(/\D/g, "");
    if (id.length !== 8) { orderError.textContent = "Order ID must be 8 digits."; return; }
    pendingOrderId = id;
    $("orderIdShown").textContent = id;
    $("orderStep1").hidden = true;
    $("orderStep2").hidden = false;
    $("orderResult").hidden = true;
    $("verifyValue").focus();
    return;
  }
  const method = document.querySelector("input[name=vmethod]:checked").value;
  const value = $("verifyValue").value.replace(/\D/g, "");
  const expected = method === "phone_last4" ? 4 : 6;
  if (value.length !== expected) {
    orderError.textContent = `Enter exactly ${expected} digits.`;
    return;
  }
  try {
    const data = await sendJSON("/api/orders/verify", "POST",
      { order_id: pendingOrderId, method, value });
    renderOrder(data);
    resetOrderForm();
  } catch (e) {
    orderError.textContent = e.message;
    $("verifyValue").value = "";
  }
});

function dl(rows) {
  const list = el("dl");
  rows.forEach(([k, v]) => list.append(el("dt", {}, k), el("dd", {}, v instanceof Node ? v : v ?? "–")));
  return list;
}

function renderOrder({ order: o, customer: c, items, timeline }) {
  const box = $("orderResult");
  box.replaceChildren();

  const customer = el("div", { class: "card" }, el("h2", {}, "Customer"), dl([
    ["Name", c.name + (c.is_plus ? " (Plus member)" : "")],
    ["Customer ID", c.customer_id], ["Email", c.email],
    ["Phone", c.phone_masked], ["Location", `${c.city}, ${c.state}`],
  ]));

  const delivery = el("div", { class: "card" }, el("h2", {}, "Order & delivery"), dl([
    ["Order ID", o.order_id], ["Status", badge(o.status)],
    ["Placed", fmtDate(o.placed_at)], ["Delivery type", o.delivery_type],
    ["Delivery pincode", o.delivery_pincode], ["Promised date", o.promised_date],
    ["Shipped on", o.shipped_on], ["Delivered on", o.delivered_on],
    ["Delivery attempts", o.delivery_attempts],
    ["Payment", o.payment_method],
  ]));

  const rows = items.map((i) => el("tr", {},
    el("td", {}, i.title), el("td", {}, String(i.qty)),
    el("td", {}, inr(i.unit_price_inr)), el("td", {}, inr(i.qty * i.unit_price_inr))));
  const itemsCard = el("div", { class: "card" }, el("h2", {}, "Items"),
    el("div", { class: "table-wrap" }, el("table", {},
      el("thead", {}, el("tr", {}, ...["Product", "Qty", "Unit price", "Line total"].map((h) => el("th", {}, h)))),
      el("tbody", {}, ...rows))),
    dl([
      ["Subtotal", inr(o.subtotal_inr)],
      ["Coupon discount", o.coupon_discount_inr ? "−" + inr(o.coupon_discount_inr) : "–"],
      ["Delivery fee", inr(o.delivery_fee_inr)], ["COD fee", inr(o.cod_fee_inr)],
      ["Total", el("b", {}, inr(o.total_inr))],
    ]));

  const extra = [];
  if (o.return_status) extra.push(["Return", `${o.return_status.replace(/_/g, " ")} – ${o.return_reason || ""}`]);
  if (o.return_refund_amount_inr) extra.push(["Return refund", inr(o.return_refund_amount_inr)]);
  if (o.cancellation_refund_amount_inr) extra.push(["Cancellation refund", inr(o.cancellation_refund_amount_inr)]);
  if (o.damage_status) extra.push(["Damage report", `${o.damage_issue || ""} – ${o.damage_status.replace(/_/g, " ")}`]);
  const tl = el("div", { class: "card" }, el("h2", {}, "Timeline"),
    el("ol", { class: "timeline" }, ...timeline.map((t) => el("li", {}, t))));

  const actions = el("div", { class: "card" },
    el("button", { class: "btn", onclick: () => {
      $("tCustomer").value = c.customer_id;
      $("tOrder").value = o.order_id;
      location.hash = "#tickets";
    } }, "Raise a ticket for this order"));

  box.append(el("div", { class: "detail-grid" }, customer, delivery), itemsCard);
  if (extra.length) box.append(el("div", { class: "card" }, el("h2", {}, "Returns, refunds & issues"), dl(extra)));
  box.append(tl, actions);
  box.hidden = false;
  box.scrollIntoView({ behavior: "smooth" });
}

/* ---------- tickets ---------- */
const STATUSES = ["open", "in_progress", "resolved", "closed"];

async function loadTickets() {
  const params = new URLSearchParams();
  const q = $("tQuery").value.trim();
  if (q) params.set("q", q);
  if ($("tStatusFilter").value) params.set("status", $("tStatusFilter").value);
  try {
    const tickets = await getJSON("/api/tickets?" + params);
    const body = $("ticketRows");
    body.replaceChildren();
    tickets.forEach((t) => {
      const select = el("select", { "aria-label": "Change status of " + t.ticket_id },
        ...STATUSES.map((s) => {
          const o = el("option", { value: s }, s.replace("_", " "));
          if (s === t.status) o.selected = true;
          return o;
        }));
      select.addEventListener("change", async () => {
        select.disabled = true;
        try {
          await sendJSON(`/api/tickets/${encodeURIComponent(t.ticket_id)}`, "PATCH", { status: select.value });
          t.status = select.value;
          toast(`${t.ticket_id} marked ${select.value.replace("_", " ")}`);
        } catch (e) {
          select.value = t.status;
          toast(e.message, true);
        }
        select.disabled = false;
      });
      body.append(el("tr", {},
        el("td", {}, t.ticket_id), el("td", {}, t.customer_id || "–"),
        el("td", {}, t.order_id || "–"), el("td", { class: "issue" }, t.issue),
        el("td", {}, badge(t.priority)), el("td", {}, fmtDate(t.created_at)),
        el("td", {}, select)));
    });
    $("ticketCount").textContent = tickets.length
      ? `${tickets.length} ticket(s)` : "No tickets found.";
  } catch (e) { toast(e.message, true); }
}

$("ticketSearch").addEventListener("submit", (e) => { e.preventDefault(); loadTickets(); });
$("tStatusFilter").addEventListener("change", loadTickets);
$("tClear").addEventListener("click", () => {
  $("tQuery").value = ""; $("tStatusFilter").value = ""; loadTickets();
});

$("ticketForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  $("ticketError").textContent = "";
  try {
    const t = await sendJSON("/api/tickets", "POST", {
      customer_id: $("tCustomer").value,
      order_id: $("tOrder").value || null,
      issue: $("tIssue").value,
      priority: $("tPriority").value,
    });
    toast(`Ticket ${t.ticket_id} created`);
    $("tIssue").value = "";
    $("tOrder").value = "";
    loadTickets();
  } catch (e) { $("ticketError").textContent = e.message; }
});

/* ---------- chat ---------- */
function addMessage(log, who, text, extras = []) {
  const m = el("div", { class: `msg ${who}` }, text);
  extras.forEach((x) => m.append(x));
  log.append(m);
  log.scrollTop = log.scrollHeight;
  return m;
}

// Turns a chatbot reply into UI: source note + action button.
function replyExtras(r, lastQuestion) {
  const extras = [];
  if (r.evidence && r.evidence.length && r.status === "answered") {
    const e = r.evidence[0];
    extras.push(el("small", {}, `Source: ${e.source} [${e.section_id}]`));
  }
  if (r.action === "open_ticket") {
    extras.push(el("button", { class: "btn", onclick: () => {
      $("tIssue").value = lastQuestion.length >= 10 ? lastQuestion : "";
      location.hash = "#tickets";
      $("tCustomer").focus();
    } }, "Raise a support ticket"));
  } else if (r.action === "open_orders") {
    extras.push(el("button", { class: "btn", onclick: () => (location.hash = "#orders") }, "Open Order Lookup"));
  }
  return extras;
}

async function askBot(message) {
  return sendJSON("/api/chat", "POST", { message });
}

addMessage($("chatLog"), "bot",
  "Hi! I'm the ZentroMart assistant. Ask me about refunds, returns, cancellations, delivery or warranty.");

$("chatForm").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const input = $("chatInput");
  const message = input.value.trim();
  if (!message) return;
  input.value = "";
  addMessage($("chatLog"), "user", message);
  const thinking = addMessage($("chatLog"), "bot", "Thinking…");
  try {
    const r = await askBot(message);
    thinking.remove();
    addMessage($("chatLog"), "bot", r.reply, replyExtras(r, message));
  } catch (e) {
    thinking.textContent = e.message;
  }
});

/* ---------- voice ---------- */
let voiceReady = false;
let recorder = null;
let stream = null;
let stopTimer = null;
const micBtn = $("micBtn");
micBtn.disabled = true; // enabled once the backend reports Gnani is configured

async function initVoicePage() {
  if (voiceReady) return;
  try {
    const s = await getJSON("/api/voice/status");
    if (s.configured) {
      voiceReady = true;
      $("voiceNotice").textContent = "Voice powered by Gnani AI speech-to-text and text-to-speech.";
      micBtn.disabled = false;
    } else {
      $("voiceNotice").textContent = !s.api_key_set
        ? "Voice needs GNANI_API_KEY in your .env file. Add it and restart the backend."
        : "The Gnani Python package is not installed in the backend environment.";
      micBtn.disabled = true;
    }
  } catch (e) {
    $("voiceNotice").textContent = e.message;
    micBtn.disabled = true;
  }
}

micBtn.addEventListener("click", async () => {
  if (recorder && recorder.state === "recording") { recorder.stop(); return; }
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    toast("Microphone access was blocked.", true);
    return;
  }
  const chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (e) => chunks.push(e.data);
  recorder.onstop = () => {
    clearTimeout(stopTimer);
    stream.getTracks().forEach((t) => t.stop());
    micBtn.classList.remove("rec");
    handleRecording(new Blob(chunks, { type: recorder.mimeType }));
  };
  recorder.start();
  micBtn.classList.add("rec");
  $("voiceState").textContent = "Listening… press again to stop.";
  stopTimer = setTimeout(() => recorder.state === "recording" && recorder.stop(), 15000);
});

// Gnani expects a WAV file, so convert the browser recording to 16 kHz mono WAV.
async function toWav16k(blob) {
  const ctx = new AudioContext();
  const decoded = await ctx.decodeAudioData(await blob.arrayBuffer());
  ctx.close();
  const length = Math.ceil(decoded.duration * 16000);
  const offline = new OfflineAudioContext(1, length, 16000);
  const src = offline.createBufferSource();
  src.buffer = decoded;
  src.connect(offline.destination);
  src.start();
  const samples = (await offline.startRendering()).getChannelData(0);
  const view = new DataView(new ArrayBuffer(44 + samples.length * 2));
  const str = (o, s) => [...s].forEach((c, i) => view.setUint8(o + i, c.charCodeAt(0)));
  str(0, "RIFF"); view.setUint32(4, 36 + samples.length * 2, true); str(8, "WAVEfmt ");
  view.setUint32(16, 16, true); view.setUint16(20, 1, true); view.setUint16(22, 1, true);
  view.setUint32(24, 16000, true); view.setUint32(28, 32000, true);
  view.setUint16(32, 2, true); view.setUint16(34, 16, true);
  str(36, "data"); view.setUint32(40, samples.length * 2, true);
  samples.forEach((s, i) => {
    const v = Math.max(-1, Math.min(1, s));
    view.setInt16(44 + i * 2, v < 0 ? v * 0x8000 : v * 0x7fff, true);
  });
  return new Blob([view], { type: "audio/wav" });
}

async function handleRecording(blob) {
  const log = $("voiceLog");
  micBtn.disabled = true;
  try {
    $("voiceState").textContent = "Converting speech to text…";
    const form = new FormData();
    form.append("audio", await toWav16k(blob), "voice.wav");
    const { transcript } = await (await api("/api/voice/transcribe", { method: "POST", body: form })).json();
    if (!transcript) {
      $("voiceState").textContent = "I couldn't hear anything. Please try again.";
      return;
    }
    addMessage(log, "user", transcript);

    $("voiceState").textContent = "Finding an answer…";
    const r = await askBot(transcript);
    addMessage(log, "bot", r.reply, replyExtras(r, transcript));

    $("voiceState").textContent = "Speaking…";
    try {
      const audio = await (await api("/api/voice/speak", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: r.reply.slice(0, 1500) }),
      })).blob();
      const player = new Audio(URL.createObjectURL(audio));
      await player.play();
      await new Promise((done) => { player.onended = done; player.onerror = done; });
    } catch (e) { toast("Could not play voice reply: " + e.message, true); }
    $("voiceState").textContent = "Press the microphone to ask another question.";
  } catch (e) {
    $("voiceState").textContent = e.message;
    toast(e.message, true);
  } finally {
    micBtn.disabled = false;
  }
}

/* ---------- start ---------- */
checkApi();
showPage();
