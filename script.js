// Memizer's website: the light/dark button, the footer year, and blocks
// that rise into view. The page reads fine without any of it.
(function () {
  var root = document.documentElement;

  // ── Light and dark ──────────────────────────────────────────────────
  // Dark unless the visitor chooses light; the choice is saved and applied
  // before first paint by the small script in each page's <head>.
  var toggle = document.getElementById('theme-toggle');

  function isDark() {
    return root.dataset.theme !== 'light';
  }

  // The button names the theme it switches to.
  function label() {
    toggle.textContent = isDark() ? 'Light' : 'Dark';
  }

  if (toggle) {
    toggle.addEventListener('click', function () {
      root.dataset.theme = isDark() ? 'light' : 'dark';
      try {
        localStorage.setItem('theme', root.dataset.theme);
      } catch (e) {
        // Private browsing: the choice lasts for this page only.
      }
      label();
    });
    label();
  }

  // ── Footer year ─────────────────────────────────────────────────────
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // ── Reveal ──────────────────────────────────────────────────────────
  // Each .reveal block is shown once, the first time it scrolls into view.
  var blocks = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    blocks.forEach(function (block) { block.classList.add('is-visible'); });
    return;
  }
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, { rootMargin: '0px 0px -10% 0px' });
  blocks.forEach(function (block) { observer.observe(block); });
})();
