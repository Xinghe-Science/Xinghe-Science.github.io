"use strict";
const button = document.querySelector(".mobile-menu");
const links = document.querySelector("#nav-links");
function closeMenu() { links.classList.remove("is-open"); button.setAttribute("aria-expanded", "false"); button.setAttribute("aria-label", "Open navigation"); }
button.addEventListener("click", () => { const open = button.getAttribute("aria-expanded") !== "true"; links.classList.toggle("is-open", open); button.setAttribute("aria-expanded", String(open)); button.setAttribute("aria-label", open ? "Close navigation" : "Open navigation"); });
links.querySelectorAll("a").forEach(link => link.addEventListener("click", closeMenu));
document.addEventListener("keydown", event => { if (event.key === "Escape") closeMenu(); });
document.addEventListener("click", event => { if (!event.target.closest(".site-nav")) closeMenu(); });
