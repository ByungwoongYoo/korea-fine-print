#!/usr/bin/env python3
"""Build Korea Fine Print into docs/ (served by GitHub Pages).

Content lives in content.py. Every legal statement there cites the article it rests on with
[[cite:KEY]]; KEY is defined in CITES below. Run: python3 build.py
"""
import html, json, pathlib, re, shutil
from urllib.parse import quote
from content import PAGES, CHECKED

BASE = "https://byungwoongyoo.github.io/korea-fine-print"
OUT = pathlib.Path(__file__).parent / "docs"
GSC_FILE = "google3022b68cdad9128c.html"

LAWS = {
    "HLPA": ("주택임대차보호법", "Housing Lease Protection Act"),
    "HLPA-D": ("주택임대차보호법 시행령", "Housing Lease Protection Decree"),
    "LSA": ("근로기준법", "Labor Standards Act"),
    "LSA-D": ("근로기준법 시행령", "Labor Standards Decree"),
    "LSA-R": ("근로기준법 시행규칙", "Labor Standards Enforcement Rule"),
    "ERBSA": ("근로자퇴직급여 보장법", "Employee Retirement Benefit Security Act"),
    "MWA": ("최저임금법", "Minimum Wage Act"),
    "MWA-D": ("최저임금법 시행령", "Minimum Wage Decree"),
    "ECA": ("전자상거래 등에서의 소비자보호에 관한 법률", "Act on Consumer Protection in Electronic Commerce"),
    "IA": ("출입국관리법", "Immigration Act"),
    "IA-D": ("출입국관리법 시행령", "Immigration Decree"),
    "IA-R": ("출입국관리법 시행규칙", "Immigration Rule"),
    "CA": ("민법", "Civil Act"),
    "WCGA": ("임금채권보장법", "Wage Claim Guarantee Act"),
    "WCGA-D": ("임금채권보장법 시행령", "Wage Claim Guarantee Decree"),
    "CLPA": ("상가건물 임대차보호법", "Commercial Building Lease Protection Act"),
    "CLPA-D": ("상가건물 임대차보호법 시행령", "Commercial Building Lease Protection Decree"),
    "FTA": ("기간제 및 단시간근로자 보호 등에 관한 법률", "Act on the Protection of Fixed-term and Part-time Workers"),
    "DSA": ("방문판매 등에 관한 법률", "Act on Door-to-Door Sales"),
    "DSA-D": ("방문판매 등에 관한 법률 시행령", "Door-to-Door Sales Decree"),
    "DSA-R": ("방문판매 등에 관한 법률 시행규칙", "Door-to-Door Sales Enforcement Rule"),
    "PIPA": ("개인정보 보호법", "Personal Information Protection Act"),
    "PIPA-D": ("개인정보 보호법 시행령", "Personal Information Protection Decree"),
    "ISA": ("할부거래에 관한 법률", "Installment Transactions Act"),
    "ISA-D": ("할부거래에 관한 법률 시행령", "Installment Transactions Decree"),
    "IACIA": ("산업재해보상보험법", "Industrial Accident Compensation Insurance Act"),
    "IACIA-D": ("산업재해보상보험법 시행령", "Industrial Accident Compensation Insurance Decree"),
    "IACIA-R": ("산업재해보상보험법 시행규칙", "Industrial Accident Compensation Insurance Rule"),
    "FWA": ("외국인근로자의 고용 등에 관한 법률", "Foreign Workers Act"),
    "FWA-D": ("외국인근로자의 고용 등에 관한 법률 시행령", "Foreign Workers Decree"),
    "FWA-R": ("외국인근로자의 고용 등에 관한 법률 시행규칙", "Foreign Workers Rule"),
    "NHIA": ("국민건강보험법", "National Health Insurance Act"),
    "NHIA-D": ("국민건강보험법 시행령", "National Health Insurance Decree"),
    "NHIA-R": ("국민건강보험법 시행규칙", "National Health Insurance Rule"),
    "EIA": ("고용보험법", "Employment Insurance Act"),
    "EIA-D": ("고용보험법 시행령", "Employment Insurance Decree"),
    "EIA-R": ("고용보험법 시행규칙", "Employment Insurance Rule"),
    "EEOA": ("남녀고용평등과 일ㆍ가정 양립 지원에 관한 법률", "Equal Employment Opportunity Act"),
}


