#!/usr/bin/env python3
# ============================================================
# EPISTEMEND — static site generator
# The published record of Vince Gonzalez, academic home.
# F-Keys Creative LLC | www.f-keys.com
# ------------------------------------------------------------
# WORKFLOW STACK
#   1. shell()   — running head + board + leaf, written once
#   2. landing   — the Voynich alphabet, the author, the contents
#      voynich   — the alphabet, the picture maker, every sign
#   3. papers    — read from papers/papers.json, grouped
#   4. paper     — one page per paper, from papers/pages.json
#   5. programs / measurement / record / cv — content as data
#   6. main()    — writes index.html and one folder per section
#
# No typeface, script or tracker is fetched from another server.
# Run:  py -3 build.py
# ============================================================

import html
import json
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, ValueError):
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
ORCID = "0009-0005-3640-014X"
NAME = "Vince Gonzalez"

# (label, href, menu-key, gloss in the contents list)
MENU = [
    ("Epistemend", "/", "home", ""),
    ("Voynich", "/voynich/", "voynich", "An alphabet for a book nobody can read"),
    ("Papers", "/papers/", "papers", "The deposited work"),
    ("Programs", "/programs/", "programs", "The research behind the papers"),
    ("Measurement", "/measurement/", "measurement", "What the platform actually does"),
    ("Record", "/record/", "record", "Where the work is indexed"),
    ("CV", "/cv/", "cv", "Curriculum Vitæ"),
]


def esc(s):
    return html.escape(s or "", quote=True)


# The mark: a rubricator's lozenge, red and gold.
MARK_SVG = (
    '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">'
    '<path d="M10 1 L19 10 L10 19 L1 10 Z" fill="#8f2113" stroke="#c8983a" '
    'stroke-width="1.6"/><path d="M10 6.2 L13.8 10 L10 13.8 L6.2 10 Z" '
    'fill="#c8983a"/></svg>')


def runhead(active):
    def current(key):
        return ' aria-current="page"' if key == active else ""
    links = ['    <a href="%s"%s>%s</a>' % (href, current(key), esc(label))
             for label, href, key, _ in MENU[1:]]
    return ('<header class="runhead">\n'
            '  <a class="home" href="/"%s>%sEpistemend</a>\n'
            '  <nav aria-label="Main">\n%s\n  </nav>\n'
            '</header>' % (current("home"), MARK_SVG, "\n".join(links)))


def shell(title, desc, active, body, noindex=False, path=None, head=""):
    robots = ("noindex, nofollow, noarchive" if noindex
              else "index, follow")
    canon = "https://epistemend.org%s" % (
        path or dict((k, h) for _, h, k, _ in MENU).get(active, "/"))
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s</title>
<meta name="description" content="%s">
<meta name="author" content="Vince Gonzalez">
<meta name="robots" content="%s">
<link rel="canonical" href="%s">
<link rel="stylesheet" href="/assets/vellum.css">
%s</head>
<body>
%s
<main class="opening">
%s
</main>
</body>
</html>
""" % (esc(title), esc(desc), robots, canon, head, runhead(active), body)


def leaf(label, inner):
    return ('<section class="leaf" aria-label="%s">\n'
            '<span class="prick" aria-hidden="true"></span>\n%s\n'
            '</section>') % (esc(label), inner)


# Wraps the paragraph that opens with the decorated initial.
def initial(cls, text):
    return ('<div class="hang"><span class="flourish" aria-hidden="true"></span>'
            '<p class="%s initial">%s</p></div>' % (cls, text))


def back(extra=""):
    return ('<p class="back">%sThe business &mdash; software, websites and the '
            'tools that check them &mdash; is at '
            '<a href="https://f-keys.com" rel="noopener">f-keys.com</a>.</p>'
            % extra)


# ------------------------------------------------------------ voynich
GVA_LINE = "tal ar am c'car otar al89"
GVA_FONT = "https://github.com/vince-gonzalez/gonzaleph"
GVA_DOI = "10.5281/zenodo.25425095"
VOYNICH_JS = '<script src="/assets/voynich.js" defer></script>\n'


def voynich_page():
    """The alphabet: the picture maker, then every sign from signs.tsv."""
    with open(os.path.join(ROOT, "voynich", "signs.tsv"), encoding="utf-8") as f:
        rows = [line.rstrip("\r\n").split("\t") for line in f][1:]
    families, order = {}, []
    for _symbol, name, family, keys in rows:
        if family not in families:
            families[family] = []
            order.append(family)
        families[family].append(
            '<li><span class="gz" aria-hidden="true">%s</span>'
            '<span class="n">%s</span><code>%s</code></li>'
            % (esc(keys), esc(name), esc(keys)))
    tables = "\n".join('<h3>%s</h3>\n<ul class="signs">\n%s\n</ul>'
                       % (esc(fam), "\n".join(families[fam])) for fam in order)
    tries = "\n".join('<button class="btn" type="button" data-say="%s">%s</button>'
                      % (esc(t), esc(t)) for t in
                      ("hello world", "not a recipe", "send help"))
    inner = """<div class="doc">
