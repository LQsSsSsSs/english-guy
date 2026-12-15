/* nav-active.js —— 全站共用的小工具：导航高亮、toast、标签栏切换 */
(function () {
  var page = document.body.dataset.page;
  if (!page) return;
  var links = document.querySelectorAll(".app-nav a[data-nav]");
  links.forEach(function (link) {
    if (link.dataset.nav === page) link.classList.add("active");
  });
})();

/* toast —— 全局轻提示 */
function showToast(text) {
  var el = document.querySelector(".toast");
  if (!el) {
    el = document.createElement("div");
    el.className = "toast";
    document.body.appendChild(el);
  }
  el.textContent = text;
  el.classList.add("show");
  clearTimeout(el._timer);
  el._timer = setTimeout(function () { el.classList.remove("show"); }, 2200);
}

/* 标签栏切换 —— 一页里可以有多个标签栏，用 data-tabs 区分作用域
   用法：<div class="tab-bar" data-tabs="scope"><button data-tab="a">…</button></div>
        <section data-panel-scope="scope" data-panel="a">…</section>
   切换只改变显示与隐藏，不触发各标签内的脚本。 */
function activateTab(scope, name) {
  var bar = document.querySelector('.tab-bar[data-tabs="' + scope + '"]');
  if (!bar) return;
  var btn = bar.querySelector('[data-tab="' + name + '"]');
  if (!btn) return;
  bar.querySelectorAll("[data-tab]").forEach(function (b) {
    b.classList.toggle("active", b === btn);
    b.setAttribute("aria-selected", b === btn ? "true" : "false");
  });
  document.querySelectorAll('[data-panel-scope="' + scope + '"]').forEach(function (p) {
    p.hidden = p.dataset.panel !== name;
  });
  bar.dispatchEvent(new CustomEvent("tabchange", { detail: { tab: name } }));
}

function initTabs() {
  document.querySelectorAll(".tab-bar[data-tabs]").forEach(function (bar) {
    bar.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-tab]");
      if (btn) activateTab(bar.dataset.tabs, btn.dataset.tab);
    });
  });
}

document.addEventListener("DOMContentLoaded", initTabs);
