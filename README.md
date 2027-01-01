[![Tharb. Arabic in its own voice.](docs/tharb.svg)](https://tharb.ai/en/)

<p align="center">
  <a href="https://tharb.ai/en/#playground"><strong>Try the editor</strong></a>
  &emsp; / &emsp;
  <a href="https://tharb.ai/rules/en/"><strong>Read the guide</strong></a>
  &emsp; / &emsp;
  <a href="https://tharb.ai/skill/en/"><strong>Install the skill</strong></a>
  &emsp; / &emsp;
  <a href="https://tharb.ai/bench/en/"><strong>Compare models</strong></a>
  &emsp; / &emsp;
  <a href="https://huggingface.co/TharbResearch"><strong>Hugging Face</strong></a>
</p>

**Tharb** is an open research project on how language models write Arabic. We turn
editorial decisions into [rules](rules/), teach them to coding agents, and measure
how often models break them in original writing and translation.

Here’s how the skill edits two common interface strings.

| First draft | Edited Arabic | What changed |
| --- | --- | --- |
| <span dir="rtl">تم حفظ التغييرات بنجاح</span> | <strong dir="rtl">حُفظت التغييرات</strong> | [Use the verb](rules/SYN/SYN-001.yaml) and [drop “successfully”](rules/MIC/MIC-003.yaml). |
| <span dir="rtl">أدخل البريد الإلكتروني الخاص بك</span> | <strong dir="rtl">أدخل بريدك الإلكتروني</strong> | [One letter on the noun carries the meaning of “your.”](rules/LEX/LEX-001.yaml) |

Knowing when to leave a sentence alone matters just as much. The question
<span dir="rtl">«هل هناك سبيل آخر؟»</span> has a close English equivalent. [Arabic writers used this construction centuries ago](rules/SYN/SYN-006.yaml).
The guide records **172 rules** and [39 often disputed usages](https://tharb.ai/rules/en/log.html) with evidence for keeping them.

## Give your agent the skill

Run this in your project, then select your coding agent.

```sh
npx skills add TharbResearch/tharb
```

Try this request in Codex, Claude Code or another agent that supports skills.

> Use Tharb to review the Arabic strings in `locales/ar.json`. Show each proposed
> edit with its rule and a short reason. Keep keys, placeholders and URLs intact.

For manual installation, copy the entire [skills/tharb](skills/tharb/) directory into
your agent’s skills folder. The [skill](skills/tharb/SKILL.md) includes examples,
exceptions, a local checker and a tool for comparing a rewrite with its source.

## Check a string locally

From a checkout, the checker needs only Python 3.9 or later. It runs offline with no API key.

```sh
python3 skills/tharb/scripts/tharb.py check --scope ui --text "تم حفظ التغييرات بنجاح"
```

You’ll get two findings, `SYN-001` and `MIC-003`. Inspect their examples and exceptions with
`python3 skills/tharb/scripts/tharb.py rule SYN-001 MIC-003`.

For CI, pass a file or directory. The checker reads JSON values individually.
`--json` gives you structured output and `--fail` returns a nonzero status on findings.

```sh
python3 skills/tharb/scripts/tharb.py check locales/ar.json --scope ui --json --fail
```

A clean run covers the rules with detectable patterns. Run
`python3 skills/tharb/scripts/tharb.py list ui --reader` to see which decisions still need a reader.

## How the benchmark works

We tested **20 models** on the same [120 prompts](data/prompts.jsonl), split evenly between
writing in Arabic and translating into Arabic. The score averages the two tasks’
rule violations per 100 words. **Lower is better.** Style and house conventions have
separate scores.

[Full results](results/leaderboard.md) &nbsp; / &nbsp; [JSON](results/leaderboard.json) &nbsp; / &nbsp; [Model outputs and findings](results/outputs/) &nbsp; / &nbsp; [Dataset on Hugging Face](https://huggingface.co/datasets/TharbResearch/TharbBench)

<details>
<summary><strong>View the leaderboard and scoring method</strong></summary>

![Rule violations per 100 words across 20 models](results/leaderboard.svg)

The [judge](src/tharb/judge.py) combines pattern matches with repeated readings
from Gemini 3.8 Flash. Two agreeing readings settle a finding. A third breaks ties.
Overlapping findings count once, and the judge excludes Qur’an quotations.
Google models also appear in the comparison.

The [scorer](src/tharb/score.py) resamples the prompts 2,000 times to estimate
confidence intervals and group models into tiers.

</details>

## Build and contribute

Use [uv](https://docs.astral.sh/uv/) with Python 3.11+ for the project and Node.js 22.20+
for browser and Worker tests. The commands below use the checked-in results.

```sh
uv run python -m tharb.rules
uv run python -m tharb.site
uv run ruff check .
uv run pytest -q
node --test worker/review.test.mjs
uv run python -m http.server 8000 --bind 127.0.0.1 --directory build/site
```

Open [the local editor](http://127.0.0.1:8000/en/). Spelling and pattern checks run in
the browser. The optional [Cloudflare Worker](worker/README.md) handles model review
when a reader explicitly requests it.

| To change | Start here |
| --- | --- |
| A rule, example or exception | [Rule files](rules/) and [schema](schema/) |
| A disputed usage | The rule’s `acceptable_arabic` field or [standalone entries](acceptable/) |
| The agent’s instructions | [Skill](skills/tharb/) and [rule groups](data/skill-groups.yaml) |
| The website | [Bilingual copy](site/text/), [assets](site/static/) and [Python builders](src/tharb/site/) |

<details>
<summary><strong>Rebuild after changing a rule</strong></summary>

Add a failing example and a valid counterpart. Include a source and note any exceptions.
Regenerate the derived files in order, then rerun the checks above.

```sh
uv run python -m tharb.rules
uv run python -m tharb.bench
uv run python -m tharb.skill
uv run python -m tharb.site
```

The offline rebuild reuses stored model judgments. New rules that require a reader
need fresh judgments before their effect appears in the scores.

</details>

<details>
<summary><strong>Run a model or judge new text</strong></summary>

These commands make billable requests through OpenRouter. Set `OPENROUTER_API_KEY`
in your environment and replace the example model ID as needed.

```sh
uv run python -m tharb.judge "تم حفظ الملف" --scope ui
uv run python -m tharb.bench openai/gpt-6.2-sol
uv run python -m tharb.adequacy openai/gpt-6.2-sol
```

</details>

## License and attribution

[MIT](LICENSE) covers the code. [CC BY 4.0](LICENSE-CC-BY-4.0) covers the rules, data,
results, site copy and skill text. Credit [Tharb](https://tharb.ai/) when reusing these
materials. The name, logo and [third-party assets](docs/credits.md) are excluded.

Please keep benchmark data out of training sets. Use the [canary](CANARY) to filter it.
