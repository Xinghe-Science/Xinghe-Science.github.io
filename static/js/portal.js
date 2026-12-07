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
 plan: {kicker:"PLAN",title:"让目标转化为可执行方案。",description:"结合模型、数据、设备资源和文献依据，形成明确的实验计划，并在执行前检查资源和参数。",items:["查询模型、数据与 NPU 资源","选择训练方法与实验预算","保留方案与方法来源"]},
 train:{kicker:"TRAIN",title:"让训练任务独立、持续地执行。",description:"通过统一任务服务执行已规划的实验。任务记录与对话关联，关闭聊天窗口不影响后台实验。",items:["SFT、RL、OPD 与模型融合","任务排队、执行状态与停止控制","独立保存模型产物和日志"]},
 observe:{kicker:"OBSERVE",title:"让过程信息成为研究记录。",description:"在工作台中查看训练阶段、实际指标与设备采样，并回看任务的轨迹、事件和模型输出。",items:["训练曲线、梯度与学习率记录","NPU 利用率和显存采样","推理轨迹、日志和历史任务"]},
 evaluate:{kicker:"EVALUATE & ITERATE",title:"用评测反馈组织下一轮实验。",description:"根据开发集诊断规划后续候选，通过回归检查决定是否继承模型，并在最终阶段进行独立测试。",items:["前后推理样本与评测对照","记录每轮方法选择与模型谱系","区分开发反馈和最终测试"]}
};
const tabs=[...document.querySelectorAll("[data-workflow]")];
function select(tab,focus=false){const d=content[tab.dataset.workflow];tabs.forEach(t=>{const active=t===tab;t.setAttribute("aria-selected",String(active));t.tabIndex=active?0:-1;});document.querySelector("#workflow-panel").setAttribute("aria-labelledby",tab.id);document.querySelector("#workflow-kicker").textContent=d.kicker;document.querySelector("#workflow-title").textContent=d.title;document.querySelector("#workflow-description").textContent=d.description;document.querySelector("#workflow-items").replaceChildren(...d.items.map(text=>{const li=document.createElement("li");li.textContent=text;return li;}));if(focus)tab.focus();}
tabs.forEach((t,i)=>{t.addEventListener("click",()=>select(t));t.addEventListener("keydown",e=>{let n;if(e.key==="ArrowRight")n=(i+1)%tabs.length;else if(e.key==="ArrowLeft")n=(i+tabs.length-1)%tabs.length;else if(e.key==="Home")n=0;else if(e.key==="End")n=tabs.length-1;else return;e.preventDefault();select(tabs[n],true);});});
