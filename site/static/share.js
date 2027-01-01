(() => {
  const menus = [...document.querySelectorAll("details.share")];
  const native = typeof navigator.share === "function" && matchMedia("(pointer: coarse)").matches;
  const closeAll = (except) => menus.forEach((m) => { if (m !== except) m.open = false; });

  menus.forEach((menu) => {
    menu.querySelector("summary").addEventListener("click", (event) => {
      if (native) {
        event.preventDefault();
        navigator.share({ title: menu.dataset.title, url: menu.dataset.url }).catch(() => {});
        return;
      }
      closeAll(menu);
    });
    const copy = menu.querySelector(".copy");
    copy.addEventListener("click", async () => {
      const label = copy.textContent;
      try {
        await navigator.clipboard.writeText(menu.dataset.url);
        copy.textContent = copy.dataset.done;
        setTimeout(() => { copy.textContent = label; menu.open = false; }, 1400);
      } catch {
        window.prompt(label, menu.dataset.url);
      }
    });
  });

  document.addEventListener("click", (event) => {
    if (!event.target.closest("details.share")) closeAll();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") closeAll();
  });
})();