<p class="kicker">The Gonzalez Voynich Alphabet</p>
<h1>Write in the script nobody can read</h1>
<div id="vgift" hidden>
<p>Someone wrote you this.</p>
<button class="btn main" id="vreveal" type="button">What does it say?</button>
</div>
<div class="maker">
%s
<label for="vtext">Your words</label>
<textarea id="vtext" rows="2" maxlength="140" spellcheck="false"></textarea>
<div class="vrow"><span class="try">Or try</span>
%s
</div>
</div>
<canvas id="vpic" width="1200" height="675" role="img" aria-label="A line of Voynich signs."></canvas>
<div class="maker">
<div class="vrow">
<button class="btn main" id="vcopy" type="button">Copy picture</button>
<button class="btn" id="vshare" type="button" hidden>Share picture</button>
<button class="btn" id="vsave" type="button">Save picture</button>
<button class="btn" id="vpost" type="button">Open a post on X</button>
<button class="btn" id="valt" type="button">Copy image description</button>
</div>
<div class="vrow">
<label><input type="checkbox" id="vdark"> Dark picture</label>
<label><input type="checkbox" id="vexact"> Type exact signs</label>
</div>
</div>
<p id="vsay" role="status"></p>
<p class="note">This spells your words by shape. It is not a translation.
Nobody has a confirmed one. The letters b, d and w, and the figures 0, 1 and 6, have no key
of their own, so they borrow the nearest shape. Nothing you type is sent to this
site or stored.</p>

<h2>What it is</h2>
<p>The Voynich manuscript (Yale University, Beinecke MS&nbsp;408) is written in a
script that has not been read. Anyone who wants to write about it needs a way to
name its signs, type them and print them. The alphabet does those three things.
Each of its 87 signs is named by the pen strokes it is made of, and typed with
the key it looks most like. It takes no position on what the signs stand for.</p>
<nav class="jump" aria-label="Get the alphabet">
<a href="/papers/gonzalez-voynich-alphabet/">The paper</a>
<a href="%s" rel="noopener">The free font, Gonzaleph</a>
<a href="/voynich/signs.tsv">The sign table</a>
<a href="https://doi.org/%s" rel="noopener">DOI: %s</a>
</nav>

