(() => {
  const ar = document.documentElement.lang === "ar";
  const make = (tag, name, text = "") => {
    const node = document.createElement(tag);
    node.className = name;
    node.textContent = text;
    return node;
  };

  const list = document.querySelector(".contents, .toc");
  if (list) {
    const matches = list.querySelector(".matches");
    const items = Array.from(list.querySelectorAll("ol > li"));
    const search = make("input", "lookup");
    search.type = "search";
    search.placeholder = list.matches(".toc")
      ? ar
        ? "ابحث عن قاعدة أو فصل"
        : "Find a rule or chapter"
      : ar
        ? "ابحث في قواعد الفصل"
        : "Find a rule in this chapter";
    search.setAttribute("aria-label", search.placeholder);
    const empty = make("p", "empty", ar ? "لا نتائج" : "No matches");
    empty.hidden = true;
    empty.setAttribute("role", "status");
    list.querySelector("ol").before(search, empty);
    const normal = (s) =>
      s
        .toLowerCase()
        .normalize("NFD")
        .replace(/[\p{M}ـ]/gu, "")
        .trim();
    const names = items.map((li, i) => {
      li.style.setProperty(
        "--rank",
        '"' + String(i + 1).padStart(2, "0") + '"',
      );
      return normal(li.textContent + " " + (li.querySelector("a")?.hash || ""));
    });
    search.addEventListener("input", () => {
      const term = normal(search.value);
      if (matches) matches.hidden = !term;
      items.forEach((li, i) => (li.hidden = !names[i].includes(term)));
      empty.hidden = items.some((li) => !li.hidden);
    });
  }

  const current = document.querySelector(".tab[aria-current]");
  if (current) {
    const strip = current.parentNode;
    const center = (el) => el.getBoundingClientRect().left + el.clientWidth / 2;
    document.fonts.ready.then(() =>
      strip.scrollBy(center(current) - center(strip), 0),
    );
    const update = () => {
      const target = location.hash;
      document.querySelector(".switch").hash = target;
      document.querySelectorAll(".contents a").forEach((a) => {
        if (a.hash === target) a.setAttribute("aria-current", "location");
        else a.removeAttribute("aria-current");
      });
    };
    const contents = document.querySelector(".contents");
    const heading = contents.querySelector("h2");
    const toggle = make("button", "toggle", heading.textContent);
    heading.replaceChildren(toggle);
    const small = matchMedia("(max-width: 900px)");
    function expand(open) {
      contents.classList.toggle("folded", !open);
      toggle.setAttribute("aria-expanded", String(open));
    }
    toggle.onclick = () => expand(contents.classList.contains("folded"));
    small.addEventListener("change", () => expand(!small.matches));
    expand(!small.matches);
    update();
    window.addEventListener("hashchange", update);
  }
})();

(() => {
  const dialog = document.querySelector(".install-dialog");
  const install = document.querySelector(".install-button");
  if (dialog?.showModal && install) {
    install.setAttribute("aria-haspopup", "dialog");
    install.onclick = (event) => {
      event.preventDefault();
      dialog.showModal();
    };
    dialog.onclick = (event) => {
      if (event.target === dialog) dialog.close();
    };
  }

  const methods = document.querySelector(".install-tabs");
  if (!methods) return;
  const tabs = [...methods.querySelectorAll("button")];
  function select(tab) {
    for (const item of tabs) {
      const active = item === tab;
      item.setAttribute("aria-selected", String(active));
      item.tabIndex = active ? 0 : -1;
      document.getElementById(item.getAttribute("aria-controls")).hidden = !active;
    }
  }
  tabs.forEach((tab, i) => {
    tab.onclick = () => select(tab);
    tab.onkeydown = (event) => {
      const step = document.documentElement.dir === "rtl" ? -1 : 1;
      const next = { ArrowLeft: i - step, ArrowRight: i + step, Home: 0, End: tabs.length - 1 };
      if (!Object.hasOwn(next, event.key)) return;
      event.preventDefault();
      const target = tabs[(next[event.key] + tabs.length) % tabs.length];
      select(target);
      target.focus();
    };
  });
  select(tabs[0]);
  methods.hidden = false;

  for (const button of document.querySelectorAll(".skill-code button")) {
    const code = button.previousElementSibling;
    const caption = button.querySelector("span");
    const label = caption.textContent;
    let reset;
    button.hidden = false;
    button.onclick = async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        button.classList.add("copied");
        caption.textContent = button.dataset.copied;
      } catch {
        window.getSelection().selectAllChildren(code);
        button.classList.remove("copied");
        caption.textContent = button.dataset.fallback;
      }
      clearTimeout(reset);
      reset = setTimeout(() => {
        button.classList.remove("copied");
        caption.textContent = label;
      }, 2300);
    };
  }
})();
