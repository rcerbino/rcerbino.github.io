#!/usr/bin/env python3
"""Build the website into _site/ from content/*.yaml, data/*.json and templates/.

    python3 build.py            # build
    python3 build.py --check    # build and fail on missing references

Nothing here needs editing for routine updates: change the YAML files in
content/ (or let the sync scripts refresh data/) and rebuild.
"""
import datetime as dt
import json
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
# The site is served at rcerbino.github.io; cerbino.eu forwards here with a
# permanent redirect set in the Aruba panel (Redirect e sottodomini).
SITE_URL = "https://rcerbino.github.io"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

PAGES = [
    # (output path, template, page label)
    ("index.html", "home.html", "Home"),
    ("about/index.html", "about.html", "About"),
    ("research/index.html", "research.html", "Research"),
    ("funding/index.html", "funding.html", "Funding"),
    ("explore/index.html", "explore.html", "Explore"),
    ("gradflex/index.html", "gradflex.html", "GRADFLEX"),
    ("archerfish/index.html", "archerfish.html", "Archer fish"),
    ("publications/index.html", "publications.html", "Publications"),
    ("talks/index.html", "talks.html", "Talks"),
    ("teaching/index.html", "teaching.html", "Teaching"),
    ("supervision/index.html", "supervision.html", "Supervision"),
    ("supervision/stefano-mazzoni/index.html", "mazzoni.html", "Stefano Mazzoni"),
    ("service/index.html", "service.html", "Service"),
    ("approach/index.html", "approach.html", "Approach"),
    ("news/index.html", "news.html", "News"),
    ("contact/index.html", "contact.html", "Contact"),
    ("legal/index.html", "legal.html", "Legal notice and privacy"),
]
# The main menu, in order ("Home" is the site name at the left). Every other page sits under one of
# these items or is reached from the footer (the legal notice) or from another page (Stefano Mazzoni,
# from the Supervision page).
MENU = ["Home", "About", "Research", "Publications", "Teaching", "Explore", "News", "Contact"]
# Menu text where it differs from the page's own name: the Publications item covers the talks too
# (the page keeps its name, in its title and its tab).
MENU_TEXT = {"Publications": "Papers and talks"}
# Pages grouped under a menu item: the menu item stays marked on each of them, and a row of tabs under
# the page title links them (page label, tab text; the menu item's own page first).
SECTIONS = {
    "About": [("About", "Bio and CV"), ("Approach", "Approach"), ("Service", "Service")],
    "Research": [("Research", "Research"), ("Funding", "Funding")],
    "Publications": [("Publications", "Publications"), ("Talks", "Talks")],
    "Teaching": [("Teaching", "Teaching"), ("Supervision", "Supervision")],
}
# Menu item marked on each page. The animations and the DDM pages sit under Explore, without tabs:
# the Explore page shows them all as cards.
SECTION_OF = {label: menu for menu, tabs in SECTIONS.items() for label, _ in tabs}
SECTION_OF.update({"GRADFLEX": "Explore", "Archer fish": "Explore", "DDM": "Explore"})
# Pages built outside the templates (copied from static/): (output path, page label, put after this
# menu label, or None). The DDM pages are assembled by ddm/build.py into static/ddm/; this build writes
# the main menu into them, with the menu item of their section (Explore) marked. With None the page
# gets no menu item of its own: the DDM pages are reached from the Explore page, the DDM landing page
# and the switch under each application title.
EXTRA_PAGES = [("ddm/index.html", "DDM", None), ("ddm/sizing/index.html", "DDM", None), ("ddm/swimmers/index.html", "DDM", None), ("ddm/drift/index.html", "DDM", None), ("ddm/rheology/index.html", "DDM", None), ("ddm/crowded/index.html", "DDM", None), ("ddm/proteins/index.html", "DDM", None), ("ddm/exercises/index.html", "DDM", None), ("ddm/shear/index.html", "DDM", None), ("ddm/tissues/index.html", "DDM", None), ("ddm/it/index.html", "DDM", None), ("ddm/de/index.html", "DDM", None), ("ddm/notebooks/sizing/index.html", "DDM", None), ("ddm/notebooks/swimmers/index.html", "DDM", None), ("ddm/notebooks/drift/index.html", "DDM", None), ("ddm/notebooks/rheology/index.html", "DDM", None), ("ddm/notebooks/crowded/index.html", "DDM", None), ("ddm/notebooks/proteins/index.html", "DDM", None), ("ddm/notebooks/shear/index.html", "DDM", None), ("ddm/notebooks/tissues/index.html", "DDM", None)]