<h2>The 87 signs</h2>
<p>Each sign, its name, and what to type with &ldquo;Type exact signs&rdquo; on,
or in any program with the font installed.</p>
%s
<p class="note">The font is under the <a href="/voynich/OFL.txt">SIL Open Font
License 1.1</a>. The tables are CC&nbsp;BY&nbsp;4.0.</p>
%s
</div>""" % (initial("intro", "Type anything. The page draws it in the signs of "
                     "the Voynich manuscript, as a picture you can post anywhere."),
             tries, GVA_FONT, GVA_DOI, GVA_DOI, tables, back())
    return shell("Write in Voynich — the Gonzalez Voynich Alphabet",
                 "Type anything and get it drawn in the signs of the Voynich "
                 "manuscript. 87 signs named by their pen strokes, a free font, "
                 "and no claim about what any of them mean.",
                 "voynich", leaf("The Gonzalez Voynich Alphabet", inner),
                 head=VOYNICH_JS + CARD)


# The preview a shared link shows.
CARD = """<meta property="og:title" content="Write in the script nobody can read">
<meta property="og:description" content="Type anything. Get it drawn in the signs of the Voynich manuscript.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://epistemend.org/voynich/">
<meta property="og:image" content="https://epistemend.org/assets/voynich-card.png">
<meta property="og:image:alt" content="A line of Voynich signs on vellum.">
<meta name="twitter:card" content="summary_large_image">
"""


# ------------------------------------------------------------ landing
def landing():
    contents = "\n".join(
        '<li><a href="%s"><span class="k">%s</span><span class="g">%s</span></a></li>'
        % (href, esc(label), esc(gloss)) for label, href, _key, gloss in MENU[1:])
    feature = leaf("The Gonzalez Voynich Alphabet", """<div class="doc">
<p class="kicker">The Gonzalez Voynich Alphabet</p>
<h2 class="feature">An alphabet for a book nobody can read</h2>
<p class="specimen gz" id="vshow" aria-hidden="true">%s</p>
%s
<form class="vform" id="vgate" action="/voynich/">
<label for="vname">Write your name in it</label>
<input id="vname" type="text" maxlength="140" autocomplete="off" spellcheck="false">
<button class="btn main" type="submit">Make the picture</button>
</form>
<nav class="jump" aria-label="The alphabet">
<a href="/voynich/">The alphabet</a>
<a href="/papers/gonzalez-voynich-alphabet/">The paper</a>
<a href="%s" rel="noopener">The free font</a>
</nav>
</div>""" % (esc(GVA_LINE), initial("lede", """The Voynich manuscript is about six
hundred years old, and no one has read a word of it. This alphabet gives each of
its signs a name and a key. It has 87 signs, named by their pen strokes, and no
sound or meaning is claimed for any of them."""), GVA_FONT))
    body = feature + "\n" + leaf("About the Author", """<div class="doc">
