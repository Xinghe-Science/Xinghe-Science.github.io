"use strict";

// Benchmark values are read from the accessible summary table, so the chart
// and table share one source of truth even when JavaScript is unavailable.
const resultRows = [...document.querySelectorAll(".results-table tr[data-model]")];
const chart = document.querySelector("#bar-chart");
function markHighestScore(metric) {
  const highest = Math.max(...resultRows.map(row => Number(row.dataset[metric])));
  chart.querySelectorAll(".bar-row").forEach((bar, index) => {
    bar.classList.toggle("is-best", Number(resultRows[index].dataset[metric]) === highest);
  });
}
markHighestScore("world");
const metricContent = {
  world: {
    measure: "Task success rate (%)", split: "1,819 test episodes · see source notes",
    heading: "Turning instructions<br>into completed tasks.",
    description: "ScienceWorld measures goal-directed interaction in a text-based science environment. Success requires an environment score of 100.",
    value: "1,306", valueLabel: "successful Xinghe episodes", count: "30", countLabel: "ScienceWorld task types"
  },
  ske: {
    measure: "Answer accuracy (%)", split: "Reported comparison · see source notes",
    heading: "Scientific knowledge,<br>one question at a time.",
    description: "SciKnowEval covers scientific question answering. Xinghe’s archived result uses a 405-question L3 holdout with strict answer extraction; source-specific settings are documented below.",
    value: "305", valueLabel: "correct Xinghe answers", count: "4", countLabel: "scientific subject areas"
  }
};

document.querySelectorAll(".metric-tab").forEach(button => {
  button.addEventListener("click", () => {
    const metric = button.dataset.metric;
    const content = metricContent[metric];
    document.querySelectorAll(".metric-tab").forEach(tab => {
      const selected = tab === button;
      tab.classList.toggle("is-active", selected);
      tab.setAttribute("aria-pressed", String(selected));
    });
    chart.querySelectorAll(".bar-row").forEach((bar, index) => {
      const value = Number(resultRows[index].dataset[metric]);
      bar.querySelector(".bar-heading strong").textContent = `${value.toFixed(2)}%`;
      bar.querySelector(".bar-fill").style.setProperty("--value", `${value}%`);
    });
    markHighestScore(metric);
    document.querySelector("#chart-measure").textContent = content.measure;
    document.querySelector("#chart-split").textContent = content.split;
    document.querySelector("#metric-heading").innerHTML = content.heading;
    document.querySelector("#metric-description").textContent = content.description;
    document.querySelector("#metric-successes").textContent = content.value;
    document.querySelector("#metric-success-label").textContent = content.valueLabel;
    document.querySelector("#metric-count").textContent = content.count;
    document.querySelector("#metric-count-label").textContent = content.countLabel;
  });
});

const trajectory = [
  { response: "You move to the kitchen.", score: 6 },
  { response: "You focus on the thermometer.", score: 39 },
  { response: "You focus on the tin.", score: 73 },
  { response: "You focus on the orange box.", score: 100 }
];
let currentStep = 0;
function showStep(index) {
  currentStep = index;
  document.querySelectorAll(".trace-step").forEach((button, i) => {
    button.classList.toggle("is-current", i === index);
    button.setAttribute("aria-pressed", String(i === index));
  });
  document.querySelector("#trace-response").textContent = trajectory[index].response;
  const score = document.querySelector("#trace-score");
  score.replaceChildren(document.createTextNode(`${trajectory[index].score} `));
  const denominator = document.createElement("small");
  denominator.textContent = "/ 100";
  score.append(denominator);
  document.querySelector("#trace-score-bar").style.width = `${trajectory[index].score}%`;
  document.querySelector("#trace-position").textContent = `Step ${index + 1} of ${trajectory.length}`;
  document.querySelector("#trace-next").textContent = index === trajectory.length - 1 ? "Replay from start" : "Next action";
}
document.querySelectorAll(".trace-step").forEach(button => button.addEventListener("click", () => showStep(Number(button.dataset.step))));
document.querySelector("#trace-next").addEventListener("click", () => showStep((currentStep + 1) % trajectory.length));

const commands = {
  download: {
    code: "# Install the Hugging Face CLI\npython -m pip install -U huggingface_hub\n\n# Download the full checkpoint\nhf download USTC-AGI/Xinghe-X1-4B \\\n  --local-dir ./Xinghe-X1-4B",
    note: "The checkpoint includes model weights, tokenizer, configuration, and chat template."
  },
  serve: {
    code: "# Use a vLLM release with Qwen3.5 support\nvllm serve USTC-AGI/Xinghe-X1-4B \\\n  --served-model-name xinghe-x1-4b \\\n  --dtype bfloat16 \\\n  --max-model-len 16384",
    note: "Serving requires compatible accelerator hardware and a Qwen3.5-capable vLLM installation. Hardware setup is runtime-specific."
  },
  request: {
    code: "curl http://localhost:8000/v1/chat/completions \\\n  -H 'Content-Type: application/json' \\\n  -d '{\n    \"model\": \"xinghe-x1-4b\",\n    \"messages\": [{\"role\": \"user\",\n      \"content\": \"Why does ice float on water?\"}],\n    \"max_tokens\": 1024,\n    \"chat_template_kwargs\": {\"enable_thinking\": false}\n  }'",
    note: "Start the local server with the Serve command first. This example sends a text-only request with thinking disabled."
  }
};
document.querySelectorAll(".code-tab").forEach(button => button.addEventListener("click", () => {
  document.querySelectorAll(".code-tab").forEach(tab => {
    const selected = tab === button;
    tab.classList.toggle("is-active", selected);
    tab.setAttribute("aria-pressed", String(selected));
  });
  document.querySelector("#setup-code").textContent = commands[button.dataset.code].code;
  document.querySelector("#code-note").textContent = commands[button.dataset.code].note;
}));

