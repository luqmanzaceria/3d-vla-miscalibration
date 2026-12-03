// render the equations (elements with a data-tex attribute)
document.querySelectorAll("[data-tex]").forEach(function (el) {
  katex.render(el.getAttribute("data-tex"), el, {
    displayMode: el.classList.contains("math"),
    throwOnError: false
  });
});