<p class="kicker">About the Author</p>
<h1>Vince Gonzalez</h1>
<p class="by">Independent researcher &middot;
<a href="https://orcid.org/%s" rel="noopener">ORCID&nbsp;%s</a></p>
%s
<p>It runs from the axioms a formal proof spends &mdash;
measured from the source rather than assumed &mdash; through machine-checked
bounds in discrete geometry, to a formal account of testimony, the colour
science behind accessible vision tests, and the signs of the Voynich
manuscript. The papers are open access and every
one carries a DOI; the tools that produced them are public.</p>
<h2>Contents</h2>
<ul class="contents">
%s
</ul>
%s
</div>""" % (ORCID, ORCID, initial("lede", """Most of the work asks one question:
<em>what does a claim actually rest on, and does the record agree with
itself?</em>"""), contents, back()))
    return shell("Epistemend — the published record",
                 "The published research of Vince Gonzalez: axiom dependence in "
                 "formal mathematics, certified bounds in discrete geometry, formal "
                 "epistemology, colour-vision methodology, and the Gonzalez Voynich "
                 "Alphabet. Open access, every work with a DOI.",
                 "home", body, head=VOYNICH_JS)


# ------------------------------------------------------------ papers
def papers_page():
    with open(os.path.join(ROOT, "papers", "papers.json"), encoding="utf-8") as f:
        data = json.load(f)
    groups = data["groups"]
    total = sum(len(g["entries"]) for g in groups)
    with_doi = sum(1 for g in groups for e in g["entries"] if e.get("doi"))
    doi_line = ("every one open access, every one with a DOI"
                if with_doi == total
                else "open access; %d of %d carry a DOI" % (with_doi, total))

    def sort_entries(entries):
        return sorted(entries, key=lambda e: (e.get("date") or ""), reverse=True)

    out = [
        '<div class="doc">',
        '<p class="kicker">Papers</p>',
        '<h1>The deposited work</h1>',
        initial("intro", '%s. Full texts are served from this domain where they '
        'live here, and otherwise resolve to Zenodo. Most recent first within each '
        'group.' % (doi_line[0].upper() + doi_line[1:])),
        '<p class="by">%s &middot; '
        '<a href="https://orcid.org/%s" rel="noopener">ORCID %s</a> &middot; '
        'the tooling is at <a href="https://f-keys.com/gonzalgo/" rel="noopener">gonzalgo</a></p>'
        % (esc(NAME), ORCID, ORCID),
    ]
    for g in groups:
        out.append('<h2>%s <span class="count">%d</span></h2>'
                   % (esc(g["title"]), len(g["entries"])))
        if g.get("note"):
            out.append('<p class="note">%s</p>' % esc(g["note"]))
        for e in sort_entries(g["entries"]):
            meta = " &middot; ".join(esc(x) for x in (e.get("date"), e.get("kind")) if x)
            linkbits = []
            for l in (e.get("links") or []):
                rel = ' rel="noopener"' if l["href"].startswith("http") else ""
                linkbits.append('<a href="%s"%s>%s</a>' % (esc(l["href"]), rel, esc(l["label"])))
            links = " &middot; ".join(linkbits)
            out.append('<h3><a href="%s">%s</a></h3>' % (esc(e["url"]), esc(e["title"])))
            if meta:
                out.append('<p class="meta">%s</p>' % meta)
            if e.get("abstract"):
                out.append('<p class="abs">%s</p>' % esc(e["abstract"]))
            if links:
                out.append('<p class="links">%s</p>' % links)
        out.append("")
    out.append(back())
    out.append("</div>")
    inner = "\n".join(out)
    return shell("Papers — Epistemend",
                 "Deposited works by Vince Gonzalez: axiom dependence, discrete "
                 "geometry, formal epistemology, the Modulign standard, colour "
                 "vision. Open access, every one with a DOI.",
                 "papers", leaf("Papers", inner))


# ------------------------------------------------------------ one paper
def paper_pages():
    """One page per paper whose link in the index stays on this site.

    papers/pages.json holds the title, byline, abstract and citation as
    finished HTML. They are the deposited text: written out as they are,
    never escaped again, trimmed or reworded here.
    """
    with open(os.path.join(ROOT, "papers", "papers.json"), encoding="utf-8") as f:
        entries = [e for g in json.load(f)["groups"] for e in g["entries"]]
    with open(os.path.join(ROOT, "papers", "pages.json"), encoding="utf-8") as f:
        pages = json.load(f)
    # A missing page stops the build, so the index cannot list a dead link.
    return [("papers/%s/index.html" % e["slug"], paper_page(e["slug"], pages[e["slug"]]))
            for e in entries if e["url"].startswith("/")]


def paper_page(slug, p):
    path = "/papers/%s/" % slug
    get = []
    if p.get("pdf"):
        get.append('<a href="%s">Read the PDF</a>' % esc(p["pdf"]))
    get.append('<a href="https://doi.org/%s" rel="noopener">DOI: %s</a>'
               % (esc(p["doi"]), esc(p["doi"])))
    get.append('<a href="/papers/">All papers</a>')
    also = ('<p class="by">%s</p>\n' % p["also"]) if p.get("also") else ""
    inner = ('<div class="doc paper">\n'
             '<h1>%s</h1>\n'
             '<p class="by">%s</p>\n%s'
             '<nav class="jump" aria-label="This paper">\n%s\n</nav>\n'
             '<h2>Abstract</h2>\n%s\n'
             '<h2>Cite it</h2>\n<pre>%s</pre>\n%s\n</div>'
             % (p["title"], p["byline"], also, "\n".join(get),
                p["abstract"], p["cite"], back()))

    url = "https://epistemend.org" + path
    ld = dict(p["ld"])
    ld["@id"] = ld["url"] = url
    ld["isPartOf"] = {"@type": "Collection", "name": "Epistemend papers",
                      "url": "https://epistemend.org/papers/"}
    if p.get("pdf"):
        ld["encoding"] = {"@type": "MediaObject",
                          "contentUrl": "https://epistemend.org" + p["pdf"],
                          "encodingFormat": "application/pdf"}
    head = ('<script type="application/ld+json">\n%s\n</script>\n'
            % json.dumps(ld, ensure_ascii=False, indent=2).replace("</", "<\\/"))
    title = html.unescape(p["title"])
    return shell(title + " — Vince Gonzalez", p["description"], "papers",
                 leaf(title, inner), path=path, head=head)


# ------------------------------------------------------------ programs
PROGRAMS = [
    ("Axiom hygiene", """
