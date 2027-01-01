// Links to other sites open in a new tab; noopener keeps that page from reaching this one.
document$.subscribe(() => {
  for (const a of document.querySelectorAll(".md-content a[href^='http']")) {
    if (a.host === location.host) continue;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
  }
});
