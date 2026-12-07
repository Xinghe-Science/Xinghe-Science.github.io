# Xinghe-Science.github.io

The project homepage for **[USTC-AGI/Xinghe-X1-4B](https://huggingface.co/USTC-AGI/Xinghe-X1-4B)**, a 4B-class scientific model combining knowledge and interactive problem solving.

Built as a static GitHub Pages website, adapting the [Academic Project Page Template](https://github.com/eliahuhorwitz/Academic-project-page-template) and its Bulma foundation. No build step, external JavaScript, or package installation is needed to serve the page.

## Local preview

```bash
python3 -m http.server 4173 --bind 127.0.0.1
```

Open [the local preview](http://127.0.0.1:4173/).

## Contents

- `index.html`: 科言星河总入口，分别进入模型与平台主页。
- `model.html`: existing model introduction, method, results, recorded example, and setup instructions.
- `platform.html`: platform introduction, documented capabilities, and interactive workflow overview.
- `static/css/portal.css` and `static/js/portal.js`: gateway/platform layout, navigation, and workflow tabs.
- `static/css/site.css`: responsive Xinghe styling.
- `static/css/vendor/bulma.min.css`: locally hosted template framework.
- `static/js/site.js`: benchmark selection, trajectory replay, command tabs, copy buttons, and mobile navigation.
- `data/evaluation.json`: public evaluation snapshot, settings, source revisions, and weight hashes.
- `data/scienceworld-trace.json`: an actual saved test trajectory used by the replay.
- `static/images/`: original Xinghe favicon and social preview assets.

## Evaluation conventions

The primary comparison contains seven models. Archived Xinghe, Spark, and MiniCPM results use **all 1,819 ScienceWorld easy test episodes** and the project's **405-question SciKnowEval L3 holdout**, with one sample per question. DeepSeek, GPT, Claude, and Qwen figures are additional comparison scores supplied by the Xinghe team; per-model decoding and SciKnowEval question-count metadata are not included in the current snapshot. The page and JSON label that provenance explicitly. The development ablation is separately labeled: 1,796 World dev episodes and 404 SciKnowEval questions with 16 samples each.

The ScienceWorld action loop and termination logic are shared; Xinghe uses its archived canonical Qwen-prefix adapter, while Spark and MiniCPM use their native chat templates. The page discloses this distinction. SciKnowEval scores use strict A–D extraction, including missing or invalid answers as errors. Format-failure counts are displayed alongside the results.

The published Xinghe checkpoint's five safetensor shard SHA256 hashes were verified against the archived, evaluated checkpoint. The site does not claim a general leaderboard ranking or statistical significance from these single-run results.

To update results, edit both `data/evaluation.json` and the matching table / default chart in `index.html`. The interactive chart reads its values from that accessible HTML table. The real trajectory JSON and its replay in `static/js/site.js` should also stay in sync.

## GitHub Pages

Serve the `main` branch from `/ (root)` in the repository's Pages settings. `.nojekyll` keeps the site buildless. The intended public URL is [xinghe-science.github.io](https://xinghe-science.github.io/).

## Attribution and licensing

The website adaptation uses **CC BY-SA 4.0**. Bulma retains its MIT license. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Model weights and third-party models have their own terms; the website license does not license those weights.

## Technical notes

[Technical notes](https://xinghe-science.github.io/technical-notes.html) describe the two training routes, CGE-GRPO (Correctness-Gated Efficiency GRPO) objective, response-length study, and development-set fusion comparisons. Archived metrics and provenance are in `data/training-experiments.json`. These studies use different evaluation protocols from the final model comparison.

Model positioning: an edge-oriented scientific foundation model, with Xinghe post-training performed entirely on Huawei Ascend accelerators. The specialist routes are Reasoning RL (SciKnowEval) and Agentic RL (ScienceWorld). Model openness and API evaluation access are reported separately.

CGE-GRPO names the existing correctness-gated, group-relative efficiency estimator: keep the verifier reward and GRPO normalization, then add a capped length-rank bonus only to correct responses, without renormalizing. The technical notes include baseline equations, the bounded bonus, and a worked example.

The CGE-GRPO method section uses symbolic hyperparameters and numbered equations for conditional rank estimation, decoupled advantage shaping, and the token-level policy objective. It includes structural properties, normalization analysis, and algorithm pseudocode; instantiated settings remain in the reproducibility snapshot.

Training-trend figures are explicitly schematic: curves and their fluctuations are hand-shaped polylines, and only marked checkpoint values use archived metrics. They do not encode matched update counts or compute. Regenerate the responsive SVGs with `python scripts/render_training_trends.py` (requires Matplotlib).

The fusion study includes archived multi-teacher OPD controls: base initialization, linear-fusion initialization with the same short update budget, and an independent longer-budget run. Homepage rows show the initialization controls; the technical notes and snapshot include all three. These are full development-set evaluations, distinct from the final headline test protocol.

The Agent Harness section describes parameterized ScienceWorld action templates with separately presented visible objects, Harness-level output validation followed by simulator parsing and executability checks, and active observation with context-bounded action–feedback history. The wiring example is illustrative rather than a recorded successful action.

Platform page content is based on the AI4AI project README and workbench, literature, and improvement documentation. No private server address or application credentials are published. The gateway preserves existing model section links by redirecting recognized legacy hashes to `model.html`.

The gateway and platform homepage embed the supplied `xinghe-pre.mp4` demonstration using native HTML5 video controls. The video is self-hosted in `static/videos/`, uses metadata preloading, supports inline/fullscreen playback, and does not autoplay. Its poster is a frame captured from the supplied video.

The platform narrative is organized around context-driven autonomous learning: task, capability, resource and experience contexts; diagnosis, planning, learning organization and verification. The scientific-reasoning scenario and AI-for-AI/AI-for-Science comparison are research framing, distinguished from currently implemented platform capabilities.

Training-resource specifications are documented on the model homepage and in `data/training-resources.json`: one node, eight Ascend 910 devices on four dual-chip boards, 64 GiB HBM per device (512 GiB aggregate). Capacity and topology are cross-checked against the device inventory and archived training report; no unverified accelerator sub-SKU or theoretical throughput is asserted.

## Model-page languages

`model.html` is the English source page; `model-zh.html` is its static Chinese counterpart. Both expose a persistent language switch that preserves the current section. Chinese gateway/platform links default to the Chinese model page.

Update `data/model-zh.json` and run `python scripts/build_model_zh.py` after editing the English page. The generator retains shared model metrics, mathematical notation and commands, produces localized plot assets, and builds the Chinese interaction dictionary. Archived simulator observations stay in their original English; detailed technical notes are linked as English documentation.

The model comparison now includes Gemma-3-4B-it and Phi-4-mini-instruct. Their SciKnowEval results are team-reported 405-question evaluations; their World results have been updated to team-reported measurements of 2.53% and 1.74%, replacing the earlier projections. Per-run World episode counts were not supplied. The supplemental GPQA-Diamond disclosure has been removed from the model homepage. The hero scatter includes all nine models with the updated measurements.

The platform Ascend infrastructure section summarizes verified Science Posttrain engineering: Qwen/veRL/vLLM compatibility, FSDP2/Ray/HCCL launch configuration, online rollout resources, complete checkpoint restoration/export, isolated inference ports, failed-shard continuation, and protocol/hash-based provenance. It does not equate these multi-NPU research recipes with every currently integrated platform executor.

The Ascend infrastructure presentation is grounded in Science Posttrain, particularly its stage report, ScienceWorld full-state resume record, OPD throughput evaluation plan, second-stage merge evaluation continuation, and World recovery notes. No platform task service or SQLite implementation detail is used as a substitute for this training-infrastructure evidence.
