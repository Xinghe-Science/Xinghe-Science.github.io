"use strict";
// Preserve existing model deep links when the root becomes the project gateway.
const legacyHashes = new Set(["#overview", "#method", "#evaluation", "#protocol", "#in-action", "#get-started", "#agent-harness", "#main-content-model"]);
if (location.pathname.endsWith("/") || location.pathname.endsWith("/index.html")) {
  if (legacyHashes.has(location.hash)) location.replace(`model.html${location.hash}`);
}
const menu = document.querySelector(".mobile-menu");
const links = document.querySelector("#nav-links");
function closeMenu() { links.classList.remove("is-open"); menu.setAttribute("aria-expanded", "false"); menu.setAttribute("aria-label", "打开导航"); }
menu.addEventListener("click", () => { const open = menu.getAttribute("aria-expanded") !== "true"; links.classList.toggle("is-open", open); menu.setAttribute("aria-expanded", String(open)); menu.setAttribute("aria-label", open ? "关闭导航" : "打开导航"); });
links.querySelectorAll("a").forEach(a => a.addEventListener("click", closeMenu));
document.addEventListener("keydown", e => { if(e.key === "Escape") closeMenu(); });
document.addEventListener("click", e => { if(!e.target.closest(".site-nav")) closeMenu(); });
const path = location.pathname.split("/").pop() || "index.html";
links.querySelectorAll("a").forEach(a=>{if(a.getAttribute("href")===path)a.setAttribute("aria-current","page");});
const content = {
 plan:{kicker:"DIAGNOSE & PLAN",title:"从任务要求与错误反馈中形成学习计划",description:"结合任务目标与开发集错误，通过学术检索和原文阅读形成可检验假设，再规划数据、学习方法与实验预算。",items:["结合任务需求与开发集错误诊断能力缺口","规划学习目标、训练方法与预算","关联原文引文与实验选择依据"]},
 train:{kicker:"ORGANIZE & LEARN",title:"让资源与方法围绕学习目标组织",description:"连接已注册的模型、教师、数据与计算资源，执行 SFT、RL、OPD 或模型融合实验，并保存候选模型。",items:["查询并检查模型、数据与设备资源","选择已接入的训练或融合方法","保留独立模型产物与实验计划"]},
 observe:{kicker:"EXPERIENCE & OBSERVATION",title:"把实验过程积累为后续决策依据",description:"将训练轨迹、实际指标、日志与历史结果关联起来，支持回看方法效果、失败原因及资源消耗。",items:["训练曲线、推理轨迹与日志","NPU 利用率与显存采样","历史方法效果与失败记录"]},
 evaluate:{kicker:"VERIFY & INHERIT",title:"用能力验证决定是否继承候选模型",description:"在现有多轮实验中，以开发集反馈规划候选，通过回归检查决定模型继承，并将最终独立测试与决策反馈分开。",items:["比较候选与已有模型的表现","检查已有能力回归与模型谱系","独立测试不参与后续学习决策"]}
};
const tabs=[...document.querySelectorAll("[data-workflow]")];
function select(tab,focus=false){const d=content[tab.dataset.workflow];tabs.forEach(t=>{const active=t===tab;t.setAttribute("aria-selected",String(active));t.tabIndex=active?0:-1;});document.querySelector("#workflow-panel").setAttribute("aria-labelledby",tab.id);document.querySelector("#workflow-kicker").textContent=d.kicker;document.querySelector("#workflow-title").textContent=d.title;document.querySelector("#workflow-description").textContent=d.description;document.querySelector("#workflow-items").replaceChildren(...d.items.map(text=>{const li=document.createElement("li");li.textContent=text;return li;}));if(focus)tab.focus();}
tabs.forEach((t,i)=>{t.addEventListener("click",()=>select(t));t.addEventListener("keydown",e=>{let n;if(e.key==="ArrowRight")n=(i+1)%tabs.length;else if(e.key==="ArrowLeft")n=(i+tabs.length-1)%tabs.length;else if(e.key==="Home")n=0;else if(e.key==="End")n=tabs.length-1;else return;e.preventDefault();select(tabs[n],true);});});
