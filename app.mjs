import { summarize } from "./model.mjs";
const form = document.querySelector("form");
const result = document.querySelector("output");
function update(event) {
  event?.preventDefault();
  try {
    const a = form.elements.first.valueAsNumber;
    const b = form.elements.second.valueAsNumber;
    const s = summarize(a,b);
    const pct = x => (100*x).toFixed(1) + "%";
    result.textContent = pct(s.rate) + " made · " + s.pointsPerShot.toFixed(2) +
      " points per shot · 95% Wilson interval " + pct(s.low) + " to " + pct(s.high) +
      ". Difference from the 50% reference: " + (100*s.rate-50).toFixed(1) + " percentage points.";
  } catch (error) {
    result.textContent = error.message;
  }
}
form.addEventListener("submit", update);
update();
