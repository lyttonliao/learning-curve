// Hide the search dialog's tag filter. Zensical builds it from `tags:` front matter (the concept
// notes have them) with no setting to turn it off, inside an open shadow root that page CSS
// cannot reach. aria-label and the panel's id suffix are the stable hooks there.
document$.subscribe(() => {
  for (const host of document.body.children) {
    const root = host.shadowRoot;
    if (!root || root.querySelector("style[data-lc]")) continue;
    const style = document.createElement("style");
    style.dataset.lc = "";
    style.textContent = 'button[aria-label="Filters"], [id$="-filters"] { display: none !important; }';
    root.append(style);
  }
});
