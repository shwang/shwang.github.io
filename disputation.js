// Center each tooltip under its term, within the paragraph. Without this
// script, tooltips still open, centered under the paragraph's text column.
for (const tip of document.querySelectorAll(".tip")) {
  const box = tip.querySelector("span");
  const place = () => {
    box.removeAttribute("style");
    const width = box.offsetWidth;
    const para = tip.closest("p").getBoundingClientRect();
    const term = [...tip.getClientRects()].pop();
    const left = term.left + term.width / 2 - width / 2 - para.left;
    box.style.margin = "0";
    box.style.left = Math.max(0, Math.min(left, para.width - width)) + "px";
  };
  tip.addEventListener("pointerenter", place);
  tip.addEventListener("focus", place);
}
