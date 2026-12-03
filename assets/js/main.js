// Math: render every [data-tex] element with KaTeX (falls back to raw TeX if the CDN is unreachable).
document.querySelectorAll("[data-tex]").forEach(function (el) {
  var tex = el.getAttribute("data-tex");
  try {
    katex.render(tex, el, { displayMode: el.classList.contains("math"), throwOnError: false });
  } catch (e) {
    el.textContent = tex;
  }
});

// Mobile menu
var toggle = document.querySelector(".nav-toggle");
var links = document.getElementById("nav-links");
toggle.addEventListener("click", function () {
  var open = links.classList.toggle("open");
  toggle.setAttribute("aria-expanded", String(open));
});
links.addEventListener("click", function (e) {
  if (e.target.tagName === "A") {
    links.classList.remove("open");
    toggle.setAttribute("aria-expanded", "false");
  }
});

// Highlight the current section in the nav
var navLinks = Array.prototype.slice.call(links.querySelectorAll("a"));
if ("IntersectionObserver" in window) {
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      navLinks.forEach(function (a) {
        a.classList.toggle("active", a.getAttribute("href") === "#" + entry.target.id);
      });
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  document.querySelectorAll("main section[id]").forEach(function (s) { observer.observe(s); });
}

// Copy BibTeX
document.querySelectorAll(".copy").forEach(function (btn) {
  btn.addEventListener("click", function () {
    var text = document.getElementById(btn.getAttribute("data-copy")).textContent;
    navigator.clipboard.writeText(text).then(function () {
      btn.textContent = "Copied";
      setTimeout(function () { btn.textContent = "Copy"; }, 1500);
    });
  });
});