TYPE_LABELS = {
    "preprint": "Preprints",
    "article": "Journal articles",
    "review": "Reviews, perspectives and tutorials",
    "chapter": "Book chapters",
    "book": "Books",
    "proceedings": "Conference proceedings",
    "other": "Other writing",
}
TYPE_ORDER = list(TYPE_LABELS)
# Stacking order in the papers-per-year chart: journal work at the bottom.
STRIP_ORDER = ["article", "review", "chapter", "book", "proceedings", "other", "preprint"]
TYPE_SHORT = {
    "preprint": "Preprint",
    "article": "Article",
    "review": "Review",
    "chapter": "Book chapter",
    "book": "Book",
    "proceedings": "Proceedings",
    "other": "Other",
}
TAG_LABELS = {"cover": "Cover", "editors-suggestion": "Editors' Suggestion"}

# Talks (content/talks.yaml): each kind belongs to one group, shown as a
# coloured dot and used by the filter on the Talks page.
TALK_GROUPS = [
    # (key, label, kinds)
    ("conference", "Conferences and workshops", ["plenary", "keynote", "invited", "contributed"]),
    ("seminar", "Seminars and colloquia", ["seminar", "colloquium"]),
    ("lecture", "Schools and courses", ["lecture"]),
    ("public", "Public and teaching", ["public", "teaching"]),
]
TALK_GROUP_OF = {k: key for key, _, kinds in TALK_GROUPS for k in kinds}
# Kinds that get a badge next to the talk
TALK_BADGES = {"plenary": "Plenary", "keynote": "Keynote", "invited": "Invited"}


# Service (content/service.yaml): single evaluations fall into four groups,
# shown as coloured dots and in the per-year chart; each kind is one list.
SERVICE_GROUPS = [
    # (key, label)
    ("thesis", "Doctoral theses and habilitations"),
    ("people", "Promotions, appointments and hiring"),
    ("jury", "Juries and committees"),
    ("institution", "Evaluation of institutions"),
]
SERVICE_KINDS = [
    # (key, heading, group, note)
    ("institution", "Evaluation of institutions", "institution", None),
    ("jury", "Prize juries and selection panels", "jury", None),
    ("conference", "Conference committees", "jury", None),
    ("habilitation", "Habilitations", "thesis", None),
    ("phd", "Doctoral theses", "thesis", "As external referee or member of the examination board. Theses I supervised are on the Teaching page."),
    ("career", "Promotions and appointments", "people",
     "Evaluations of colleagues for promotion or appointment are confidential: only the institution and the year are given."),
    ("hiring", "Hiring and selection boards", "people", None),
]


def load_yaml(name):
    return yaml.safe_load((ROOT / "content" / name).read_text(encoding="utf-8")) or {}


def load_json(name, default):
    p = ROOT / "data" / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def fmt_date(value):
    """'2026-04' -> 'Apr 2026', '2026-04-05' -> '5 Apr 2026', 2025 -> '2025'."""
    s = str(value)
    parts = s.split("-")
    if len(parts) == 1:
        return s
    y, m = parts[0], MONTHS[int(parts[1]) - 1]
    return f"{int(parts[2])} {m} {y}" if len(parts) == 3 else f"{m} {y}"


