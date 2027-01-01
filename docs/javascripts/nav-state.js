// The side nav should look the same after a link click: same open chapters, same scroll
// position. Each page load renders it fresh with only its own chapter open, so this script
// restores the previous page's state. Toggle ids (__nav_N) follow nav order, the same on
// every page of one build.
// A block, so these names stay out of the page's global scope (`open` would hide window.open).
{
  const OPEN_KEY = "lc-nav-open";
  const SCROLL_KEY = "lc-nav-scroll";
  const sidebar = document.querySelector(".md-sidebar--primary");
  const scrollwrap = sidebar?.querySelector(".md-sidebar__scrollwrap");
  const open = new Set(JSON.parse(sessionStorage.getItem(OPEN_KEY) ?? "[]"));
  const save = () => sessionStorage.setItem(OPEN_KEY, JSON.stringify([...open]));

  for (const toggle of sidebar?.querySelectorAll("input.md-nav__toggle") ?? []) {
    if (open.has(toggle.id)) toggle.checked = true;
    if (toggle.checked) open.add(toggle.id);
    toggle.addEventListener("change", () => {
      toggle.checked ? open.add(toggle.id) : open.delete(toggle.id);
      save();
    });
  }
  save();

  const top = sessionStorage.getItem(SCROLL_KEY);
  if (scrollwrap && top !== null) {
    // theme.css caps the sidebar's height, so it can scroll before the first paint.
    scrollwrap.scrollTop = Number(top);
    // One frame after mount the theme sizes the sidebar, then centers the current link with
    // one scrollwrap.scrollTo call. Put the saved position there instead, unless the current
    // link would be out of view (e.g. came from search).
    scrollwrap.scrollTo = (...args) => {
      delete scrollwrap.scrollTo;
      scrollwrap.scrollTop = Number(top);
      const link = sidebar.querySelector(".md-nav__link--active[href]")?.getBoundingClientRect();
      const view = scrollwrap.getBoundingClientRect();
      if (link && (link.top < view.top || link.bottom > view.bottom)) scrollwrap.scrollTo(...args);
    };
  }
  addEventListener("pagehide", () => {
    if (scrollwrap) sessionStorage.setItem(SCROLL_KEY, String(scrollwrap.scrollTop));
  });
  // Animations stay off (theme.css) until the restored state has been painted.
  requestAnimationFrame(() => requestAnimationFrame(() => sidebar?.classList.add("lc-ready")));
}
