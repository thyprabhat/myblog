// Theme toggle: dark ("mono") by default, light ("paper") on request. Remembered per browser.
(function () {
  const root = document.documentElement;
  const read = () => { try { return localStorage.getItem("theme"); } catch (e) { return null; } };
  const save = (v) => { try { localStorage.setItem("theme", v); } catch (e) {} };
  const set = (v) => {
    root.dataset.theme = v;
    document.querySelectorAll(".theme-btn").forEach((b) => {
      b.textContent = v === "light" ? "◐ dark" : "◑ paper";
      b.setAttribute("aria-label", v === "light" ? "Switch to dark mode" : "Switch to light paper mode");
    });
  };
  set(read() || "dark");
  document.addEventListener("DOMContentLoaded", () => {
    set(root.dataset.theme);
    document.querySelectorAll(".theme-btn").forEach((b) =>
      b.addEventListener("click", () => { const v = root.dataset.theme === "light" ? "dark" : "light"; save(v); set(v); }));
  });
})();

// Small helpers shared by the photo pages.
window.fmtDate = (iso) => {
  if (!iso) return "";
  const d = new Date(iso + "T12:00:00");
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
};
window.exifLine = (p) => [p.focal, p.aperture, p.shutter && p.shutter + "s", p.iso && "ISO " + p.iso]
  .filter(Boolean).join(" · ");

// Flip cards inside posts: the illustration turns over to show the real photo (loaded on first flip).
document.addEventListener("click", (e) => {
  const card = e.target.closest && e.target.closest(".flip[data-toggle]");
  if (!card) return;
  card.querySelectorAll("img[data-src]").forEach((img) => { img.src = img.dataset.src; img.removeAttribute("data-src"); });
  card.classList.toggle("is-flipped");
});
