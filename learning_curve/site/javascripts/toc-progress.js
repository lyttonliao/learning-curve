// Fill the table of contents' left rule as the page scrolls.
function update() {
  // The first .md-nav--secondary is the hidden copy inside the mobile drawer.
  const list = document.querySelector(".md-sidebar--secondary .md-nav--secondary > .md-nav__list");
  if (!list) return;
  const max = document.documentElement.scrollHeight - innerHeight;
  list.style.setProperty("--lc-progress", max > 0 ? Math.min(1, scrollY / max) : 1);
}

addEventListener("scroll", update, { passive: true });
addEventListener("resize", update);
document$.subscribe(update);
