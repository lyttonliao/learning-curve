// Show the previous/next links (navigation.footer) at the bottom of the text column,
// in place of the theme's full-width footer row.
document$.subscribe(() => {
  const links = document.querySelector(".md-footer__inner");
  const content = document.querySelector(".md-content__inner");
  if (!links || !content || content.querySelector(".lc-page-links")) return;
  const copy = links.cloneNode(true);
  copy.classList.add("lc-page-links");
  copy.setAttribute("aria-label", "Previous and next page");
  content.append(copy);
  links.hidden = true;
});