def cite(m):
    law, art = m.group(1), m.group(2)
    ko, en = LAWS[law]
    a, _, b = art.partition("-")
    num = f"제{a}조" + (f"의{b}" if b else "")
    url = f"https://www.law.go.kr/{quote('법령')}/{quote(ko)}/{quote(num)}"
    label = f"{en}, Art. {art}"
    return (f'<a class="cite" href="{url}" target="_blank" rel="noopener" title="{html.escape(ko)} {num}">'
            f'<span class="s" aria-hidden="true">§</span>{html.escape(label)}</a>')


def nbh(text):
    # keep "3-month", "2-year", "7-day" together: non-breaking hyphen in text nodes only
    return re.sub(r">([^<]+)<", lambda m: ">" + re.sub(r"(\d)-(?=[a-z])", "\\1\u2011", m.group(1)) + "<", text)


def render(body):
    return re.sub(r"\[\[cite:([A-Z-]+):([0-9-]+)\]\]", cite, nbh(body))


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">')

NAV = [("Guides", "index.html#guides"), ("Calculators", "index.html#calculators"), ("About", "about.html")]


def page(p):
    depth = p["path"].count("/")
    up = "../" * depth
    url = f"{BASE}/{p['path']}".replace("/index.html", "/")
    checked = p.get("checked", CHECKED)
    nav = "".join(f'<a href="{up}{href}"{" aria-current=page" if p["path"] == href else ""}>{name}</a>' for name, href in NAV)
    ld = ""
    if p["kind"] in ("guide", "tool"):
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"],
                         "description": p["desc"], "dateModified": checked, "datePublished": p.get("published", checked),
                         "inLanguage": "en", "publisher": {"@type": "Organization", "name": "Korea Fine Print"},
                         "mainEntityOfPage": url}, ensure_ascii=False)
        ld = f'<script type="application/ld+json">{ld}</script>'
    body = render(p["body"])
    if p["kind"] in ("guide", "tool"):
        crumb = f'<div class="crumb"><a href="{up}index.html">Korea Fine Print</a> / {"Guides" if p["kind"] == "guide" else "Calculators"}</div>'
        rel = "".join(f'<a href="{up}{r}">{html.escape(next(x["h1short"] for x in PAGES if x["path"] == r))}</a>' for r in p.get("related", []))
        body = (f'<main class="wrap"><article class="article">{crumb}<h1>{html.escape(p["h1"]).replace("door-to-door", "door\u2011to\u2011door")}</h1>'
                f'<p class="meta">Checked against the official text of Korean law on {human(checked)}. General information, not legal advice.</p>'
                f'{body}'
                f'<p class="checked">Every rule on this page links to the article it comes from on the Korean government\'s official law site, law.go.kr. '
                f'Laws change; if something here no longer matches the official text, <a href="https://github.com/ByungwoongYoo/korea-fine-print/issues">tell us</a>. '
                f'This is general information, not legal advice for your situation.</p>'
                + (f'<h2>Related</h2><div class="related">{rel}</div>' if rel else "") +
                '</article></main>')
    extra = p.get("script", "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p['title'])}</title>
<meta name="description" content="{html.escape(p['desc'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if p['kind'] in ('guide', 'tool') else 'website'}">
<meta property="og:title" content="{html.escape(p['title'])}">
<meta property="og:description" content="{html.escape(p['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Korea Fine Print">
<meta name="theme-color" content="#d9381e">
<link rel="icon" href="{up}assets/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{up}assets/site.css">
{ld}
</head>
<body>
<header class="top"><div class="wrap"><a class="brand" href="{up}index.html"><span class="seal-mark" aria-hidden="true">법</span>Korea Fine Print</a><nav class="nav" aria-label="Main">{nav}</nav></div></header>
{body}
<footer><div class="wrap"><span>Korea Fine Print explains everyday Korean rules in plain English, straight from the official text of the law.</span><span><a href="{up}about.html">About and corrections</a></span></div></footer>
{extra}
</body>
</html>
"""


def human(d):
    import datetime
    return datetime.date.fromisoformat(d).strftime("%-d %B %Y")


CHECKED_HUMAN = human(CHECKED)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in pathlib.Path(__file__).parent.joinpath("assets").iterdir():
        shutil.copy(f, OUT / "assets" / f.name)
    for p in PAGES:
        dest = OUT / p["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page(p), encoding="utf-8")
    urls = "".join(f"<url><loc>{BASE}/{p['path']}".replace("/index.html", "/") + f"</loc><lastmod>{p.get('checked', CHECKED)}</lastmod></url>" for p in PAGES if p.get("sitemap", True))
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    # Google Search Console ownership file. Keep it: deleting it drops the verified status.
    (OUT / GSC_FILE).write_text(f"google-site-verification: {GSC_FILE}", encoding="utf-8")
    print(len(PAGES), "pages built")


if __name__ == "__main__":
    main()