def fmt_day(value):
    """Date inside a year group: '2026-04-05' -> '5 Apr', '2026-04' -> 'Apr', 2026 -> ''."""
    parts = str(value).split("-")
    if len(parts) == 1:
        return ""
    m = MONTHS[int(parts[1]) - 1]
    return f"{int(parts[2])} {m}" if len(parts) == 3 else m


def authors_html(authors, limit=14):
    """Author list with Roberto's name marked; very long lists are shortened
    around his position."""
    names = [(a["name"], a.get("me")) for a in authors]
    if len(names) > limit:
        me = next((i for i, (_, m) in enumerate(names) if m), None)
        keep = set(range(6)) | {len(names) - 1}
        if me is not None:
            keep |= {me}
        shown, last = [], -1
        for i in sorted(keep):
            if i != last + 1:
                shown.append(("...", False))
            shown.append(names[i])
            last = i
        names = shown
    out = []
    for n, me in names:
        out.append(Markup('<span class="me">{}</span>').format(n) if me else escape(n))
    return Markup(", ").join(out)


def venue_text(p):
    bits = [p.get("journal") or ""]
    if p.get("volume"):
        bits.append(str(p["volume"]))
    if p.get("pages"):
        bits.append(str(p["pages"]))
    v = " ".join(b for b in bits[:1] if b)
    if len(bits) > 1:
        v += (" " if v else "") + ", ".join(bits[1:])
    return v


def short_name(name):
    """'Roberto Cerbino' or 'Cerbino R' or 'Cerbino, Roberto' -> 'R. Cerbino'"""
    name = name.strip()
    if "," in name:
        fam, giv = [x.strip() for x in name.split(",", 1)]
    else:
        parts = name.split()
        if len(parts) >= 2 and parts[-1].isupper() and len(parts[-1]) <= 3:
            fam, giv = " ".join(parts[:-1]), " ".join(parts[-1])       # 'Barzaghi L'
        else:
            fam, giv = parts[-1], " ".join(parts[:-1])
    inits = " ".join(g[0] + "." for g in giv.replace(".", " ").split() if g)
    return f"{inits} {fam}".strip()


def scholar_count(p, scholar):
    """Google Scholar citations for paper p, from data/scholar_citations.json
    (written monthly by the Scholar snapshot task), matched by title."""
    rows = scholar.get("papers") or []
    if not rows:
        return None
    if "_index" not in scholar:
        scholar["_index"] = [("".join(c for c in r["title"].lower() if c.isalnum()), r) for r in rows]
    t = "".join(c for c in p["title"].lower() if c.isalnum())
    from difflib import SequenceMatcher
    best, br = None, 0.0
    for key, r in scholar["_index"]:
        if key[:12] != t[:12] and abs(len(key) - len(t)) > 40:
            continue
        ratio = SequenceMatcher(None, t, key).ratio()
        if ratio > br:
            best, br = r, ratio
    if best and br >= 0.9 and (not p.get("year") or not best.get("year")
                               or abs(int(best["year"]) - int(p["year"])) <= 1):
        return int(best["citations"])
    return None


def merge_preprints(pubs, preprints):
    """Add unpublished preprints found by sync_preprints.py to the list, and
    drop preprint entries from ORCID that duplicate them."""
    norm = lambda t: "".join(c for c in t.lower() if c.isalnum())[:70]
    standalone = preprints.get("standalone", [])
    titles = [norm(s["title"]) for s in standalone]

    def duplicate(t):
        # ORCID sometimes keeps only the first part of a title
        t = norm(t)
        return any(len(min(t, u, key=len)) >= 15 and (t.startswith(u) or u.startswith(t))
                   for u in titles)

    out = [p for p in pubs if not (p["type"] == "preprint" and duplicate(p["title"]))]
    for s in standalone:
        authors = [{"name": short_name(a), "me": "Cerbino" in a} for a in s.get("authors", [])]
        out.append({"doi": None, "title": s["title"], "authors": authors,
                    "journal": f"{s['server']} preprint", "volume": "", "pages": "",
                    "year": s.get("year"), "type": "preprint", "citations": None,
                    "url": s["url"], "tags": [], "source": "preprint"})
    out.sort(key=lambda e: (-(e.get("year") or 0), e["title"].lower()))
    return out


