"""Build the ten language pages. Edit copy.json or template.html, then run: python3 build.py"""
import html
import json
import re
from pathlib import Path

SITE = "https://xuwupeng2000.github.io/fatedrop_web/"
APP_ID = "6843185216"
APP_STORE_URL = f"https://apps.apple.com/app/id{APP_ID}"
LOCALES = dict(en="en_US", de="de_DE", it="it_IT", fr="fr_FR", ko="ko_KR",
               ja="ja_JP", th="th_TH", vi="vi_VN")
LOCALES.update({"zh-Hans": "zh_CN", "zh-Hant": "zh_TW"})
SCHOOLS = ("ziping", "mangpai", "geju", "sanhe", "zhongzhou", "feixing")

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
  if (language && language !== "en") location.replace(language + "/" + location.search + location.hash);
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
    script = "zh-Hant" if lang == "zh-Hant" else "zh-Hans"
    chart = "\n".join(cells).replace("<span>", f'<span lang="{script}">').replace("<b>", f'<b lang="{script}">')
    return chart.translate(TRADITIONAL) if lang == "zh-Hant" else chart


def school_examples(text):
    groups = []
    for group, start in (("bazi", 0), ("ziwei", 3)):
        buttons = []
        for key in SCHOOLS[start:start + 3]:
            prompt = html.escape(text["examples"][key])
            label = html.escape(text[key])
            pressed = "true" if key == "ziping" else "false"
            buttons.append(f'<button type="button" aria-pressed="{pressed}" data-prompt="{prompt}" data-chart="{group}">{label}</button>')
        groups.append(f'<fieldset><legend>{html.escape(text[group])}</legend>{"".join(buttons)}</fieldset>')
    return "\n".join(groups)


def page(template, copy, lang, base, redirect=""):
    text = copy[lang]
    values = {key: html.escape(value) for key, value in text.items() if isinstance(value, str)}
    url = SITE + lang + "/"
    alternates = {key: SITE + key + "/" for key in copy}
    alternates["x-default"] = SITE
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication",
           "name": "Fate Drop", "operatingSystem": "iOS", "applicationCategory": "LifestyleApplication",
           "url": url, "installUrl": APP_STORE_URL, "description": text["description"],
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    values.update(
        url=url, locale=LOCALES[lang], appID=APP_ID, store=APP_STORE_URL,
        schema=json.dumps(app, ensure_ascii=False).replace("<", "\\u003c"),
        alternates="\n".join(f'<link rel="alternate" hreflang="{key}" href="{href}">' for key, href in alternates.items()),
        choices=school_examples(text), initial=html.escape(text["examples"]["ziping"]),
        pillarAlt=", ".join(f"{html.escape(label)} {pair}" for label, pair in zip(text["pillarLabels"], PILLARS)),
        palaceAlt=", ".join(html.escape(title) for title in text["readPoints"][::2]),
        lang=lang, base=base, redirect=redirect,
        steps=items(text["steps"]),
        checkSteps=items(text["checkSteps"], text["checkQuestion"]),
        options="\n".join(f'<option value="{key}" lang="{key}">{item["language"]}</option>' for key, item in copy.items()),
        baziPoints=items(text["baziPoints"]), ziPoints=items(text["ziPoints"]), pillars=pillars(text["pillarLabels"]),
        palaces=palaces(lang), readPoints=items(text["readPoints"]),
        chartLang="zh-Hant" if lang == "zh-Hant" else "zh-Hans",
        privacyFile="privacy.html" if lang == "en" else f"privacy-{lang}.html")
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], template)


def main():
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    copy = json.loads((ROOT / "copy.json").read_text(encoding="utf-8"))
    paths = ["", "privacy.html"]
    for lang in copy:
        paths.append(lang + "/")
        if lang != "en":
            paths.append(f"privacy-{lang}.html")
        folder = ROOT / lang
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(template, copy, lang, "../"), encoding="utf-8")
    entries = "\n".join(f"  <url><loc>{SITE}{path}</loc></url>" for path in paths)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + entries + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "index.html").write_text(page(template, copy, "en", "", REDIRECT % json.dumps(list(copy))), encoding="utf-8")


if __name__ == "__main__":
    main()
