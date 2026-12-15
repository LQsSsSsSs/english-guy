/* nav-active.js —— 唯一的导航高亮机制：按 body[data-page] 给 a[data-nav] 加 .active */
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