<p>A proof assistant records what a theorem <em>reaches</em>, not what it
<em>needs</em>. The axiom-hygiene program measures the difference &mdash; what a
machine-checked result actually rests on, read from the source rather than
assumed &mdash; and removes the assumptions a theorem was paying for and did not
use.</p>
<p>The dominator analysis over 766,564 constants found that reachability
overstates responsibility by up to 58&times;, and that 60.1% of classically
dependent theorems have no single constant responsible for the dependence at
all. In Lean's Mathlib the removable classical dependence has a measured ceiling
of 13.1%, and an avoidable classical dependency sits inside <code>omega</code>
itself.</p>
<p>The instrument is <a href="https://f-keys.com/gonzalgo/" rel="noopener">gonzalgo</a>,
an axiom-provenance auditor for Lean 4 and Metamath; the repairs it finds are
contributed upstream.</p>
"""),
    ("set.mm contributions", """
<p>Where the analysis finds an avoidable axiom use, the construction half writes
the replacement proof and verifies it. Those repairs are merged into
<a href="https://github.com/metamath/set.mm" rel="noopener">metamath/set.mm</a>
and the Metamath executable, removing a dependence rather than only reporting
it.</p>
"""),
    ("Certified bounds in discrete geometry", """
<p>Machine-checked upper and lower bounds for covering, packing and opacity
problems &mdash; results where a published bound has to survive someone
re-running it on different hardware. The arithmetic is carried in a certified
enclosure rather than a float, so a computed inequality becomes a proof. The
deposited results include a certified upper bound for the Fejes T&oacute;th
point-goalie problem at n = 4 and the maximality of the added-vector codes in
the Cohn&ndash;Li kissing construction.</p>
"""),
    ("Integer sequences (OEIS)", """
<p>Sequences contributed to the On-Line Encyclopedia of Integer Sequences under
the name Vincent Gonzalez: <a href="https://oeis.org/A398262" rel="noopener">A398262</a>
published, with A398309 and A398310 in review, each linked to the paper it comes
from.</p>
"""),
    ("The Kernel Index", """
