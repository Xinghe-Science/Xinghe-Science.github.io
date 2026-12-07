"use strict";
const isChinese = document.documentElement.lang.startsWith("zh");
const translate = text => window.MODEL_I18N?.[text] ?? text;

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
    measure: "Task success rate (%)", split: "Full test & marked projections · see source notes",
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
    const content = Object.fromEntries(Object.entries(metricContent[metric]).map(([key,value]) => [key, translate(value)]));
    document.querySelectorAll(".metric-tab").forEach(tab => {
      const selected = tab === button;
      tab.classList.toggle("is-active", selected);
      tab.setAttribute("aria-pressed", String(selected));
    });
    chart.querySelectorAll(".bar-row").forEach((bar, index) => {
      const value = Number(resultRows[index].dataset[metric]);
      bar.querySelector(".bar-heading strong").textContent = `${metric === "world" && resultRows[index].dataset.worldEstimated === "true" ? "≈" : ""}${value.toFixed(2)}%${metric === "world" && resultRows[index].dataset.worldEstimated === "true" ? (isChinese ? " · 估算" : " · est.") : ""}`;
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
  document.querySelector("#trace-position").textContent = isChinese ? `第 ${index + 1} 步 / 共 ${trajectory.length} 步` : `Step ${index + 1} of ${trajectory.length}`;
  document.querySelector("#trace-next").textContent = translate(index === trajectory.length - 1 ? "Replay from start" : "Next action");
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
  document.querySelector("#code-note").textContent = translate(commands[button.dataset.code].note);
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
    button.textContent = translate("Copied");
    document.querySelector("#copy-announcement").textContent = translate("Copied to clipboard.");
  } catch {
    button.textContent = translate("Select code");
    const target = button.id === "copy-citation" ? document.querySelector("#citation-code") : document.querySelector("#setup-code");
    const range = document.createRange();
    range.selectNodeContents(target);
    const selection = window.getSelection();
    selection.removeAllRanges();
    selection.addRange(range);
    document.querySelector("#copy-announcement").textContent = translate("Code selected. Use your device’s copy command.");
  }
  window.setTimeout(() => { button.textContent = translate(resetLabel); }, 2000);
}
document.querySelector("#copy-code").addEventListener("click", event => copyText(document.querySelector("#setup-code").textContent, event.currentTarget, "Copy"));
document.querySelector("#copy-citation").addEventListener("click", event => copyText(document.querySelector("#citation-code").textContent, event.currentTarget, "Copy BibTeX"));

const menuButton = document.querySelector(".mobile-menu");
const navLinks = document.querySelector("#nav-links");
function closeMenu() {
  navLinks.classList.remove("is-open");
  menuButton.setAttribute("aria-expanded", "false");
  menuButton.setAttribute("aria-label", translate("Open navigation"));
}
menuButton.addEventListener("click", () => {
  const expanded = menuButton.getAttribute("aria-expanded") !== "true";
  navLinks.classList.toggle("is-open", expanded);
  menuButton.setAttribute("aria-expanded", String(expanded));
  menuButton.setAttribute("aria-label", translate(expanded ? "Close navigation" : "Open navigation"));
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

// Preserve the current section when switching the model-page language.
document.querySelectorAll(".language-switch a").forEach(link => link.addEventListener("click", () => { link.href = link.getAttribute("href").split("#")[0] + location.hash; }));
