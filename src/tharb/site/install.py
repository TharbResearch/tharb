from tharb.site.text import SKILL, esc


def instructions(lang: str) -> str:
    words = SKILL[lang]
    tabs, panels = [], []
    for key, label in (
        ("agent", words["agent"]),
        ("cli", words["terminal"]),
        ("codex", "Codex"),
        ("claude-code", "Claude Code"),
    ):
        prompt = key == "agent"
        if prompt:
            hint = words["paste"]
            content = words["prompt"] + "\n" + SKILL["source"]
        elif key == "cli":
            hint, content = words["install"], SKILL["install"]
        else:
            hint = words["target"].format(agent=label)
            content = f"{SKILL['install']} --skill tharb -a {key}"
        tabs.append(
            f'<button type="button" role="tab" id="via-{key}" aria-controls="setup-{key}" '
            f'aria-selected="{str(prompt).lower()}" tabindex="{0 if prompt else -1}">{esc(label)}</button>'
        )
        direction = "auto" if prompt else "ltr"
        copy = words["copy_prompt" if prompt else "copy"]
        panels.append(f"""<div id="setup-{key}" role="tabpanel" aria-labelledby="via-{key}">
      <p>{esc(hint)}</p>
      <div class="skill-code" dir="{direction}">
        <code dir="{direction}">{esc(content)}</code>
        <button type="button" hidden data-copied="{esc(words["copied"])}" data-fallback="{esc(words["manual"])}"
          aria-live="polite">{esc(copy)}</button>
      </div>
    </div>""")
    return f"""<section class="install-skill" aria-labelledby="skill-install">
    <h2 id="skill-install">{esc(words["install_title"])}</h2>
    <div class="install-tabs" role="tablist" aria-label="{esc(words["method"])}" hidden>{"".join(tabs)}</div>
    {"".join(panels)}
    <p>{esc(words["first_use"])}</p>
    <p class="install-note">{esc(words["requires"])} <a href="{SKILL["source"]}">{esc(words["source"])}</a></p>
  </section>"""