def main(check=False, preview=False):
    profile = load_yaml("profile.yaml")
    about = load_yaml("about.yaml")
    research = load_yaml("research.yaml")
    funding = load_yaml("funding.yaml")
    gradflex = load_yaml("gradflex.yaml")
    archerfish = load_yaml("archerfish.yaml")
    explore = load_yaml("explore.yaml")
    teaching = load_yaml("teaching.yaml")
    news = load_yaml("news.yaml")
    talks_doc = load_yaml("talks.yaml")
    service = load_yaml("service.yaml")
    supervision = load_yaml("supervision.yaml")
    approach = load_yaml("approach.yaml")
    visuals = load_yaml("visuals.yaml")
    pubs = load_json("publications.json", [])
    group_news = load_json("group_news.json", [])
    people = load_json("people.json", [])
    groups_def = [("postdocs", "Postdoctoral researchers", "postdoctoral researchers", "postdoctoral researcher"),
                  ("phd", "PhD students", "PhD students", "PhD student"),
                  ("msc", "Master's students", "master's students", "master's student"),
                  ("bsc", "Bachelor's students", "bachelor's students", "bachelor's student"),
                  ("visitors", "Visiting students", "visiting students", "visiting student"),
                  ("interns", "Interns", "interns", "intern")]
    # Senior visiting scientists are collaborators, shown on the Research page
    visiting_scientists = sorted([p for p in people if p.get("group") == "scientists"],
                                 key=lambda p: p["name"].split()[-1])
    visiting_scientists.sort(key=lambda p: str(p.get("period", ""))[-4:], reverse=True)  # newest year first
    people_groups = []
    for key, label, short, one in groups_def:
        members = [p for p in people if p.get("group") == key]
        if members:
            people_groups.append({"key": key, "label": label, "short": short, "one": one,
                                  "current": [p for p in members if p.get("current")],
                                  "former": [p for p in members if not p.get("current")]})

    preprints = load_json("preprints.json", {"links": {}, "standalone": []})
    metrics = load_json("metrics.json", {"papers": {}})
    scholar = load_json("scholar_citations.json", {})
    pubs = merge_preprints(pubs, preprints)

    by_doi = {p["doi"]: p for p in pubs if p.get("doi")}
    problems = []

    def pub(doi):
        p = by_doi.get(str(doi).lower())
        if not p:
            problems.append(f"DOI not in publication list: {doi}")
        return p

    for p in pubs:
        p["authors_html"] = authors_html(p["authors"])
        p["venue"] = venue_text(p)
        p["badges"] = [TAG_LABELS[t] for t in p.get("tags", []) if t in TAG_LABELS]
        p["preprints"] = preprints["links"].get(p.get("doi"), []) if p.get("doi") else []
        m = dict(metrics["papers"].get(p.get("doi") or p["title"], {}))
        sc = scholar_count(p, scholar)
        if sc is not None:
            m["citations"], m["citation_source"] = sc, "Google Scholar"
        p["m"] = m
        if m.get("top1"):
            p["badges"].append("Top 1% cited")
        elif m.get("top10"):
            p["badges"].append("Top 10% cited")

    grouped = defaultdict(list)
    for p in pubs:
        grouped[p["type"]].append(p)
    pub_groups = [(t, TYPE_LABELS[t], grouped[t]) for t in TYPE_ORDER if grouped.get(t)]
    selected = [p for p in pubs if "selected" in p.get("tags", [])]
    years = sorted({p["year"] for p in pubs if p.get("year")}, reverse=True)
    peer = [p for p in pubs if p["type"] in ("article", "review")]

    today = dt.date.today()
    current_year = today.year

    def is_current(item, group):
        """A role counts as current if its year range includes this year, or
        if it has no years and is not marked past."""
        if item.get("past") or group.get("past"):
            return False
        years = str(item.get("years", "")).strip()
        if not years:
            return True
        start, _, end = years.partition("-")
        try:
            return int(start) <= current_year and (not end or int(end) >= current_year)
        except ValueError:
            return False

    current_roles = [it["what"] for g in about.get("service", []) for it in g["items"]
                     if is_current(it, g)]
    rv = approach.get("reviewing") or {}
    per_year = {int(k): v for k, v in (rv.get("per_year") or {}).items()}
    papers_per_year = Counter(p["year"] for p in pubs
                              if p.get("year") and p["type"] in ("article", "review"))
    review_chart = []
    if per_year:
        for y in range(min(per_year), max(per_year) + 1):
            r_, p_ = per_year.get(y, 0), papers_per_year.get(y, 0)
            review_chart.append({"year": y, "reviews": r_, "papers": p_,
                                 "ratio": round(r_ / p_, 1) if p_ else None})
    review_max = max([max(r["reviews"], r["papers"]) for r in review_chart] or [1])
    papers_in_span = sum(r["papers"] for r in review_chart)
    reviews_in_span = sum(r["reviews"] for r in review_chart)
    review_ratio = round(reviews_in_span / papers_in_span, 1) if papers_in_span else None
    ratio_max = max([r["ratio"] for r in review_chart if r["ratio"]] or [1])

    # Publications per year, split by type, for the strip chart on the
    # Publications page (oldest year on the left).
    by_year = defaultdict(Counter)
    for p in pubs:
        if p.get("year"):
            by_year[p["year"]][p["type"]] += 1
    pub_strip = []
    if by_year:
        for y in range(min(by_year), current_year + 1):
            c = by_year.get(y, Counter())
            pub_strip.append({"year": y, "total": sum(c.values()),
                              "parts": [(t, c[t]) for t in STRIP_ORDER if c.get(t)]})
    pub_strip_max = max([r["total"] for r in pub_strip] or [1])

    # Talks: newest first, grouped by year, with counts and a per-year chart
    talks = sorted(talks_doc.get("talks") or [], key=lambda t: str(t["date"]), reverse=True)
    for t in talks:
        if t.get("kind") not in TALK_GROUP_OF:
            problems.append(f"Unknown talk kind {t.get('kind')!r} in talks.yaml ({t['date']})")
        t["group"] = TALK_GROUP_OF.get(t.get("kind"), "conference")
        t["year"] = int(str(t["date"])[:4])
        t["badge"] = TALK_BADGES.get(t.get("kind"))
    talk_years = []
    for t in talks:
        if not talk_years or talk_years[-1][0] != t["year"]:
            talk_years.append((t["year"], []))
        talk_years[-1][1].append(t)
    kind_count = Counter(t.get("kind") for t in talks)
    talk_stats = {
        "total": len(talks),
        "first_year": min((t["year"] for t in talks), default=None),
        "groups": [(key, label, sum(1 for t in talks if t["group"] == key)) for key, label, _ in TALK_GROUPS],
        "kinds": kind_count,
        "counts": {key: sum(1 for t in talks if t["group"] == key) for key, _, _ in TALK_GROUPS},
    }
    talk_highlights = [t for t in talks if t.get("kind") in ("plenary", "keynote")]
    talk_strip = []
    if talks:
        ty = defaultdict(Counter)
        for t in talks:
            ty[t["year"]][t["group"]] += 1
        for y in range(min(ty), current_year + 1):
            c = ty.get(y, Counter())
            talk_strip.append({"year": y, "total": sum(c.values()),
                               "parts": [(key, c[key]) for key, _, _ in TALK_GROUPS if c.get(key)]})
    talk_strip_max = max([r["total"] for r in talk_strip] or [1])

    # Service: single evaluations by kind (newest first) and a per-year chart by group
    kind_group = {k: g for k, _, g, _ in SERVICE_KINDS}
    acts = sorted(service.get("activities") or [], key=lambda a: -int(a.get("date") or 0))
    for a in acts:
        if a.get("kind") not in kind_group or a.get("group") != kind_group.get(a.get("kind")):
            problems.append(f"Unknown or mismatched service kind/group in service.yaml: {a.get('what')!r}")
    service_lists = [{"key": k, "label": label, "group": g, "note": note,
                      "items": [a for a in acts if a.get("kind") == k]} for k, label, g, note in SERVICE_KINDS]
    service_counts = {key: sum(1 for a in acts if a.get("group") == key) for key, _ in SERVICE_GROUPS}
    service_strip = []
    if acts:
        sy = defaultdict(Counter)
        for a in acts:
            if a.get("date"):
                sy[int(a["date"])][a["group"]] += 1
        for y in range(min(sy), current_year + 1):
            c = sy.get(y, Counter())
            service_strip.append({"year": y, "total": sum(c.values()),
                                  "parts": [(key, c[key]) for key, _ in SERVICE_GROUPS if c.get(key)]})
    service_strip_max = max([r["total"] for r in service_strip] or [1])

    stats = {
        "metrics_updated": fmt_date(metrics["updated"]) if metrics.get("updated") else None,
        "scholar_as_of": fmt_date(scholar["updated"]) if scholar.get("updated") else None,
        "cited": sum(1 for p in pubs if p["m"].get("citations")),
        "with_preprint": sum(1 for p in pubs if p["preprints"]),
        "total": len(pubs),
        "peer": len(peer),
        "first_year": min(years) if years else None,
        "counts": Counter(p["type"] for p in pubs),
    }

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["date"] = fmt_date
    env.filters["day"] = fmt_day

    import re as _re

    def linkify(text, root=""):
        """Escape text and turn [link text](url) into links. A url of the
        form site:research/#space points to a page of this site."""
        out, pos = [], 0
        for m in _re.finditer(r"\[([^\]]+)\]\(([^)\s]+)\)", text):
            url = m.group(2)
            if url.startswith("site:"):
                path, _, frag = url[5:].partition("#")
                url = root + link(path) + ("#" + frag if frag else "")
            out.append(str(escape(text[pos:m.start()])))
            out.append(f'<a href="{escape(url)}">{escape(m.group(1))}</a>')
            pos = m.end()
        out.append(str(escape(text[pos:])))
        return Markup("".join(out))

    def linked(text, url):
        """Text as a link when a url is given, plain (escaped) otherwise."""
        return Markup(f'<a href="{escape(url)}">{escape(text)}</a>') if url else escape(text)

    env.filters["linkify"] = linkify
    env.filters["linked"] = linked
    import hashlib

    def asset(path):
        """Static file URL with a content hash, so browsers fetch the new
        version as soon as the file changes instead of using a cached copy."""
        f = ROOT / "static" / path
        h = hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"
        return f"{path}?v={h}"

    env.globals.update(pub=pub, type_labels=TYPE_LABELS, type_short=TYPE_SHORT, asset=asset,
                       talk_group_labels={k: l for k, l, _ in TALK_GROUPS})

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "static", OUT, dirs_exist_ok=True)

    def link(target):
        """Directory-style links on the live site; explicit index.html in
        preview builds, where the host does not resolve folders."""
        target = target.replace("index.html", "")
        if preview and (target == "" or target.endswith("/")):
            return target + "index.html"
        return target

    env.globals["link"] = link
    path_of = {label: path for path, _, label in PAGES}
    # (link, page label, text shown in the menu)
    nav = [(link(path_of[label]), label, MENU_TEXT.get(label, label)) for label in MENU]
    for path, label, after in EXTRA_PAGES:
        if after is None:
            continue
        i = next(k for k, (_, l, _) in enumerate(nav) if l == after)
        nav.insert(i + 1, (link(path), label, label))

    def tabs_for(label):
        """The tabs under the title of a page grouped under a menu item: (link, text, is this page)."""
        menu = SECTION_OF.get(label)
        if menu not in SECTIONS:
            return None
        return [(link(path_of[l]), text, l == label) for l, text in SECTIONS[menu]]
    # the commit this build comes from, shown in every footer: a reader who sees an older page can tell
    import subprocess
    try:
        revision = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        revision = "local"
    ctx = dict(profile=profile, about=about, research=research, funding=funding, gradflex=gradflex, archerfish=archerfish, explore=explore, teaching=teaching,
               news=news, pubs=pubs, pub_groups=pub_groups, selected=selected,
               years=years, stats=stats, current_roles=current_roles, people_groups=people_groups, visiting_scientists=visiting_scientists,
               approach=approach, review_chart=review_chart, review_max=review_max, papers_in_span=papers_in_span, review_ratio=review_ratio, ratio_max=ratio_max, group_news=group_news, nav=nav, visuals=visuals, pub_strip=pub_strip, pub_strip_max=pub_strip_max,
               talks=talks, talks_intro=talks_doc.get("intro"), talk_years=talk_years, talk_stats=talk_stats, talk_highlights=talk_highlights,
               talk_strip=talk_strip, talk_strip_max=talk_strip_max,
               supervision=supervision,
               service=service, service_lists=service_lists, service_counts=service_counts, service_total=len(acts),
               service_strip=service_strip, service_strip_max=service_strip_max, service_groups=SERVICE_GROUPS,
               built=today.isoformat(), built_human=fmt_date(today.isoformat()), revision=revision,
               current_year=current_year, site_url=SITE_URL, preview=preview)

    for path, template, label in PAGES:
        depth = path.count("/")
        html = env.get_template(template).render(
            **ctx, page=label, section=SECTION_OF.get(label, label), tabs=tabs_for(label),
            section_text=MENU_TEXT.get(SECTION_OF.get(label, label), SECTION_OF.get(label, label)),
            root="../" * depth, path=path.replace("index.html", ""))
        target = OUT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    # main menu inside the pages built outside the templates
    for path, label, _ in EXTRA_PAGES:
        f = OUT / path
        if not f.exists():
            problems.append(f"{path} missing: run python3 ddm/build.py")
            continue
        html = f.read_text(encoding="utf-8")
        if "<!--SITE-NAV-->" not in html:
            problems.append(f"{path} has no menu marker")
            continue
        root = "../" * path.count("/")
        menu = SECTION_OF.get(label, label)
        items = "\n".join(f'        <li><a href="{root}{href}"'
                          + (' aria-current="page"' if lab == label else ' aria-current="true"' if lab == menu else "")
                          + f">{text}</a></li>" for href, lab, text in nav if lab != "Home")
        html = html.replace("<!--SITE-NAV-->", items)
        # the same versioned style sheet as the template pages, and the revision in the head and the footer
        html = html.replace('css/fonts.css"', asset("css/fonts.css") + '"')
        html = html.replace('<meta name="viewport"', f'<meta name="revision" content="{revision} {today.isoformat()}">\n<meta name="viewport"', 1)
        if html.count("</div></footer>") == 1:
            html = html.replace("</div></footer>", f' <span class="rev">Revision {revision}, built {fmt_date(today.isoformat())}.</span></div></footer>')
        else:
            problems.append(f"{path}: footer not found for the revision")
        f.write_text(html, encoding="utf-8")

    (OUT / "404.html").write_text(env.get_template("404.html").render(
        **ctx, page="Not found", root="/", path="404"), encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    urls = "".join(f"<url><loc>{SITE_URL}/{p.replace('index.html', '')}</loc>"
                   f"<lastmod>{today.isoformat()}</lastmod></url>" for p in [p for p, _, _ in PAGES] + [p for p, _, _ in EXTRA_PAGES])
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')

    for msg in problems:
        print("WARNING:", msg)
    print(f"built {len(PAGES)} pages into {OUT} ({len(pubs)} publications)")
    return 1 if (check and problems) else 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv, preview="--preview" in sys.argv))
