"""Build the ten language pages. Edit copy.json or template.html, then run: python3 build.py"""
import html
import json
import re
from pathlib import Path

# Paste the App Store link here at launch. No download button appears while it is empty.
APP_STORE_URL = ""

ROOT = Path(__file__).resolve().parent
STEMS = dict(zip("甲乙丙丁戊己庚辛壬癸", "jia yi bing ding wu ji geng xin ren gui".split()))
BRANCHES = dict(zip("子丑寅卯辰巳午未申酉戌亥", "zi chou yin mao chen si wu wei shen you xu hai".split()))

# The root address shows English and sends other visitors to their own language.
REDIRECT = """(() => {
  const supported = %s;
  let saved = null;
  try { saved = localStorage.getItem("language"); } catch {}
  const match = tag => {
    const locale = new Intl.Locale(tag);
    if (locale.language !== "zh") return locale.language;
    return locale.maximize().script === "Hant" ? "zh-Hant" : "zh-Hans";
  };
  const language = [saved, ...(navigator.languages || []).map(match)].find(item => supported.includes(item));
  if (language && language !== "en") location.replace(language + "/");
})();
"""


def items(values, question=None):
    rows = []
    for index in range(0, len(values), 2):
        quote = f'<blockquote id="checkQuestion">{html.escape(question)}</blockquote>' if question and index == 2 else ""
        rows.append(f"<li><strong>{html.escape(values[index])}</strong><p>{html.escape(values[index + 1])}</p>{quote}</li>")
    return "\n".join(rows)


def chart(person, base):
    cells = []
    for label, (stem, branch) in zip(person["labels"], person["pillars"]):
        cards = "".join(
            f'<img src="{base}assets/charts/{name}.webp" alt="{glyph}" lang="zh" width="173" height="221" loading="lazy">'
            for name, glyph in ((f"stem-{STEMS[stem]}", stem), (f"branch-{BRANCHES[branch]}", branch)))
        cells.append(f'<div class="celebrity-pillar"><span>{html.escape(label)}</span>{cards}</div>')
    return "\n".join(cells)


def page(template, copy, lang, base, redirect=""):
    text = copy[lang]
    values = {key: html.escape(value) for key, value in text.items() if isinstance(value, str)}
    values.update(
        lang=lang, base=base, redirect=redirect,
        reasons=items(text["reasons"]), steps=items(text["steps"]),
        checkSteps=items(text["checkSteps"], text["checkQuestion"]),
        options="\n".join(f'<option value="{key}" lang="{key}">{item["language"]}</option>' for key, item in copy.items()),
        cta=f'<a id="cta" class="cta" href="{html.escape(APP_STORE_URL)}">{html.escape(text["cta"])}</a>\n' if APP_STORE_URL else "",
        chart=chart(text["person"], base),
        personName=html.escape(text["person"]["name"]), personBio=html.escape(text["person"]["bio"]),
        creditStart=html.escape(text["credit"][0]), creditEnd=html.escape(text["credit"][1]),
        privacyFile="privacy.html" if lang == "en" else f"privacy-{lang}.html")
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], template)


def main():
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    copy = json.loads((ROOT / "copy.json").read_text(encoding="utf-8"))
    for lang in copy:
        folder = ROOT / lang
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(template, copy, lang, "../"), encoding="utf-8")
    (ROOT / "index.html").write_text(page(template, copy, "en", "", REDIRECT % json.dumps(list(copy))), encoding="utf-8")


if __name__ == "__main__":
    main()