<p>A standing, machine-readable measurement of what fourteen formal libraries
across six foundations rest on &mdash; recomputed rather than quoted, and
published CC&nbsp;BY so the numbers can be checked against the libraries
themselves.</p>
"""),
]


def programs_page():
    out = ['<div class="doc">',
           '<p class="kicker">Programs</p>',
           '<h1>The research behind the papers</h1>',
           initial("intro", 'Each paper comes out of a standing program. These are '
           'the questions the work keeps returning to, and the tools built to '
           'answer them.'),
           '<p class="by">%s &middot; '
           '<a href="https://orcid.org/%s" rel="noopener">ORCID %s</a></p>'
           % (esc(NAME), ORCID, ORCID)]
    for title, html_body in PROGRAMS:
        out.append('<h2>%s</h2>' % esc(title))
        out.append(html_body.strip())
    out.append(back())
    out.append("</div>")
    return shell("Programs — Epistemend",
                 "Research programs by Vince Gonzalez: axiom hygiene, set.mm "
                 "contributions, certified bounds in discrete geometry, integer "
                 "sequences, the Kernel Index.",
                 "programs", leaf("Programs", "\n".join(out)))


# ------------------------------------------------------------ measurement
BENCHES = [
    ("kv-bench", "https://github.com/vince-gonzalez/kv-bench",
     "Cross-region staleness in Cloudflare Workers KV: how long a read keeps "
     "serving the old value after a write, and how that window scales with the "
     "cacheTtl you set. Timed from a clock outside the edge, reproducible, and "
     "archived with a DOI."),
    ("d1-replica-bench", "https://github.com/vince-gonzalez/d1-replica-bench",
     "Read-replica lag in Cloudflare D1: after a primary write, how long a "
     "replica in another region can still answer stale. Sub-round-trip in "
     "practice &mdash; and the finding that replicas are traffic-provisioned, not "
     "toggle-provisioned, published alongside the poll-scheduling correction that "
     "got there."),
    ("locationhint-bench", "https://github.com/vince-gonzalez/locationhint-bench",
     "Where a Durable Object actually lands when you ask for a region. Three of "
     "the documented location hints never reach their named region; placement is "
     "verified by trace rather than assumed."),
    ("d1bench", "https://github.com/vince-gonzalez/d1bench",
     "Which D1 bulk-write strategy wins, and which limit stops you first. A single "
     "<code>batch()</code> took 150,000 statements without refusal &mdash; the real "
     "ceiling is a thirty-second time budget, not a statement count &mdash; and "
     "literal SQL runs 2.7&times; faster at 64 columns until a row passes the "
     "statement-length limit and it stops being expressible at all. The upstream "
     "documentation was corrected from this measurement."),
    ("plateaudit", "https://github.com/vince-gonzalez/plateaudit",
     "Measuring pseudoisochromatic colour-vision plates from the stimulus a "
     "browser actually delivers, rather than the one the generator intended."),
]


def measurement_page():
    out = ['<div class="doc">',
           '<p class="kicker">Measurement</p>',
           '<h1>What the platform actually does</h1>',
           initial("intro", 'Documentation describes the limits one at a time and '
           'does not say how they interact. These harnesses measure the behaviour '
           'from outside and publish the raw data &mdash; the reproducible half of '
           'the research.'),
           '<p class="by">%s &middot; '
           '<a href="https://orcid.org/%s" rel="noopener">ORCID %s</a></p>'
           % (esc(NAME), ORCID, ORCID)]
    for name, url, blurb in BENCHES:
        out.append('<h3><a href="%s" rel="noopener">%s</a></h3>' % (esc(url), esc(name)))
        out.append('<p class="abs">%s</p>' % blurb)
    out.append(back())
    out.append("</div>")
    return shell("Measurement — Epistemend",
                 "Platform-measurement harnesses by Vince Gonzalez: Cloudflare KV "
                 "staleness, D1 replica lag and write ceilings, Durable Object "
                 "placement, colour-plate delivery.",
                 "measurement", leaf("Measurement", "\n".join(out)))


# ------------------------------------------------------------ record
RECORD = [
    ("ORCID", "https://orcid.org/" + ORCID, "0009-0005-3640-014X",
     "The canonical identifier; every deposit is claimed here."),
    ("OpenAlex", "https://openalex.org/works?filter=author.orcid:" + ORCID,
     "author works", "The works as an open bibliographic index records them."),
    ("Zenodo", "https://zenodo.org/search?q=orcid:" + ORCID,
     "deposits", "Where the full texts live, each immutable with a DOI."),
    ("OEIS", "https://oeis.org/search?q=Vincent+Gonzalez",
     "Vincent Gonzalez", "Contributed integer sequences."),
    ("Scholia", "https://scholia.toolforge.org/author/Q140936504",
     "author profile", "A live, auto-generated profile built from Wikidata."),
]


def record_page():
    rows = []
    for label, url, linklabel, note in RECORD:
        rows.append('<li><span class="k">%s</span><span>'
                    '<a href="%s" rel="noopener">%s</a> &mdash; %s</span></li>'
                    % (esc(label), esc(url), esc(linklabel), esc(note)))
    inner = ('<div class="doc">'
             '<p class="kicker">The record</p>'
             '<h1>Where the work is indexed</h1>'
             '%s'
             '<ul class="reclist">%s</ul>%s</div>'
             % (initial("intro", 'One identity, resolved across the places the work '
             'lives. Nothing here is a claim this site makes about itself &mdash; '
             'each is an outside index you can check.'),
                "".join(rows), back()))
    return shell("The Record — Epistemend",
                 "Vince Gonzalez across ORCID, OpenAlex, Zenodo, OEIS and Wikidata "
                 "/ Scholia.",
                 "record", leaf("The Record", inner))


# ------------------------------------------------------------ cv (academic)
def cv_page():
    inner = """<div class="doc">