async function copyText(text, button, resetLabel) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
    } else {
      const field = document.createElement("textarea");
      field.value = text;
      field.style.position = "fixed";
      field.style.opacity = "0";
      document.body.append(field);
      field.select();
      const copied = document.execCommand("copy");
      field.remove();
      if (!copied) throw new Error("Clipboard is unavailable");
    }
    button.textContent = "Copied";
    document.querySelector("#copy-announcement").textContent = "Copied to clipboard.";
  } catch {
    button.textContent = "Select code";
    const target = button.id === "copy-citation" ? document.querySelector("#citation-code") : document.querySelector("#setup-code");
    const range = document.createRange();
    range.selectNodeContents(target);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    document.querySelector("#copy-announcement").textContent = "Code selected. Use your device’s copy command.";
  }
  window.setTimeout(() => { button.textContent = resetLabel; }, 2000);
}
document.querySelector("#copy-code").addEventListener("click", event => copyText(document.querySelector("#setup-code").textContent, event.currentTarget, "Copy"));
document.querySelector("#copy-citation").addEventListener("click", event => copyText(document.querySelector("#citation-code").textContent, event.currentTarget, "Copy BibTeX"));

const menuButton = document.querySelector(".mobile-menu");
const navLinks = document.querySelector("#nav-links");
function closeMenu() {
  navLinks.classList.remove("is-open");
  menuButton.setAttribute("aria-expanded", "false");
  menuButton.setAttribute("aria-label", "Open navigation");
}
menuButton.addEventListener("click", () => {
  const expanded = menuButton.getAttribute("aria-expanded") !== "true";
  navLinks.classList.toggle("is-open", expanded);
  menuButton.setAttribute("aria-expanded", String(expanded));
  menuButton.setAttribute("aria-label", expanded ? "Close navigation" : "Open navigation");
});
navLinks.querySelectorAll("a").forEach(link => link.addEventListener("click", closeMenu));
document.addEventListener("keydown", event => { if (event.key === "Escape") closeMenu(); });
document.addEventListener("click", event => { if (!event.target.closest(".site-nav")) closeMenu(); });

// Opening a deep link to the protocol also opens its native disclosure.
function revealHashTarget() {
  if (!window.location.hash) return;
  const target = document.getElementById(window.location.hash.slice(1));
  if (target instanceof HTMLDetailsElement) target.open = true;
}
window.addEventListener("hashchange", revealHashTarget);
revealHashTarget();

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      navLinks.querySelectorAll('a[href^="#"]').forEach(link => {
        if (link.hash === `#${entry.target.id}`) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      });
    });
  }, { rootMargin: "-15% 0px -55% 0px" });
  document.querySelectorAll("main > section[id]").forEach(section => observer.observe(section));
}

// Connections follow the real card positions as text and viewport widths change.
const methodFigure = document.querySelector(".method-figure");
const connectionSvg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
connectionSvg.classList.add("method-connections");
connectionSvg.setAttribute("aria-hidden", "true");
methodFigure.prepend(connectionSvg);
methodFigure.classList.add("has-connectors");
function drawConnections() {
  const figure = methodFigure.getBoundingClientRect();
  if (window.innerWidth <= 820) { connectionSvg.replaceChildren(); return; }
  connectionSvg.setAttribute("viewBox", `0 0 ${figure.width} ${figure.height}`);
  const box = selector => {
    const rect = methodFigure.querySelector(selector).getBoundingClientRect();
    return { left: rect.left - figure.left, right: rect.right - figure.left,
      top: rect.top - figure.top, bottom: rect.bottom - figure.top,
      x: (rect.left + rect.right) / 2 - figure.left, y: (rect.top + rect.bottom) / 2 - figure.top };
  };
  const base = box(".pipeline-base"), knowledge = box(".knowledge-node"), action = box(".action-node");
  const first = box(".merge-node"), mixed = box(".mixed-node"), output = box(".output-node");
  const specialistRail = knowledge.left - 12;
  const junction = (knowledge.right + first.left) / 2;
  const joinY = Math.max(knowledge.bottom, action.bottom, first.bottom, mixed.bottom) + 15;
  const paths = [
    `M ${knowledge.x} ${base.bottom} V ${knowledge.top - 12} H ${specialistRail} V ${action.y} H ${action.left}`,
    `M ${specialistRail} ${knowledge.y} H ${knowledge.left}`,
    `M ${mixed.x} ${base.bottom} V ${mixed.top}`,
    `M ${knowledge.right} ${knowledge.y} H ${junction} V ${first.y} H ${first.left}`,
    `M ${action.right} ${action.y} H ${junction} V ${first.y} H ${first.left}`,
    `M ${first.x} ${first.bottom} V ${joinY} H ${output.x} V ${output.top}`,
    `M ${mixed.x} ${mixed.bottom} V ${joinY} H ${output.x}`
  ];
  connectionSvg.replaceChildren(...paths.map(data => {
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", data);
    return path;
  }));
}
if ("ResizeObserver" in window) new ResizeObserver(drawConnections).observe(methodFigure);
else window.addEventListener("resize", drawConnections);
drawConnections();
