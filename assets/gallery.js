// Photo gallery. Every photo appears as its illustration; the first click flips the card to reveal
// the real photo, the next click opens it large with its details. The real photo only downloads when
// a card is flipped (or about to be), so the page stays light.
// Deep links: photos.html#dandelion flips that card and scrolls to it.
(function () {
  const photos = window.PHOTOS || [];
  const grid = document.getElementById("gallery");
  const filters = document.getElementById("filters");
  const dlg = document.getElementById("lightbox");
  let shown = photos;
  let index = 0;

  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const settingsOf = (p) => exifLine(p);
  const FLIP = window.FLIP_PHOTOS === true;   // config.toml flip_photos: show illustrations that flip to the photo

  // Filters
  const cats = ["All", ...new Set(photos.map((p) => p.category))];
  filters.innerHTML = cats.map((c, i) =>
    `<button type="button" aria-pressed="${i === 0}" data-cat="${esc(c)}">${esc(c.toLowerCase())}<span class="count"> ${c === "All" ? photos.length : photos.filter((p) => p.category === c).length}</span></button>`).join("");
  filters.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    filters.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", x === b));
    shown = b.dataset.cat === "All" ? photos : photos.filter((p) => p.category === b.dataset.cat);
    render();
  });

  // Cards
  function card(p, i) {
    const r = (p.w / p.h).toFixed(4);
    const where = [p.location, settingsOf(p)].filter(Boolean).join(" · ");
    const back = `<img data-src="${p.thumb}" alt="${esc(p.title)}" width="${p.w}" height="${p.h}">` +
      `<span class="cap">${esc(p.title)}${where ? `<small>${esc(where)}</small>` : ""}</span>`;
    if (!p.art || !FLIP) {   // the photo itself (no illustration, or flip cards switched off)
      return `<button type="button" class="tile is-flipped plain" data-i="${i}" data-id="${p.id}" style="--r:${r}" aria-label="${esc(p.title)}. Open large">` +
        `<span class="face back solo">${back.replace("data-src", 'loading="lazy" src')}</span></button>`;
    }
    return `<button type="button" class="tile flip" data-i="${i}" data-id="${p.id}" style="--r:${r}" aria-label="${esc(p.title)}, illustrated. Reveal the photo">
      <span class="flip-inner">
        <span class="face front"><img src="${p.art}" alt="" width="1200" height="1600" loading="lazy"><span class="hint" aria-hidden="true">↻ reveal photo</span></span>
        <span class="face back">${back}</span>
      </span></button>`;
  }
  function render() { grid.innerHTML = shown.map(card).join(""); }

  function loadBack(tile) {
    tile.querySelectorAll("img[data-src]").forEach((img) => { img.src = img.dataset.src; img.removeAttribute("data-src"); });
  }
  function flip(tile) {
    loadBack(tile);
    tile.classList.add("is-flipped");
    const p = shown[+tile.dataset.i];
    tile.setAttribute("aria-label", `${p.title}, photo. Open large`);
  }
  grid.addEventListener("click", (e) => {
    const t = e.target.closest(".tile"); if (!t) return;
    if (!t.classList.contains("is-flipped")) flip(t);
    else open(+t.dataset.i);
  });
  // Start fetching the photo as soon as someone points at a card, so the flip shows it straight away
  grid.addEventListener("pointerenter", (e) => { const t = e.target.closest && e.target.closest(".tile"); if (t) loadBack(t); }, true);
  grid.addEventListener("focusin", (e) => { const t = e.target.closest(".tile"); if (t) loadBack(t); });

  // Viewer: always the real photo
  const $ = (s) => dlg.querySelector(s);
  function fill() {
    const p = shown[index];
    $(".lb-stage img").src = p.large;
    $(".lb-stage img").alt = p.title;
    $(".lb-info h2").textContent = p.title;
    $(".where").textContent = [p.location, fmtDate(p.date)].filter(Boolean).join(" · ");
    const rows = [
      ["camera", p.camera], ["lens", p.lens],
      ["focal", p.focal && (p.focal + (p.focal35 ? ` (${p.focal35} eq.)` : ""))],
      ["aperture", p.aperture], ["shutter", p.shutter && p.shutter + "s"], ["iso", p.iso],
    ].filter((r) => r[1]);
    $(".exif").innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join("");
    $(".lb-count").textContent = `${index + 1} / ${shown.length} · ${p.category.toLowerCase()}`;
    [index - 1, index + 1].forEach((j) => { if (shown[j]) new Image().src = shown[j].large; });
    try { history.replaceState(null, "", "#" + p.id); } catch (e) { /* hash updates are a convenience */ }
  }
  function open(i) { index = i; fill(); if (!dlg.open) { dlg.showModal(); dlg.focus(); } }
  function step(d) { index = (index + d + shown.length) % shown.length; fill(); }
  function close() { dlg.close(); }
  dlg.addEventListener("close", () => {
    // the card you were looking at stays revealed
    const t = grid.querySelector(`.tile[data-i="${index}"]`); if (t && !t.classList.contains("is-flipped")) flip(t);
    try { history.replaceState(null, "", location.pathname + location.search); } catch (e) {}
  });
  $(".lb-prev").addEventListener("click", () => step(-1));
  $(".lb-next").addEventListener("click", () => step(1));
  $(".lb-close").addEventListener("click", close);
  dlg.addEventListener("click", (e) => { if (e.target.classList.contains("lb-stage")) close(); });
  dlg.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") step(-1);
    if (e.key === "ArrowRight") step(1);
  });
  let x0 = null;
  dlg.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
  dlg.addEventListener("touchend", (e) => {
    if (x0 === null) return;
    const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 50) step(dx < 0 ? 1 : -1);
  });

  render();
  // A link like photos.html#dandelion (from the home page) opens that photo (or flips its card)
  const fromHash = () => {
    const id = location.hash.slice(1);
    const t = id && grid.querySelector(`.tile[data-id="${CSS.escape(id)}"]`);
    if (!t) return;
    t.scrollIntoView({ block: "center" });
    if (t.classList.contains("plain")) open(+t.dataset.i);   // a plain photo: open it large straight away
    else flip(t);
  };
  fromHash();
  window.addEventListener("hashchange", fromHash);
})();
