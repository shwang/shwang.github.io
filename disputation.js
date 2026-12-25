// Fit each tooltip to its text and center it under its term, within the
// paragraph. Without this script, tooltips still open at a fixed width.
for (const tip of document.querySelectorAll(".tip")) {
  const box = tip.querySelector("span");
  const fit = () => {
    box.removeAttribute("style");
    const text = document.createRange();
    text.selectNodeContents(box);
    box.style.width = Math.ceil(text.getBoundingClientRect().width) + 1 + "px";
    const para = tip.closest("p").getBoundingClientRect();
    const term = [...tip.getClientRects()].pop();
    const left = term.left + term.width / 2 - box.offsetWidth / 2 - para.left;
    const max = para.width - box.offsetWidth;
    box.style.margin = "0";
    box.style.left = Math.max(0, Math.min(left, max)) + "px";
  };
  tip.addEventListener("pointerenter", fit);
  tip.addEventListener("focus", fit);
}
