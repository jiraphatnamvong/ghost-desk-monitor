// Ghost-Desk live dashboard: reads what the gateway writes to Supabase and shows it.
//   ./               room map: every desk, the room's air, light and sound
//   ./?desk=1        one desk, for the QR code on that desk (phones)
//   ./?view=staff    belongings to collect, silent desks, the demo-mode switch
//   ./?view=cards    printable desk cards with QR codes
// Data: tables desk_events, room_env and settings from cloud/schema.sql. New desk rows and the demo switch
// arrive by Supabase Realtime; the room row is polled (one arrives a minute).
(() => {
  "use strict";

  const cfg = window.GHOST_DESK;
  const app = document.getElementById("app");
  const linkState = document.getElementById("link-state");
  const params = new URLSearchParams(location.search);
  const view = params.has("desk") ? "desk" : params.get("view") || "room";

  // The desk rule, in seconds; the same numbers as firmware/gateway/config.h.
  const TIMING = { normal: { seat: 60, away: 120, warn: 1200, release: 1800 }, demo: { seat: 5, away: 10, warn: 20, release: 30 } };
  const STATE = {
    FREE: { word: "Free", ink: "green" },
    IN_USE: { word: "In use", ink: "pink" },
    AWAY: { word: "Away", ink: "yellow" },
    OFFLINE: { word: "No signal", ink: "none" }, // a dashed outline, not a highlighter: nothing is known
  };
  const ROOM_EVERY_MS = 30000;
  const GATEWAY_SILENT_S = 180; // the gateway posts a room row every minute

  /* ---------- small helpers ---------- */

  function h(tag, attrs, ...children) {
    const el = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value === undefined || value === null || value === false) continue;
      if (key === "class") el.className = value;
      else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
      else el.setAttribute(key, value === true ? "" : value);
    }
    for (const child of children.flat(Infinity)) {
      if (child === null || child === undefined || child === false) continue;
      el.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return el;
  }

  const secondsSince = (iso) => Math.max(0, (Date.now() - new Date(iso).getTime()) / 1000);
  const clock = (iso) => new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hourCycle: "h23" });
  const ago = (iso) => `${span(secondsSince(iso))} ago`;

  function span(seconds) {
    const s = Math.max(0, Math.round(seconds));
    if (s < 60) return `${s} s`;
    const m = Math.floor(s / 60);
    if (m < 60) return `${m} min`;
    return `${Math.floor(m / 60)} h ${m % 60} min`;
  }

  function mark(ink, text) {
    return h("span", { class: "hl", "data-ink": ink || undefined }, text);
  }

  function deskName(id) {
    return (cfg.desks.find((desk) => desk.id === id) || { name: `D${String(id).padStart(2, "0")}` }).name;
  }

  /* ---------- no config yet: say how to set it up ---------- */

  if (!cfg || !cfg.supabaseUrl || cfg.supabaseUrl.includes("your-project") || !window.supabase) {
    linkState.textContent = "Not set up";
    app.append(
      h(
        "section",
        { class: "sheet setup" },
        h("h1", {}, "Set up the dashboard"),
        h("p", { class: "lede" }, "This page needs your Supabase project before it can show anything."),
        h(
          "ol",
          {},
          h("li", {}, "Copy ", h("code", {}, "config.example.js"), " to ", h("code", {}, "config.js"), " in this folder."),
          h("li", {}, "Fill in the Supabase URL and anon key (Supabase → Project Settings → API) and your desks."),
          h("li", {}, "Reload this page."),
        ),
        !window.supabase ? h("p", { class: "note" }, "The Supabase library did not load: check the internet connection.") : null,
      ),
    );
    return;
  }

  const db = window.supabase.createClient(cfg.supabaseUrl, cfg.supabaseAnonKey);

  /* ---------- live state ---------- */

  const events = new Map(cfg.desks.map((desk) => [desk.id, []])); // newest first, per desk
  let room = null;
  let demo = false;
  let releasedWithItems = [];
  let seatedRows = []; // IN_USE rows of the last 12 h: was a released desk used again?
  let lastError = "";
  let loaded = false; // false until the first read from the database finishes
  let showDemo = false; // staff view: list demo-mode releases too
  const arrivals = []; // ms from the gateway's timestamp to this screen, for the latency metric

  function addEvent(row) {
    if (!events.has(row.node_id)) return;
    const list = events.get(row.node_id);
    if (list.some((item) => item.id === row.id)) return;
    list.unshift(row);
    list.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
    list.length = Math.min(list.length, 40);
    if (row.reason === "timeout_items_left") releasedWithItems.unshift(row);
    if (row.state === "IN_USE") seatedRows.unshift(row);
  }

  // What the desk shows now, worked out from its newest rows.
  function deskNow(id) {
    const list = events.get(id) || [];
    const latest = list[0];
    if (!latest) return null;
    const state = STATE[latest.state] ? latest.state : "OFFLINE";
    const entered = list.find((row) => row.state === state && row.prev_state !== row.state) || latest;
    const timing = latest.demo ? TIMING.demo : TIMING.normal;
    const absent = (latest.absent_s || 0) + secondsSince(latest.created_at);
    // "line_warning" is the reason older rows have (before the switch to Discord).
    const warned = list.some((row) => (row.reason === "warning_sent" || row.reason === "line_warning") && new Date(row.created_at) >= new Date(entered.created_at));
    return { id, state, latest, entered, timing, absent, warned, items: latest.ai_class === "items_only", demo: latest.demo };
  }

  // One short line under the state word: how long, and since when.
  function detail(now) {
    if (!now) return "No data yet";
    const { state, entered, absent, items } = now;
    const since = `${span(secondsSince(entered.created_at))} · since ${clock(entered.created_at)}`;
    if (state === "IN_USE") return `In use for ${since}`;
    if (state === "FREE") {
      if (entered.reason === "timeout_items_left") return `Released at ${clock(entered.created_at)}, belongings were left on it`;
      return `Free for ${since}`;
    }
    if (state === "AWAY") return `Nobody here for ${span(absent)}${items ? ", belongings on the desk" : ""}`;
    return `No signal for ${since}`;
  }

  // An away desk's clock: a ruled track from 0 to the release time, a tick at the Discord warning.
  function awayBar(now) {
    const { absent, timing, warned } = now;
    const left = timing.release - absent;
    const pct = Math.min(100, (absent / timing.release) * 100);
    return h(
      "span",
      { class: "away-bar" },
      h(
        "span",
        { class: "track", role: "img", "aria-label": `Away ${span(absent)} of ${span(timing.release)}` },
        h("span", { class: "fill", style: `transform: scaleX(${(pct / 100).toFixed(3)})` }),
        h("span", { class: "tick", style: `left: ${((timing.warn / timing.release) * 100).toFixed(1)}%` }),
      ),
      h(
        "span",
        { class: "track-labels" },
        h("span", {}, warned ? "Discord warning sent" : `Warning at ${span(timing.warn)}`),
        h("b", {}, left > 0 ? `Released in ${span(left)}` : "Releasing now"),
      ),
    );
  }

  const freeDesks = () => cfg.desks.filter((desk) => deskNow(desk.id)?.state === "FREE");

  // The room page's first line answers the question people come with: is there a free desk?
  function freeAnswer() {
    const free = freeDesks();
    if (!free.length) return "No desk is free right now.";
    return `${free.length === 1 ? "1 desk is" : `${free.length} desks are`} free: ${free.map((desk) => desk.name).join(", ")}.`;
  }

  /* ---------- views ---------- */

  function deskCell(desk) {
    const now = deskNow(desk.id);
    const info = now ? STATE[now.state] : null;
    return h(
      "a",
      { class: "desk", href: `?desk=${desk.id}`, "data-state": now ? now.state : "none", "aria-label": `${desk.name}: ${info ? info.word : "no data"}. ${detail(now)}` },
      h("span", { class: "desk-name" }, desk.name),
      h("span", { class: "desk-state" }, info ? mark(info.ink, info.word) : "—"),
      h("span", { class: "desk-detail" }, detail(now)),
      now && now.state === "AWAY" ? awayBar(now) : null,
      now && now.items && now.state === "AWAY" ? h("span", { class: "desk-bag", title: "Belongings on the desk" }) : null,
    );
  }

  // The desk rule as four ruled steps, with the timers that apply right now.
  function ruleSteps() {
    const t = demo ? TIMING.demo : TIMING.normal;
    const steps = [
      [span(t.seat), "Someone sits down", mark("pink", "In use")],
      [span(t.away), "Nobody seen: one photo is checked", ["Clear desk ", mark("green", "Free"), " · belongings ", mark("yellow", "Away")]],
      [span(t.warn), "Still away", "Discord warning"],
      [span(t.release), "Still away", ["Released ", mark("green", "Free")]],
    ];
    return h(
      "section",
      { class: "sheet", "aria-labelledby": "rule" },
      h("div", { class: "section-head" }, h("h2", { id: "rule" }, "How a desk changes"), h("span", { class: "ref" }, demo ? "demo-mode timers" : "normal timers")),
      h(
        "ol",
        { class: "steps" },
        steps.map(([time, when, result]) => h("li", {}, h("span", { class: "step-time" }, time), h("span", { class: "step-when" }, when), h("span", { class: "step-result" }, result))),
      ),
    );
  }

  // Plain words under a reading, only where a common guideline exists.
  function co2Verdict(v) {
    if (v === null || v === undefined) return null;
    if (v > (cfg.co2Warn || 1000)) return "Stuffy: air the room";
    return v > 800 ? "Getting stuffy" : "Fresh";
  }

  function lightVerdict(v) {
    if (v === null || v === undefined) return null;
    if (v < 300) return "Dim for reading";
    return v < 500 ? "OK for reading" : "Good for reading";
  }

  function roomReadings() {
    const age = room ? secondsSince(room.created_at) : Infinity;
    const silent = age > GATEWAY_SILENT_S;
    const value = (v, unit, digits = 0) => (v === null || v === undefined ? "—" : `${Number(v).toFixed(digits)}${unit}`);
    const verdict = (text) => (text ? h("dd", { class: "sub" }, text) : null);
    return h(
      "section",
      { class: "readings", "aria-labelledby": "air" },
      h(
        "div",
        { class: "section-head" },
        h("h2", { id: "air" }, "The room"),
        h("span", { class: "ref" }, room ? `updated ${span(age)} ago` : "no reading yet"),
      ),
      silent && room ? h("p", { class: "warn" }, `The gateway has been silent for ${span(age)}. Check its power and Wi-Fi.`) : null,
      h(
        "dl",
        { class: "register-grid" },
        h("div", {}, h("dt", {}, "CO₂"), h("dd", {}, value(room && room.co2_ppm, " ppm")), verdict(room && co2Verdict(room.co2_ppm))),
        h("div", {}, h("dt", {}, "Temperature"), h("dd", {}, value(room && room.temp_c, " °C", 1))),
        h("div", {}, h("dt", {}, "Humidity"), h("dd", {}, value(room && room.rh, " %", 0))),
        h("div", {}, h("dt", {}, "Light"), h("dd", {}, value(room && room.lux, " lux")), verdict(room && lightVerdict(room.lux))),
        h(
          "div",
          {},
          h("dt", {}, "Sound level"),
          h("dd", {}, room ? `${room.sound_level}` : "—"),
          h("dd", { class: "sub" }, "Relative, no unit · peak " + (room ? room.sound_peak : "—")),
        ),
      ),
    );
  }

  function roomView() {
    const counts = { FREE: 0, IN_USE: 0, AWAY: 0 };
    for (const desk of cfg.desks) {
      const now = deskNow(desk.id);
      if (now && counts[now.state] !== undefined) counts[now.state]++;
    }
    return [
      h(
        "section",
        { class: "sheet head" },
        h("h1", {}, cfg.room || "Reading room"),
        h("p", { class: "answer", "aria-live": "polite" }, freeAnswer()),
        h(
          "p",
          { class: "tally" },
          mark("green", `Free ${counts.FREE}`),
          " ",
          mark("pink", `In use ${counts.IN_USE}`),
          " ",
          mark("yellow", `Away ${counts.AWAY}`),
          demo ? h("span", { class: "stamp" }, "Demo mode") : null,
        ),
      ),
      h("section", { class: "sheet" }, h("div", { class: "desks" }, cfg.desks.map(deskCell))),
      h("div", { class: "sheet" }, roomReadings()),
      ruleSteps(),
    ];
  }

  function deskView() {
    const id = Number(params.get("desk"));
    const desk = cfg.desks.find((item) => item.id === id) || { id, name: deskName(id) };
    const now = deskNow(id);
    const info = now ? STATE[now.state] : null;
    let advice = "This desk has not reported yet.";
    if (now && now.state === "FREE") advice = "Sit down and it is yours. The sign turns to In use after about a minute.";
    if (now && now.state === "IN_USE") advice = "Someone is using this desk. Please find another one.";
    if (now && now.state === "AWAY") advice = `Its owner stepped away. If nobody comes back, the desk is released after ${span(now.timing.release)}.`;
    if (now && now.state === "OFFLINE") advice = "The desk's sensor is not reporting. Ask the library staff.";
    const others = freeDesks().filter((item) => item.id !== id);
    return h(
      "section",
      { class: "sheet desk-page", "aria-live": "polite" },
      h("p", { class: "desk-big" }, desk.name),
      h("p", { class: "desk-word" }, info ? mark(info.ink, info.word) : "No data yet"),
      h("p", { class: "lede" }, detail(now)),
      now && now.state === "AWAY" ? awayBar(now) : null,
      h("p", {}, advice),
      now && now.state !== "FREE"
        ? h(
            "p",
            { class: "free-now" },
            others.length ? ["Free now: ", others.map((item, i) => [i ? " " : "", h("a", { href: `?desk=${item.id}` }, mark("green", item.name))])] : "No other desk is free right now.",
          )
        : null,
      cfg.discordInviteUrl
        ? h(
            "p",
            { class: "actions" },
            h("a", { class: "button", href: cfg.discordInviteUrl, rel: "noopener" }, "Join the Discord channel for warnings"),
          )
        : null,
      h(
        "p",
        { class: "note" },
        "The desk's radar and distance sensor check whether someone is really there. Its camera takes one photo only when the desk has to be decided, and photos are never stored.",
      ),
      h("p", { class: "note" }, h("a", { href: "./" }, "See the whole room")),
    );
  }

  async function setDemo(on) {
    const { error } = await db.from("settings").update({ demo_mode: on }).eq("id", 1);
    if (error) {
      lastError = `Could not change demo mode: ${error.message}`;
      render();
    }
  }

  // The first time anyone sat at this desk after a release, or null (rows are newest first).
  function usedAgainAfter(row) {
    const later = seatedRows.filter((item) => item.node_id === row.node_id && new Date(item.created_at) > new Date(row.created_at));
    return later.length ? later[later.length - 1] : null;
  }

  function table(head, rows) {
    return h(
      "table",
      { class: "register" },
      h("thead", {}, h("tr", {}, head.map((cell) => h("th", { scope: "col" }, cell)))),
      h("tbody", {}, rows.map((cells) => h("tr", {}, cells.map((cell, i) => (i ? h("td", {}, cell) : h("th", { scope: "row" }, cell)))))),
    );
  }

  // Releases with belongings left, newest first. A desk nobody has used since is the one to walk to.
  function belongings() {
    const seen = new Set();
    const recent = releasedWithItems.filter((row) => secondsSince(row.created_at) < 12 * 3600 && !seen.has(row.id) && seen.add(row.id));
    const real = recent.filter((row) => !row.demo);
    const demoCount = recent.length - real.length;
    const waiting = real.filter((row) => !usedAgainAfter(row));
    const desks = [...new Set(waiting.map((row) => deskName(row.node_id)))];
    const rows = (showDemo ? recent : real).map((row) => {
      const used = usedAgainAfter(row);
      return [
        deskName(row.node_id),
        [clock(row.created_at), h("span", { class: "muted ago" }, ` · ${ago(row.created_at)}`)],
        used ? h("span", { class: "muted" }, `Used again at ${clock(used.created_at)}`) : mark("yellow", "Check the desk"),
        row.demo ? h("span", { class: "muted" }, "Demo") : "Real",
      ];
    });
    return h(
      "section",
      { class: "sheet", "aria-labelledby": "items" },
      h("div", { class: "section-head" }, h("h2", { id: "items" }, "Belongings to collect"), h("span", { class: "ref" }, "last 12 hours")),
      h("p", { class: "answer" }, desks.length ? `Check ${desks.length === 1 ? "desk" : "desks"} ${desks.join(", ")}.` : "Nothing to collect."),
      rows.length ? table(["Desk", "Released at", "Since then", "Mode"], rows) : null,
      demoCount
        ? h(
            "p",
            { class: "actions" },
            h(
              "button",
              { id: "demo-toggle", class: "button quiet", type: "button", "aria-expanded": showDemo ? "true" : "false", onclick: () => { showDemo = !showDemo; render(); } },
              showDemo ? `Hide the ${demoCount} demo-mode releases` : `Show ${demoCount} demo-mode releases`,
            ),
          )
        : null,
    );
  }

  function staffView() {
    const silent = cfg.desks.map((desk) => deskNow(desk.id)).filter((now) => now && now.state === "OFFLINE");
    return [
      h("section", { class: "sheet head" }, h("h1", {}, "Staff"), h("p", { class: "lede" }, "What needs a person: belongings to collect, desks that stopped reporting, the room's air.")),
      belongings(),
      h(
        "section",
        { class: "sheet", "aria-labelledby": "silent" },
        h("div", { class: "section-head" }, h("h2", { id: "silent" }, "Desks not reporting")),
        silent.length
          ? [
              h("p", { class: "answer" }, `Check the power adapter of ${silent.map((now) => deskName(now.id)).join(", ")}.`),
              table(["Desk", "Silent since", "For"], silent.map((now) => [deskName(now.id), clock(now.entered.created_at), span(secondsSince(now.entered.created_at))])),
            ]
          : h("p", { class: "answer" }, "Every desk is reporting."),
      ),
      h("div", { class: "sheet" }, roomReadings()),
      h(
        "section",
        { class: "sheet" },
        h("div", { class: "section-head" }, h("h2", {}, "Gateway to this screen"), h("span", { class: "ref" }, "latency metric")),
        arrivals.length
          ? h(
              "dl",
              { class: "register-grid" },
              h("div", {}, h("dt", {}, "Updates measured"), h("dd", {}, String(arrivals.length))),
              h("div", {}, h("dt", {}, "Mean"), h("dd", {}, `${(arrivals.reduce((a, b) => a + b, 0) / arrivals.length / 1000).toFixed(2)} s`)),
              h("div", {}, h("dt", {}, "Fastest"), h("dd", {}, `${(Math.min(...arrivals) / 1000).toFixed(2)} s`)),
              h("div", {}, h("dt", {}, "Slowest"), h("dd", {}, `${(Math.max(...arrivals) / 1000).toFixed(2)} s`)),
            )
          : h("p", { class: "note" }, "Keep this page open while desks change state: each live update is timed from the gateway's clock to this screen."),
        h("p", { class: "note" }, "Both clocks set themselves from the internet, so this is accurate to a few tens of milliseconds. Reloading the page starts the count again."),
      ),
      h(
        "section",
        { class: "sheet" },
        h("div", { class: "section-head" }, h("h2", {}, "Demo mode")),
        h("p", {}, "Shortens the desk rule from 1 / 2 / 20 / 30 minutes to 5 / 10 / 20 / 30 seconds, so a whole cycle fits in a short video. The gateway picks the change up within 10 seconds. Switch it while the desks are free: a desk already away longer than 30 s is released at once."),
        h(
          "p",
          { class: "actions" },
          h("button", { class: "button", type: "button", "aria-pressed": demo ? "true" : "false", onclick: () => setDemo(!demo) }, demo ? "Turn demo mode off" : "Turn demo mode on"),
          h("span", { class: "note" }, demo ? "Demo mode is ON" : "Demo mode is off"),
        ),
      ),
    ];
  }

  function qrSvg(text) {
    const qr = window.qrcode(0, "M");
    qr.addData(text);
    qr.make();
    const wrap = h("span", { class: "qr" });
    wrap.innerHTML = qr.createSvgTag({ cellSize: 4, margin: 2, scalable: true });
    return wrap;
  }

  function cardsView() {
    const base = location.href.split(/[?#]/)[0];
    if (!window.qrcode) return h("section", { class: "sheet" }, h("p", { class: "warn" }, "The QR library did not load: check the internet connection."));
    return [
      h(
        "section",
        { class: "sheet head no-print" },
        h("h1", {}, "Desk cards"),
        h(
          "p",
          { class: "lede" },
          "One card per desk. Print, cut along the rule and put each card in its desk's QR slot. The codes point at this page's address, so print them from the address the dashboard will really live at.",
        ),
        h("p", { class: "actions" }, h("button", { class: "button", type: "button", onclick: () => window.print() }, "Print the cards")),
        /^(file:|https?:\/\/(localhost|127\.|192\.168\.|10\.))/.test(base) ? h("p", { class: "warn" }, "This page is opened from your computer, so phones can't reach these codes. Host it first (build guide, the dashboard part).") : null,
      ),
      h(
        "section",
        { class: "cards" },
        cfg.desks.map((desk) =>
          h(
            "article",
            { class: "card" },
            h("p", { class: "card-name" }, desk.name),
            h("div", { class: "card-codes" },
              h("figure", {}, qrSvg(`${base}?desk=${desk.id}`), h("figcaption", {}, "Is this desk free?")),
              cfg.discordInviteUrl ? h("figure", {}, qrSvg(cfg.discordInviteUrl), h("figcaption", {}, "Discord warnings")) : null,
            ),
            h("p", { class: "card-rule" }, "In use · Away · Free. Left for 30 minutes, the desk is released."),
          ),
        ),
      ),
    ];
  }

  function render() {
    document.querySelectorAll("nav [data-view]").forEach((link) => link.toggleAttribute("aria-current", link.dataset.view === view));
    const loading = h("section", { class: "sheet head" }, h("p", { class: "loading" }, "Reading the latest desk states…"));
    const content = !loaded && view !== "cards" ? loading : view === "desk" ? deskView() : view === "staff" ? staffView() : view === "cards" ? cardsView() : roomView();
    const active = document.activeElement && app.contains(document.activeElement) ? document.activeElement : null;
    app.replaceChildren(...[].concat(content), lastError ? h("p", { class: "sheet warn" }, lastError) : "");
    // keep keyboard focus on the same control across a redraw (by id first: some labels change when pressed)
    if (active && active.id) document.getElementById(active.id)?.focus();
    else if (active) [...app.querySelectorAll("button, a")].find((el) => el.textContent === active.textContent)?.focus();
  }

  /* ---------- load, then stay live ---------- */

  async function loadDesk(id) {
    const { data, error } = await db.from("desk_events").select("*").eq("node_id", id).order("created_at", { ascending: false }).limit(40);
    if (error) throw error;
    events.set(id, data || []);
  }

  async function loadRoom() {
    const { data, error } = await db.from("room_env").select("*").order("created_at", { ascending: false }).limit(1);
    if (error) throw error;
    room = data && data[0] ? data[0] : null;
  }

  async function loadOnce() {
    try {
      await Promise.all(cfg.desks.map((desk) => loadDesk(desk.id)));
      await loadRoom();
      const settings = await db.from("settings").select("demo_mode").eq("id", 1).maybeSingle();
      if (settings.error) throw settings.error;
      demo = Boolean(settings.data && settings.data.demo_mode);
      const items = await db.from("desk_events").select("*").eq("reason", "timeout_items_left").order("created_at", { ascending: false }).limit(20);
      if (items.error) throw items.error;
      releasedWithItems = items.data || [];
      const since = new Date(Date.now() - 12 * 3600 * 1000).toISOString();
      const seated = await db.from("desk_events").select("id,node_id,created_at").eq("state", "IN_USE").gte("created_at", since).order("created_at", { ascending: false }).limit(1000);
      if (seated.error) throw seated.error;
      seatedRows = seated.data || [];
      lastError = "";
    } catch (error) {
      lastError = `Can't read the database: ${error.message || error}. Check config.js and that cloud/schema.sql was run.`;
    }
    loaded = true;
    render();
  }

  db.channel("ghost-desk")
    .on("postgres_changes", { event: "INSERT", schema: "public", table: "desk_events" }, (payload) => {
      const ms = Date.now() - new Date(payload.new.created_at).getTime();
      if (ms >= 0 && ms < 60000) arrivals.push(ms); // ignore rows that waited out an outage
      arrivals.splice(0, Math.max(0, arrivals.length - 50));
      addEvent(payload.new);
      render();
    })
    .on("postgres_changes", { event: "UPDATE", schema: "public", table: "settings" }, (payload) => {
      demo = Boolean(payload.new.demo_mode);
      render();
    })
    .subscribe((status) => {
      const live = status === "SUBSCRIBED";
      linkState.textContent = live ? "Live" : status === "CHANNEL_ERROR" || status === "TIMED_OUT" ? "Reconnecting…" : "Connecting…";
      linkState.toggleAttribute("data-live", live);
      if (live) loadOnce(); // catch up on anything missed while the link was down
    });

  render(); // the loading line, until the first read returns
  loadOnce();
  setInterval(async () => {
    try {
      await loadRoom();
    } catch {
      /* the next poll tries again */
    }
    if (view !== "cards") render();
  }, ROOM_EVERY_MS);
  // timers on screen ("away 12 min") tick every few seconds; the cards don't need it
  setInterval(() => view !== "cards" && render(), 5000);
})();
