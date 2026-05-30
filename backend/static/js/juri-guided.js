/**
 * Agent-Auth — Jüri rehberli demonstrasyon (SSE + 3 panel)
 */
(function () {
  const API = "/api/v1";
  const $ = (id) => document.getElementById(id);

  const OLAY = {
    demo_start: "Demo başladı",
    agent_registered: "Ajan kaydı",
    token_issued: "Geçici izin",
    checkout_approved: "Ödeme onayı",
    demo_complete: "Tamamlandı",
    system: "Sistem",
  };

  const USER_SCREENS = {
    idle: () => `<div class="phone-card"><label>Durum</label><div class="val">Hazır</div></div>
      <p style="color:var(--muted);font-size:0.72rem">Demoyu başlatın — seyahat botu senaryosu yüklenecek.</p>`,
    register: (d) => `
      <div class="phone-card"><label>Uygulama</label><div class="val">Halkbank · Agent-Auth</div></div>
      <div class="phone-card"><label>Ajan</label><div class="val">Seyahat Optimizasyon Botu</div></div>
      <div class="phone-card"><label>Limit</label><div class="val">8.000 ₺ / 48 saat</div></div>
      <div class="phone-card"><label>Kategoriler</label><div class="val">Havayolu (4511), Otel (7011)</div></div>
      <div class="phone-card" style="border-color:#2a6f68"><label>✓</label><div class="val">Anahtar üretildi</div></div>
      ${d?.agent_id ? `<div class="phone-card"><label>ID</label><div class="val" style="font-size:0.65rem">${d.agent_id}</div></div>` : ""}`,
    agent_working: () => `
      <div class="agent-pulse"><span class="dot"></span><span class="dot"></span><span class="dot"></span>
        <span>Bot siteleri tarıyor…</span></div>
      <div class="phone-card" style="margin-top:10px"><label>Bulunan</label><div class="val">THY — 3.200 ₺</div></div>`,
    agent_signing: () => `
      <div class="phone-card"><label>Ajan</label><div class="val">İmza oluşturuluyor…</div></div>
      <div class="phone-card"><label>Güvenlik</label><div class="val">Kart verisi gönderilmiyor</div></div>`,
    token_issued: (d) => `
      <div class="phone-card"><label>Banka</label><div class="val">Geçici jeton verildi</div></div>
      <div class="phone-card"><label>Süre</label><div class="val">10 dakika (TTL)</div></div>
      ${d?.verification_ms ? `<div class="phone-card"><label>Doğrulama</label><div class="val">${d.verification_ms} ms</div></div>` : ""}`,
    payment_ok: (d) => `
      <div class="phone-notif">
        <strong>✓ Ödeme onaylandı</strong><br/>
        ${d?.merchant || "İşyeri"} — ${(d?.amount || 0).toLocaleString("tr-TR")} ₺
      </div>`,
    complete: (d) => `
      <div class="phone-notif" style="border-color:var(--ok)">
        <strong>Agent-Auth bilgilendirme</strong><br/>
        Yapay zekâ ajanınız, kurallar dahilinde
        <strong>${(d?.total_spent || 6450).toLocaleString("tr-TR")} ₺</strong>
        seyahat rezervasyonunu tamamladı.
      </div>
      <div class="phone-card" style="margin-top:8px"><label>Toplam</label>
        <div class="val">${(d?.total_spent || 6450).toLocaleString("tr-TR")} / 8.000 ₺</div></div>`,
  };

  let eventSource = null;
  let stepIndex = 0;
  const totalSteps = 8;

  function setStatus(text, kind) {
    const el = $("statusPill");
    if (!el) return;
    el.textContent = text;
    el.className = "status-pill " + (kind || "");
  }

  function renderCode(code, runLine) {
    const box = $("codePanel");
    if (!code || !box) return;
    let html = `<div class="code-file"><div class="fname">${code.title || code.file}</div>`;
    for (const line of code.lines || []) {
      let cls = "code-line";
      if (line.hl) cls += " hl";
      if (runLine === line.n) cls += " run";
      html += `<div class="${cls}"><span class="ln">${line.n}</span><span>${escapeHtml(line.t)}</span></div>`;
    }
    html += "</div>";
    box.innerHTML = html;
  }

  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function renderDiagram(active) {
    const nodes = document.querySelectorAll(".dnode");
    const arrows = document.querySelectorAll(".darrow");
    nodes.forEach((n) => {
      n.classList.toggle("active", active.includes(n.dataset.id));
    });
    arrows.forEach((a) => a.classList.remove("active"));
  }

  function renderUser(screen, data) {
    const el = $("userPanel");
    if (!el || !USER_SCREENS[screen]) return;
    el.innerHTML = USER_SCREENS[screen](data || {});
  }

  function updateProgress(idx) {
    document.querySelectorAll(".step-progress .pip").forEach((p, i) => {
      p.classList.remove("done", "current");
      if (i < idx) p.classList.add("done");
      if (i === idx) p.classList.add("current");
    });
  }

  function appendLog(text) {
    const ul = $("eventLog");
    if (!ul) return;
    const li = document.createElement("li");
    li.className = "new";
    li.textContent = text;
    ul.prepend(li);
    if (ul.children.length > 12) ul.lastChild.remove();
  }

  function setTerminal(text) {
    const t = $("terminalOut");
    if (t) t.textContent = text;
  }

  function setNarration(title, text) {
    const bar = $("narrationBar");
    if (bar) bar.innerHTML = `<strong>${escapeHtml(title)}</strong> ${escapeHtml(text)}`;
  }

  async function checkHealth() {
    try {
      const r = await fetch("/health");
      if (!r.ok) throw new Error();
      setStatus("Sunucu bağlı ✓", "ok");
      const btn = $("btnStart");
      if (btn) btn.disabled = false;
      return true;
    } catch {
      setStatus("Sunucu kapalı", "err");
      return false;
    }
  }

  function stopDemo() {
    if (eventSource) {
      eventSource.close();
      eventSource = null;
    }
    const btn = $("btnStart");
    if (btn) {
      btn.disabled = false;
      btn.textContent = "▶ Rehberli Demoyu Başlat";
    }
    setStatus("Sunucu bağlı ✓", "ok");
  }

  function startDemo() {
    if (eventSource) return;
    const btn = $("btnStart");
    if (btn) {
      btn.disabled = true;
      btn.textContent = "Demo çalışıyor…";
    }
    setStatus("Canlı akış…", "run");
    $("eventLog").innerHTML = "";
    stepIndex = 0;
    updateProgress(0);

    eventSource = new EventSource(API + "/demo/stream-travel");

    eventSource.onmessage = (ev) => {
      let msg;
      try {
        msg = JSON.parse(ev.data);
      } catch {
        return;
      }

      if (msg.type === "step") {
        stepIndex = SCENARIO_IDS.indexOf(msg.id);
        if (stepIndex < 0) stepIndex = 0;
        updateProgress(stepIndex);
        setNarration(msg.title, msg.narration);
        if (msg.code) renderCode(msg.code);
        if (msg.diagram) renderDiagram(msg.diagram.active || []);
        if (msg.user_screen) renderUser(msg.user_screen, msg.payment || {});
        if (msg.api) setTerminal("→ " + msg.api + " …");
        appendLog(msg.title);
      }

      if (msg.type === "result") {
        const d = msg.data || {};
        if (msg.step_id === "register") renderUser("register", d);
        if (msg.step_id === "flight_token") renderUser("token_issued", d);
        if (msg.step_id === "flight_pay") renderUser("payment_ok", { merchant: "Turkish Airlines", amount: 3200 });
        if (msg.step_id === "hotel_flow") renderUser("payment_ok", { merchant: "Grand Plaza Hotel", amount: 3250 });
        if (msg.step_id === "complete") {
          renderUser("complete", d);
          document.querySelectorAll(".step-progress .pip").forEach((p) => p.classList.add("done"));
        }
        if (d && !d.info) setTerminal("✓ " + JSON.stringify(d, null, 0).slice(0, 200) + "…");
        loadServerEvents();
      }

      if (msg.type === "done") {
        stopDemo();
        setNarration("Bitti", "Demonstrasyon tamamlandı. Sorularınızı alabiliriz.");
      }

      if (msg.error) {
        setTerminal("HATA: " + msg.error);
        stopDemo();
      }
    };

    eventSource.onerror = () => {
      setTerminal("Bağlantı koptu — sunucuyu kontrol edin.");
      stopDemo();
    };
  }

  async function loadServerEvents() {
    try {
      const r = await fetch(API + "/events?limit=8");
      const data = await r.json();
      (data.events || []).slice(0, 4).forEach((e) => {
        const label = OLAY[e.type] || e.type;
        appendLog(label + ": " + e.message);
      });
    } catch (_) {}
  }

  const SCENARIO_IDS = [
    "intro",
    "register",
    "agent_search",
    "flight_sign",
    "flight_token",
    "flight_pay",
    "hotel_flow",
    "complete",
  ];

  window.JuriDemo = { checkHealth, startDemo, stopDemo, renderUser, renderCode };

  document.addEventListener("DOMContentLoaded", () => {
    checkHealth();
    const btn = $("btnStart");
    if (btn) btn.addEventListener("click", startDemo);
    const stop = $("btnStop");
    if (stop) stop.addEventListener("click", () => {
      stopDemo();
      fetch(API + "/demo/reset", { method: "POST" });
    });
    renderUser("idle");
    renderDiagram([]);
    renderCode({
      file: "—",
      title: "Kod burada canlı vurgulanacak",
      lines: [{ n: 1, t: "# Demoyu başlatın", hl: true }],
    });
  });
})();
