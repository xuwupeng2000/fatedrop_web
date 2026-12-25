"""Build the ten language pages. Edit copy.json or template.html, then run: python3 build.py"""
import html
import json
import re
from pathlib import Path

# Paste the App Store link here at launch. No download button appears while it is empty.
APP_STORE_URL = ""

ROOT = Path(__file__).resolve().parent
# The demo profile's charts as Fate Drop calculates them: 15 June 1990, 14:30, London.
PILLARS = ["庚午", "壬午", "辛亥", "乙未"]
# Row, column, palace, main stars, and the palace's number in the career explanation.
PALACES = [
    (1, 1, "迁移", "太阳", 0), (1, 2, "疾厄", "破军", 0), (1, 3, "财帛", "天机", 3), (1, 4, "子女", "紫微 天府", 0),
    (2, 1, "仆役", "武曲", 0), (2, 4, "夫妻", "太阴", 4),
    (3, 1, "官禄", "天同", 1), (3, 4, "兄弟", "贪狼", 0),
    (4, 1, "田宅", "七杀", 0), (4, 2, "福德", "天梁", 0), (4, 3, "父母", "廉贞 天相", 0), (4, 4, "命宫", "巨门", 2),
]
TRADITIONAL = str.maketrans("迁阳军财机仆阴禄贪杀贞宫门", "遷陽軍財機僕陰祿貪殺貞宮門")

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


def pillars(labels):
    return "\n".join(
        f'<div class="pillar{" self" if index == 2 else ""}"><span>{html.escape(label)}</span><b lang="zh">{pair[0]}</b><b lang="zh">{pair[1]}</b></div>'
        for index, (label, pair) in enumerate(zip(labels, PILLARS)))


def palaces(lang):
    cells = []
    for row, column, name, stars, number in PALACES:
        kind = " focus" if number == 1 else " linked" if number else ""
        badge = f"<i>{number}</i>" if number else ""
        cells.append(f'<div class="palace{kind}" style="grid-area: {row} / {column}">{badge}<span>{name}</span><b>{stars.replace(" ", "<br>")}</b></div>')
    cells.append('<div class="palace-center"><span>命宫</span><b>巨门</b><span>土五局</span></div>')
    chart = "\n".join(cells)
    return chart.translate(TRADITIONAL) if lang == "zh-Hant" else chart


def page(template, copy, lang, base, redirect=""):
    text = copy[lang]
    values = {key: html.escape(value) for key, value in text.items() if isinstance(value, str)}
    values.update(
        lang=lang, base=base, redirect=redirect,
        reasons=items(text["reasons"]), steps=items(text["steps"]),
        checkSteps=items(text["checkSteps"], text["checkQuestion"]),
        options="\n".join(f'<option value="{key}" lang="{key}">{item["language"]}</option>' for key, item in copy.items()),
        cta=f'<a id="cta" class="cta" href="{html.escape(APP_STORE_URL)}">{html.escape(text["cta"])}</a>\n' if APP_STORE_URL else "",
        baziPoints=items(text["baziPoints"]), ziPoints=items(text["ziPoints"]), pillars=pillars(text["pillarLabels"]),
        palaces=palaces(lang), readPoints=items(text["readPoints"]),
        chartLang="zh-Hant" if lang == "zh-Hant" else "zh-Hans",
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
