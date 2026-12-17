/* jjulio's page, live: the catalog (so the avatar and "latest" follow the newest release
   without anyone editing the site), the visitor counter and the guestbook, all from the Worker
   (worker/src/music.js). Anything that fails leaves the page as the site built it. Everything
   from outside is written with textContent, never as HTML. */
(() => {
  /* ---------------- the next song ---------------- */
  // Stores release at midnight where the listener is, so the countdown runs to the visitor's own
  // midnight. The page was built on a UTC clock, so this sets the box both ways, not just forward.
  const drop = document.getElementById("drop");
  if (drop) {
    const [y, mo, d] = drop.dataset.date.split("-").map(Number);
    const at = new Date(y, mo - 1, d).getTime(), end = new Date(y, mo - 1, d + 7).getTime();
    const label = document.getElementById("drop-label"), count = document.getElementById("drop-count"), go = document.getElementById("drop-go");
    const pad = (n) => String(n).padStart(2, "0");
    let timer = 0;
    const tick = () => {
      const now = Date.now();
      if (now >= end) { drop.hidden = true; clearInterval(timer); return; }
      if (now >= at) { label.textContent = "out now"; go.textContent = "listen now"; count.hidden = true; clearInterval(timer); return; }
      label.textContent = drop.dataset.soon; go.textContent = "pre-save on spotify";
      const s = Math.floor((at - now) / 1000), days = Math.floor(s / 86400);
      count.textContent = (days ? days + "d " : "") + pad(Math.floor(s / 3600) % 24) + ":" + pad(Math.floor(s / 60) % 60) + ":" + pad(s % 60);
      count.hidden = false;
    };
    tick();
    if (!drop.hidden && Date.now() < at) timer = setInterval(tick, 1000);
  }

  const main = document.querySelector("main[data-worker]");
  const base = main && main.dataset.worker ? main.dataset.worker.replace(/\/+$/, "") + "/music" : null;
  if (!base) return;
  const $ = (id) => document.getElementById(id);
  const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; };
  // Release dates are calendar dates (Spotify gives midnight UTC), so they are shown in UTC, or
  // a US visitor would see every release a day early.
  const day = (iso) => new Date(iso).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" }).toLowerCase();
  const get = (path, init) => fetch(base + path, init).then(async (r) => { const d = await r.json().catch(() => ({})); if (!r.ok) throw Object.assign(new Error(d.error || "failed"), { status: r.status }); return d; });

  /* ---------------- the catalog ---------------- */
  const STORES = [["spotify", "spotify"], ["apple", "apple music"], ["youtube", "youtube music"], ["deezer", "deezer"], ["amazon", "amazon music"], ["tidal", "tidal"]];
  // Spotify first, then Apple Music, then Deezer: the link a release goes to, the word under it, and the player.
  const link = (r) => r.links.spotify || r.links.apple || r.links.deezer;
  const where = (r) => (r.links.spotify ? "spotify" : r.links.apple ? "apple music" : "deezer");
  // A song only on Deezer so far keeps whatever player the page was built with.
  const player = (r) => r.links.spotify
    ? { cls: "player sp", src: "https://open.spotify.com/embed/track/" + r.links.spotify.split("/").pop() + "?theme=0" }
    : r.links.apple ? { cls: "player am", src: r.links.apple.replace("https://music.apple.com/", "https://embed.music.apple.com/") } : null;

  function card(r) {
    const li = el("li"), a = el("a", "rel");
    a.href = link(r);
    const img = el("img"); img.src = r.cover || ""; img.alt = "Cover of " + r.title; img.width = 300; img.height = 300; img.loading = "lazy"; img.decoding = "async";
    const title = el("span", "rel-title", r.title);
    if (r.explicit) { title.append(" "); const e = el("span", "e", "e"); e.title = "Explicit"; title.append(e); }
    const meta = [new Date(r.date).getUTCFullYear(), where(r), r.cut, r.credit].filter(Boolean).join(" · ");
    a.append(img, title, el("span", "rel-meta", meta));
    li.append(a);
    if (r.versions && r.versions.length) {
      const v = el("span", "rel-versions");
      r.versions.forEach((x, i) => { if (i) v.append(" · "); const l = el("a", null, x.name); l.href = x.url; v.append(l); });
      li.append(v);
    }
    return li;
  }

  // "no-cache": a browser may still hold an answer from before a rename (the old artist's songs), so
  // it asks the Worker each time; the Worker keeps its own copy, so that costs nothing upstream.
  get("", { cache: "no-cache" }).then((d) => {
    // Only this artist's songs, ever: an answer for anyone else (an old name) changes nothing.
    if (String(d.artist || "").toLowerCase() !== String(main.dataset.artist || "").toLowerCase()) return;
    const rs = (d.releases || []).filter((r) => r.links && link(r));
    if (!rs.length) return;
    const n = rs[0];
    if (n.cover) { $("avatar").src = n.cover; $("avatar").alt = "Cover of " + n.title + ", the newest release"; }
    $("avatar-title").textContent = n.title;
    $("fact-count").textContent = rs.length;
    $("fact-last").textContent = day(n.date);
    $("latest-title").textContent = n.title;
    $("latest-meta").textContent = [day(n.date), n.cut, n.credit].filter(Boolean).join(" · ");
    const p = $("latest-player"), pl = player(n);
    if (pl && p.src !== pl.src) { p.className = pl.cls; p.src = pl.src; p.title = n.title; }
    $("music-count").textContent = rs.length;
    // "listen on": the stores the Worker found, added to the built row's (YouTube, Amazon and Tidal are
    // only in the data file), or in its place when the Worker's newest song is a newer one.
    const row = $("listen");
    if (row) {
      const same = row.dataset.for === n.title;
      if (!same) row.querySelectorAll("a").forEach((a) => a.remove());
      row.dataset.for = n.title;
      for (const p of STORES) {
        const url = n.links[p[0]];
        if (!url || row.querySelector(`a[data-p="${p[0]}"]`)) continue;
        const a = el("a", null, p[1]); a.href = url; a.dataset.p = p[0];
        const after = STORES.slice(STORES.indexOf(p) + 1).map((q) => row.querySelector(`a[data-p="${q[0]}"]`)).find(Boolean);
        row.insertBefore(a, after || null); row.insertBefore(document.createTextNode(" "), a);
      }
    }
    $("grid").replaceChildren(...rs.map(card));
  }).catch(() => {});

  /* ---------------- the counter ---------------- */
  // One count per visit, not per reload: the tab remembers that it already counted.
  let counted = false;
  try { counted = sessionStorage.getItem("yk-counted") === "1"; } catch (_) {}
  const origin = { headers: { "Content-Type": "application/json" } };
  get("/visits", counted ? undefined : { method: "POST", ...origin }).then((d) => {
    try { sessionStorage.setItem("yk-counted", "1"); } catch (_) {}
    const digits = String(Math.max(0, d.count | 0)).padStart(6, "0");
    $("odometer").replaceChildren(...[...digits].map((c) => el("span", null, c)));
    $("odometer").setAttribute("aria-label", d.count + " visitors");
    $("counter").hidden = false;
  }).catch(() => {});

  /* ---------------- the guestbook ---------------- */
  const list = $("gb-entries"), form = $("sign"), status = $("gb-status"), msg = $("gb-message"), left = $("gb-left");
  function entry(e) {
    const li = el("li"), who = el("div", "who");
    const t = el("time", null, day(e.at.replace(" ", "T") + "Z")); t.dateTime = e.at.replace(" ", "T") + "Z";
    who.append(el("b", null, e.name), t);
    li.append(who, el("p", null, e.message));
    return li;
  }
  function show(entries) {
    list.replaceChildren(...(entries.length ? entries.map(entry) : [el("li", "empty", "no messages yet. be the first")]));
    $("gb-count").textContent = entries.length ? entries.length : "";
  }
  let entries = [];
  get("/guestbook").then((d) => { entries = d.entries || []; show(entries); $("guestbook").hidden = false; }).catch(() => {});

  msg.addEventListener("input", () => { left.textContent = 280 - msg.value.length; });
  form.addEventListener("submit", (ev) => {
    ev.preventDefault();
    const btn = form.querySelector("button");
    btn.disabled = true; status.className = "status"; status.textContent = "checking…";
    get("/guestbook", { method: "POST", ...origin, body: JSON.stringify({ name: $("gb-name").value, message: msg.value, website: $("gb-website").value }) })
      .then((d) => {
        entries = [d.entry, ...entries]; show(entries);
        msg.value = ""; left.textContent = "280"; status.textContent = "signed ✦";
      })
      .catch((e) => { status.className = "status bad"; status.textContent = e.message && e.message !== "failed" ? e.message : "couldn't sign right now"; })
      .finally(() => { btn.disabled = false; });
  });
})();