<div class="banner">Academic CV. Unlisted: search engines are asked not to index
or follow it. Share the URL directly. Contact is on request through
<a href="https://f-keys.com/contact.html" rel="noopener">f-keys.com/contact</a>.</div>
<p class="kicker">Curriculum Vit&aelig;</p>
<h1>Vince Gonzalez</h1>
<p class="by">Independent researcher &middot; formal methods, discrete geometry,
formal epistemology &middot;
<a href="https://orcid.org/%s" rel="noopener">ORCID %s</a></p>

<h2>Research</h2>
<ul>
<li><strong>Formal methods.</strong> Axiom provenance for Lean&nbsp;4 and Metamath:
separating what a theorem states from what its proof consumes, measured across
libraries, with the avoidable dependencies removed upstream.</li>
<li><strong>Discrete geometry.</strong> Certified upper and lower bounds for
covering, packing and opacity problems, carried in exact and interval arithmetic
so a computed inequality becomes a proof.</li>
<li><strong>Formal epistemology.</strong> Formal accounts of testimony,
attestation and the admissibility of machine-generated evidence; the Modulign
dimensional-address standard and its application to law and regulation.</li>
<li><strong>Colour-vision methodology.</strong> Reproducible pseudoisochromatic
plate generation and recovery, with a published off-axis palette limitation
reported rather than corrected silently
(<a href="https://doi.org/10.5281/zenodo.21310578" rel="noopener">DOI
10.5281/zenodo.21310578</a>).</li>
</ul>

<h2>Publications</h2>
<p>Open access, every one with a DOI. The full record is in
<a href="/papers/">Papers</a>; integer sequences are in
<a href="/programs/">Programs</a>.</p>

<h2>Education</h2>
<p>Ohio University &mdash; B.A., Pre-Law Philosophy, Minor in History, 2012.
Gateway Scholarship Award.</p>

<h2>Technical</h2>
<ul>
<li><strong>Languages.</strong> JavaScript, Python, C#/.NET, SQL, GLSL, HTML, CSS.</li>
<li><strong>Formal &amp; AI.</strong> Lean&nbsp;4 proof auditing, Metamath, local
LLM deployment, evaluation pipelines.</li>
<li><strong>Infrastructure.</strong> Git/GitHub, GitHub Actions and Pages,
Cloudflare (DNS, CDN, Pages, Workers, D1), Linux, SSH.</li>
<li><strong>Frontend &amp; docs.</strong> WCAG&nbsp;2.2 AA, responsive design,
WebGL and Canvas, Schema.org, DOI publication.</li>
</ul>
%s</div>""" % (ORCID, ORCID, back())
    return shell("Academic CV — Epistemend",
                 "Academic CV of Vince Gonzalez: formal methods, discrete geometry, "
                 "formal epistemology, colour-vision methodology.",
                 "cv", leaf("Curriculum Vitæ", inner), noindex=True)


# ------------------------------------------------------------ main
def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    # Write LF; Pages serves either, and a stable newline keeps diffs honest.
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    return len(content)


def main():
    pages = [
        ("index.html", landing()),
        ("voynich/index.html", voynich_page()),
        ("papers/index.html", papers_page()),
        ("programs/index.html", programs_page()),
        ("measurement/index.html", measurement_page()),
        ("record/index.html", record_page()),
        ("cv/index.html", cv_page()),
    ] + paper_pages()
    for path, content in pages:
        n = write(path, content)
        print("wrote %-24s %6d bytes" % (path, n))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
