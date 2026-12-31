// A- and A+ beside the palette toggle; the step is kept in localStorage.
const KEY = "lc-font-scale";
const STEPS = [0.9, 1, 1.15, 1.3];

function apply(i) {
  document.documentElement.style.setProperty("--lc-font-scale", STEPS[i]);
  localStorage.setItem(KEY, String(i));
}

document$.subscribe(() => {
  const saved = Number(localStorage.getItem(KEY) ?? 1);
  let i = Number.isInteger(saved) && STEPS[saved] ? saved : 1;
  apply(i);
  const palette = document.querySelector("[data-md-component=palette]");
  if (!palette || document.querySelector(".lc-font")) return;
  for (const [label, step, name] of [["A-", -1, "Smaller text"], ["A+", 1, "Larger text"]]) {
    const button = document.createElement("button");
    button.className = "md-header__button lc-font";
    button.textContent = label;
    button.title = name;
    button.setAttribute("aria-label", name);
    button.addEventListener("click", () => {
      i = Math.min(STEPS.length - 1, Math.max(0, i + step));
      apply(i);
    });
    palette.before(button);
  }
});
