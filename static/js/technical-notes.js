"use strict";
const step = document.querySelector("#update-step");
step.addEventListener("input", () => {
  document.querySelector("#step-label").textContent = `Update ${step.value}`;
  document.querySelector("#bonus-label").textContent = (0.03 * Math.min(1, Math.max(0, (Number(step.value) - 10) / 40))).toFixed(4);
});
const button = document.querySelector(".mobile-menu");
const links = document.querySelector("#nav-links");
function closeMenu() { links.classList.remove("is-open"); button.setAttribute("aria-expanded", "false"); button.setAttribute("aria-label", "Open navigation"); }
button.addEventListener("click", () => { const open = button.getAttribute("aria-expanded") !== "true"; links.classList.toggle("is-open", open); button.setAttribute("aria-expanded", String(open)); button.setAttribute("aria-label", open ? "Close navigation" : "Open navigation"); });
links.querySelectorAll("a").forEach(link => link.addEventListener("click", closeMenu));
document.addEventListener("keydown", event => { if (event.key === "Escape") closeMenu(); });
document.addEventListener("click", event => { if (!event.target.closest(".site-nav")) closeMenu(); });
