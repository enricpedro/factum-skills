#!/usr/bin/env python3
"""Measure the fetched channel and render the reviewer screen as one self-contained HTML file.

Usage
  build_view.py facts  channel.json [--out facts.json]
  build_view.py render channel.json review.json --out reviewer-view.html [--dir DIR]
  build_view.py --selftest

`channel.json` comes from fetch_channel.py (thumbnails and avatar are read from the same folder, or
from --dir, and embedded in the page, so the HTML makes no request when opened).

`facts` prints plain counts and measurements, with no bands, no scores and no verdicts, so that the
model writing review.json quotes numbers instead of impressions.

`review.json` is written by the model (everything not in `channel.json`). Format:

  {
    "lang": "en",                          language of the answers (html lang attribute)
    "policy": "Generic or repetitive content",   the policy under review; required
    "policy_note": "optional one line",    shown under the policy in the policy panel
    "summary": "What the assistant says before the first question (patent claim 6): 2 to 4 sentences.",
    "answers": [                           exactly these 7 ids, any order; each answer is plain text,
      {"id": "about",       "a": "...", "based_on": ["id:VIDEOID", "transcripts of N1-N5", "channel description"]},
      {"id": "last5",       "a": "optional extra sentence; the five titles are added from the data"},
      {"id": "interaction", "a": "...must say there is no public definition...", "based_on": [...]},
      {"id": "themes",      "a": "...", "based_on": [...]},
      {"id": "kids",        "a": "...", "based_on": [...]},
      {"id": "ads",         "a": "...", "based_on": [...]},
      {"id": "profanity",   "a": "...", "based_on": [...]}
    ],
    "follow_ups": [{"q": "...", "a": "...", "based_on": [...]}],     optional
    "external": {                          the "Include external information" box
      "enabled": false,                    default false, as in the patent. When true also give:
      "platform_topic": "...", "external_topic": "...",
      "identity": "found" | "not found" | "unclear",
      "topics": "match" | "differ" | "unclear",
      "summary": "...", "sources": [{"title": "...", "url": "...", "says": "..."}]
    },
    "account": {                           only what the owner told you; null or missing = "Not provided"
      "other_channels": null, "notices": null, "country": null, "created": null,
      "last_activity": null, "language": null
    },
    "history": null,                       past review sessions or review emails the owner mentioned
    "noticed": [                           the skill's own read; no score, no verdict
      {"text": "4 of the last 5 titles open with the same words.", "evidence": ["N1 ...", "N2 ..."]}
    ]
  }

`based_on` items: "id:<video id>" renders as a chip with the video's number (N1 to N20 newest first,
P1 to P10 most viewed); anything else renders as plain text.

Standard library only. Python 3.9+.
Part of Reviewer View by Enric (x.com/enricpedro) · factumclub.com
"""

import argparse
import base64
import html
import json
import os
import re
import statistics
import sys
from collections import Counter

SITE_X = "https://x.com/enricpedro"
SITE_FACTUM = "https://factumclub.com"
FOOTER_PATENT = ("Built from Google patent US 12432420 B2. A patent shows what was filed, not what YouTube runs. "
                 "No score: the patent describes none.")

# The seven questions the patent says the assistant can pre-populate (paragraph 55), in its order.
QUESTIONS = [
    ("about", "What is this channel about?"),
    ("last5", "What are the titles of the last five videos published to this channel?"),
    ("interaction", "What is the viewer interaction score for this channel?"),
    ("themes", "What are the most common subjects or themes of videos on this channel?"),
    ("kids", "Are videos published to this channel kid-friendly?"),
    ("ads", "Are advertisements displayed with videos of this channel?"),
    ("profanity", "Do videos of this channel include profanity?"),
]
Q_IDS = [q[0] for q in QUESTIONS]

# Reviewer actions 310 (patent paragraph 47): tabs for a dashboard, policy review, insights, videos,
# internal reviewer comments, playlists; a summary of actions; an option to submit the review.
TABS = ["Dashboard", "Policy review", "Insights", "Videos", "Internal reviewer comments", "Playlists"]

STOP = set("a an and are as at be but by for from has have he her his i if in is it its me my of on or our "
           "she so that the their them then there they this to was we were what when which who will with you your "
           "de la el en y que los las un una por con para es se del al lo como mas pero sus le ya o fue".split())


# ---------------------------------------------------------------- helpers


def esc(x):
    return html.escape("" if x is None else str(x), quote=True)


def words(text):
    return re.findall(r"[\w'’]+", (text or "").lower())


def median(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


def per_k(num, views):
    if num is None or not views:
        return None
    return round(num / views * 1000, 2)


def short_num(n):
    if n is None:
        return "hidden"
    n = float(n)
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= div:
            v = n / div
            return ("%.1f%s" % (v, suf)).replace(".0" + suf, suf) if v < 100 else "%d%s" % (round(v), suf)
    return str(int(n))


def full_num(n):
    return "hidden" if n is None else "{:,}".format(int(n))


def minutes(sec):
    if not sec:
        return "?"
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)


def day(iso):
    return (iso or "")[:10] or "date unknown"


def clip(text, n):
    text = text.strip()
    return text if len(text) <= n else text[:n].rstrip() + "..."


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def shingles(ws, k):
    return {" ".join(ws[i:i + k]) for i in range(max(0, len(ws) - k + 1))}


# ---------------------------------------------------------------- facts


def compute_facts(data):
    recent = data.get("recent") or []
    popular = data.get("popular") or []
    facts = {"note": "Counts and measurements only. No bands, no scores, no verdicts. Quote them; do not grade them.",
             "sample": {"recent": len(recent), "popular": len(popular),
                        "transcripts": sum(1 for r in recent if r.get("transcript")),
                        "popular_method": data.get("popular_method")}}

    # titles
    titles = [r["title"] for r in recent]
    first2 = Counter(" ".join(words(t)[:2]) for t in titles if len(words(t)) >= 2)
    first1 = Counter(words(t)[0] for t in titles if words(t))
    grams = Counter()
    for t in titles:
        ws = [w for w in words(t)]
        seen = set()
        for n in (2, 3):
            for i in range(len(ws) - n + 1):
                g = ws[i:i + n]
                if all(w in STOP for w in g):
                    continue
                seen.add(" ".join(g))
        grams.update(seen)
    facts["titles"] = {
        "n": len(titles),
        "opening_two_words": [{"words": k, "count": v} for k, v in first2.most_common(5) if v >= 2],
        "opening_word": [{"word": k, "count": v} for k, v in first1.most_common(5) if v >= 2],
        "repeated_phrases": [{"phrase": k, "titles": v} for k, v in grams.most_common(8) if v >= 3],
        "length_chars_median": median([len(t) for t in titles]),
        "with_question_mark": sum(1 for t in titles if "?" in t),
        "with_colon_or_pipe": sum(1 for t in titles if ":" in t or "|" in t),
        "with_number": sum(1 for t in titles if re.search(r"\d", t)),
        "all_caps_words_median": median([len([w for w in t.split() if len(w) > 2 and w.isupper()]) for t in titles]),
    }

    # descriptions
    descs = [r.get("description") or "" for r in recent]
    line_count = Counter()
    for d in descs:
        for line in {l.strip() for l in d.splitlines() if len(l.strip()) >= 8}:
            line_count[line] += 1
    n = max(1, len(descs))
    facts["descriptions"] = {
        "n": len(descs),
        "chars_median": median([len(d) for d in descs]),
        "under_150_chars": sum(1 for d in descs if len(d) < 150),
        "with_links": sum(1 for d in descs if re.search(r"https?://|www\.", d)),
        "lines_in_at_least_40_percent": [{"line": l[:140], "count": c, "of": len(descs)}
                                         for l, c in line_count.most_common(8) if c / n >= 0.4],
        "first_lines_identical_to_most_common": Counter((d.splitlines() or [""])[0].strip() for d in descs).most_common(1)[0][1] if descs else 0,
    }

    # durations and cadence
    durs = [r["duration"] for r in recent if r.get("duration")]
    facts["durations_min"] = {"min": round(min(durs) / 60, 1), "median": round(statistics.median(durs) / 60, 1),
                              "max": round(max(durs) / 60, 1)} if durs else None
    dates = sorted(r["published"][:10] for r in recent if r.get("published"))
    cad = None
    if len(dates) >= 3:
        from datetime import date
        ds = [date.fromisoformat(d) for d in dates]
        gaps = [(b - a).days for a, b in zip(ds, ds[1:])]
        span = max(1, (ds[-1] - ds[0]).days)
        cad = {"first": dates[0], "last": dates[-1], "span_days": span,
               "median_gap_days": statistics.median(gaps), "max_gap_days": max(gaps),
               "uploads_per_week": round(len(ds) / span * 7, 2)}
    facts["cadence"] = cad

    # public proxies for interaction
    def rows(vs):
        return [{"id": r["id"], "title": r["title"], "views": r.get("views"), "likes": r.get("likes"),
                 "comments": r.get("comments"), "likes_per_1000_views": per_k(r.get("likes"), r.get("views")),
                 "comments_per_1000_views": per_k(r.get("comments"), r.get("views"))} for r in vs]
    rr, pp = rows(recent), rows(popular)
    facts["interaction_proxies"] = {
        "definition": "Not defined publicly. These are public stand-ins, not the patent's 'viewer interaction score'.",
        "recent_median": {"likes_per_1000_views": median([x["likes_per_1000_views"] for x in rr]),
                          "comments_per_1000_views": median([x["comments_per_1000_views"] for x in rr])},
        "popular_median": {"likes_per_1000_views": median([x["likes_per_1000_views"] for x in pp]),
                           "comments_per_1000_views": median([x["comments_per_1000_views"] for x in pp])},
        "last5": rr[:5],
    }

    # video flags that are public
    facts["video_flags"] = {
        "age_limit": dict(Counter(str(r.get("age_limit")) for r in recent + popular)),
        "languages": dict(Counter(str(r.get("language")) for r in recent)),
        "caption_kinds": dict(Counter((r.get("captions") or {}).get("kind") or "none" for r in recent)),
    }

    # transcripts
    trs = [(i, r) for i, r in enumerate(recent) if r.get("transcript")]
    tinfo = []
    tw = {}
    for i, r in trs:
        t = r["transcript"]
        ws = words(t["text"])
        tw[i] = ws
        tinfo.append({"n": "N%d" % (i + 1), "id": r["id"], "title": r["title"], "source": t["kind"], "lang": t["lang"],
                      "words": len(ws), "words_per_minute": round(len(ws) / (r["duration"] / 60), 1) if r.get("duration") else None,
                      "bleep_markers": len(re.findall(r"\[\s*_+\s*\]", t["text"])),
                      "opening_words": " ".join(t["text"].split()[:14]), "closing_words": " ".join(t["text"].split()[-14:])})
    facts["transcripts"] = tinfo
    prof = re.compile(r"\b(damn\w*|hell|shit\w*|fuck\w*|crap\w*|ass|asshole|bitch\w*|bastard|piss\w*)\b", re.I)
    facts["profanity_scan"] = {
        "scope": "English word list only, over the transcripts read. Other languages: read the transcripts.",
        "hits_per_transcript": {"N%d" % (i + 1): len(prof.findall(r["transcript"]["text"])) for i, r in trs}}
    spons = re.compile(r"sponsor|#ad\b|paid promotion|affiliate|use code|discount", re.I)
    facts["ads_hints"] = {
        "note": "YouTube's own ads cannot be seen from outside. These are only what the creator writes in public descriptions.",
        "recent_descriptions_naming_a_sponsor_or_code": sum(1 for r in recent if spons.search(r.get("description") or "")),
        "popular_descriptions_naming_a_sponsor_or_code": sum(1 for r in popular if spons.search(r.get("description") or ""))}
    pairs = []
    idx = [i for i, _ in trs]
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            sa, sb = shingles(tw[idx[a]], 5), shingles(tw[idx[b]], 5)
            if sa and sb:
                pairs.append({"a": "N%d" % (idx[a] + 1), "b": "N%d" % (idx[b] + 1),
                              "shared_5word_phrases_pct_of_smaller": round(len(sa & sb) / min(len(sa), len(sb)) * 100, 1)})
    facts["transcript_pairs"] = sorted(pairs, key=lambda p: -p["shared_5word_phrases_pct_of_smaller"])[:10]
    # phrases of 8+ words that appear in two or more transcripts
    k = 8
    where = {}
    for i in idx:
        for g in shingles(tw[i], k):
            where.setdefault(g, set()).add(i)
    shared = {g: s for g, s in where.items() if len(s) >= 2}
    phrases = []
    used = set()
    for i in idx:
        ws = tw[i]
        j = 0
        while j <= len(ws) - k:
            g = " ".join(ws[j:j + k])
            if g in shared:
                e = j + k
                while e < len(ws) and " ".join(ws[e - k + 1:e + 1]) in shared:
                    e += 1
                phrase = " ".join(ws[j:e])
                key = " ".join(ws[j:j + k])
                if key not in used:
                    used.add(key)
                    phrases.append({"phrase": phrase, "words": e - j, "in": ["N%d" % (x + 1) for x in sorted(shared[g])]})
                j = e
            else:
                j += 1
    facts["phrases_shared_between_transcripts"] = sorted(phrases, key=lambda p: -p["words"])[:8]
    return facts


# ---------------------------------------------------------------- images


def data_uri(path):
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    kind = "png" if raw[:4] == b"\x89PNG" else "jpeg"
    return "data:image/%s;base64,%s" % (kind, base64.b64encode(raw).decode("ascii"))


# ---------------------------------------------------------------- render pieces


def paras(text):
    """Plain text to <p> and <ul>; blank line splits paragraphs, lines starting '- ' make a list."""
    out = []
    for block in re.split(r"\n\s*\n", (text or "").strip()):
        lines = [l for l in block.splitlines() if l.strip()]
        if lines and all(l.lstrip().startswith("- ") for l in lines):
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % esc(l.lstrip()[2:]) for l in lines))
        elif lines:
            out.append("<p>%s</p>" % esc(" ".join(l.strip() for l in lines)))
    return "".join(out)


def na(text="Not shown outside YouTube"):
    return '<span class="na">%s</span>' % esc(text)


def row(label, value_html):
    return "<dt>%s</dt><dd>%s</dd>" % (esc(label), value_html)


def provided(value, missing="Not provided"):
    return esc(value) if value else na(missing)


def card(ref, title, body, cls=""):
    return ('<section class="card %s"><h2><span class="ref">%s</span>%s</h2>%s</section>'
            % (cls, esc(ref), esc(title), body))


def channel_card(ch, recent, popular):
    avatar = ch.get("_avatar")
    img = '<img class="avatar" src="%s" alt="">' % avatar if avatar else '<div class="avatar ph"></div>'
    ages = Counter(r.get("age_limit") for r in recent + popular)
    if ages and set(ages) <= {0, None}:
        age = "None restricted (%d videos read)" % (len(recent) + len(popular))
    elif ages:
        age = "Age-restricted: %d of %d videos read" % (sum(v for k, v in ages.items() if k), len(recent) + len(popular))
    else:
        age = None
    langs = Counter(r.get("language") for r in recent if r.get("language"))
    lang = "%s (%d of %d videos)" % (langs.most_common(1)[0][0], langs.most_common(1)[0][1], len(recent)) if langs else None
    subs = ch.get("subscribers_text") or (short_num(ch.get("subscribers")) + " subscribers" if ch.get("subscribers") else None)
    rows = [
        row("Age rating", esc(age) if age else na("Not read")),
        row("Language", esc(lang) if lang else na("Not set on the videos")),
        row("Subscribers", esc(subs) if subs else na("Hidden or not read")),
        row("Contact email", na("Shown only to signed-in viewers" if ch.get("email_gated") else "Not public")),
        row("Segment", na("Not public (patent: age and size)")),
        row("Status, visibility", "Active, public"),
        row("Start date", esc(ch.get("created")) if ch.get("created") else na("Not read")),
        row("Size", (esc(full_num(ch.get("video_count"))) + " videos, " + esc(short_num(ch.get("view_count_total"))) + " views") if ch.get("video_count") and ch.get("view_count_total") else na("Not read")),
        row("Country", provided(ch.get("country"), "Not set on the About page")),
    ]
    head = '<div class="chead">%s<div><div class="cname">%s</div><div class="mono dim">%s</div></div></div>' % (
        img, esc(ch.get("name")), esc(ch.get("handle") or ch.get("url")))
    return card("320", "Channel information", head + "<dl>%s</dl>" % "".join(rows))


def policy_card(review):
    pol = review.get("policy") or "Not stated"
    note = review.get("policy_note")
    body = ('<div class="policy-chosen"><span class="lab">Policy under review</span><strong>%s</strong>%s</div>'
            % (esc(pol), '<p class="small">%s</p>' % esc(note) if note else ""))
    body += "<dl>%s%s</dl>" % (
        row("Violations", na("Only YouTube holds them")),
        row("Policy scores", na("None: the patent defines none")))
    return card("330", "Policy information", body)


def account_card(review):
    a = review.get("account") or {}
    rows = [
        row("Other channels", provided(a.get("other_channels"))),
        row("Notices", provided(a.get("notices"))),
        row("Created in", provided(a.get("country"))),
        row("Created on", provided(a.get("created"))),
        row("Last activity", provided(a.get("last_activity"))),
        row("Language", provided(a.get("language"))),
    ]
    return card("340", "Account information", "<dl>%s</dl>" % "".join(rows))


def description_card(ch):
    desc = (ch.get("description") or "").strip()
    links = ch.get("links") or []
    body = '<div class="desc">%s</div>' % (paras(desc) if desc else na("No description"))
    if links:
        body += '<div class="links">%s</div>' % "".join(
            '<span class="lk" title="%s">%s</span>' % (esc(l.get("url")), esc(l.get("title") or l.get("url"))) for l in links)
    return card("350", "Channel description", body, "descr")


def history_card(review):
    h = review.get("history")
    body = "<p>%s</p>" % esc(h) if h else "<p>%s</p>" % na("Not provided. Only YouTube holds earlier review sessions")
    return card("380", "Historical review session information", body, "hist")


def video_card(v, badge, last5, idx_map):
    thumb = v.get("_thumb")
    img = '<img src="%s" alt="">' % thumb if thumb else '<div class="ph"></div>'
    meta1 = "%s · %s · %s views" % (esc(day(v.get("published"))), esc(minutes(v.get("duration"))), esc(short_num(v.get("views"))))
    meta2 = "%s likes · %s comments" % (esc(short_num(v.get("likes"))), esc(short_num(v.get("comments"))))
    tags = ""
    if v.get("transcript"):
        tags = '<span class="tag">Transcript read</span>'
    cls = "vcard last5" if last5 else "vcard"
    return ('<button type="button" class="%s" data-id="%s"><div class="thumb">%s<span class="badge">%s</span>%s'
            '<span class="dur">%s</span></div><div class="vt">%s</div><div class="vm mono">%s</div>'
            '<div class="vm mono">%s</div><div class="vtags">%s</div></button>'
            % (cls, esc(v["id"]), img, esc(badge), '<span class="l5">Last 5</span>' if last5 else "",
               esc(minutes(v.get("duration"))), esc(v["title"]), meta1, meta2, tags))


def chips(items, id_label):
    out = []
    for it in items or []:
        if isinstance(it, str) and it.startswith("id:"):
            vid = it[3:]
            lab = id_label.get(vid)
            if lab:
                out.append('<span class="chip vid" data-id="%s">%s</span>' % (esc(vid), esc(lab)))
            else:
                out.append('<span class="chip">%s</span>' % esc(vid))
        else:
            out.append('<span class="chip">%s</span>' % esc(it))
    return '<div class="based"><span class="lab">Based on</span>%s</div>' % "".join(out) if out else ""


def proxy_table(facts):
    ip = facts["interaction_proxies"]

    def fmt(x):
        return "n/a" if x is None else ("%g" % x)
    rows = ""
    for i, r in enumerate(ip["last5"]):
        rows += "<tr><td>N%d</td><td>%s</td><td>%s</td></tr>" % (i + 1, fmt(r["likes_per_1000_views"]), fmt(r["comments_per_1000_views"]))
    rows += "<tr class=\"med\"><td>Median, newest %d</td><td>%s</td><td>%s</td></tr>" % (
        facts["sample"]["recent"], fmt(ip["recent_median"]["likes_per_1000_views"]), fmt(ip["recent_median"]["comments_per_1000_views"]))
    rows += "<tr class=\"med\"><td>Median, most viewed %d</td><td>%s</td><td>%s</td></tr>" % (
        facts["sample"]["popular"], fmt(ip["popular_median"]["likes_per_1000_views"]), fmt(ip["popular_median"]["comments_per_1000_views"]))
    return ('<div class="proxy"><div class="lab">Public proxies, not the score. The patent does not define one</div>'
            '<table><thead><tr><th>Video</th><th>Likes per 1,000 views</th><th>Comments per 1,000 views</th></tr></thead>'
            '<tbody>%s</tbody></table></div>' % rows)


def last5_list(recent):
    items = "".join('<li><span class="mono n">N%d</span><span>%s</span><span class="mono dim">%s</span></li>'
                    % (i + 1, esc(r["title"]), esc(day(r.get("published")))) for i, r in enumerate(recent[:5]))
    return '<ol class="last5l">%s</ol>' % items


def message_pair(num, total, question, answer_html, extra_html, based_html, prepop=True):
    kind = "Prepopulated, %d of %d" % (num, total) if prepop else "Reviewer question"
    return ('<div class="msg q"><div class="lab"><span class="ref">368</span>Question · %s</div><div class="bubble">%s</div></div>'
            '<div class="msg a"><div class="lab"><span class="ref">369</span>Response</div><div class="bubble">%s%s%s</div></div>'
            % (esc(kind), esc(question), answer_html, extra_html, based_html))


def external_block(ext):
    if not ext or not ext.get("enabled"):
        return ('<div class="msg sys"><div class="bubble">External information is off. Answers use channel metadata and '
                'transcripts only, which is the default in the patent.</div></div>')
    srcs = "".join('<li><strong>%s</strong> <span class="mono dim">%s</span><br>%s</li>' % (
        esc(s.get("title")), esc(s.get("url")), esc(s.get("says"))) for s in ext.get("sources") or [])
    lab = {"match": "Topics match", "differ": "Topics differ", "unclear": "Unclear"}
    ident = {"found": "Off-platform identity found", "not found": "No off-platform identity found", "unclear": "Identity unclear"}
    return ('<div class="msg a ext"><div class="lab"><span class="ref">369</span>Response · external information</div><div class="bubble">'
            '<div class="extgrid"><div><span class="lab">On YouTube</span><p>%s</p></div>'
            '<div><span class="lab">Off YouTube</span><p>%s</p></div></div>'
            '<p><span class="pill">%s</span> <span class="pill">%s</span></p>%s%s</div></div>'
            % (esc(ext.get("platform_topic")), esc(ext.get("external_topic")),
               esc(ident.get(ext.get("identity"), "Identity unclear")), esc(lab.get(ext.get("topics"), "Unclear")),
               paras(ext.get("summary")), '<ul class="srcs">%s</ul>' % srcs if srcs else ""))


def noticed_card(items, id_label):
    if not items:
        body = "<p>Nothing to list from the data read.</p>"
    else:
        lis = ""
        for it in items:
            ev = "".join("<li>%s</li>" % esc(e) for e in it.get("evidence") or [])
            lis += '<li class="note"><p>%s</p>%s</li>' % (esc(it.get("text")), '<ul class="ev mono">%s</ul>' % ev if ev else "")
        body = '<ol class="notes">%s</ol>' % lis
    head = ('<h2>What a reviewer would notice</h2>'
            '<p class="small">This is the skill\'s own read of the public data. It is not in the patent and it is not '
            'YouTube\'s. No score, no verdict, no prediction.</p>')
    return '<section class="card notice">%s%s</section>' % (head, body)


# ---------------------------------------------------------------- page


CSS = r"""
:root{--canvas:#04261f;--ink:#f7f5ed;--muted:#a9bdb6;--panel:#f7f5ed;--panel-ink:#10201c;--brand:#0b4a40;--accent:#ff8e79;
--line:rgba(247,245,237,.18);--pline:rgba(16,32,28,.16);--pmuted:#4a5f59;--chip:#e6e2d2;
--sans:"Instrument Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:"IBM Plex Mono",ui-monospace,Menlo,Consolas,monospace}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--canvas);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.45;color-scheme:dark;min-height:100vh;display:flex;flex-direction:column}
main{flex:1}
button{font:inherit;color:inherit}
.mono{font-family:var(--mono)}
.dim{color:var(--pmuted)}
.lab{font-family:var(--mono);font-size:12.5px;letter-spacing:.04em;text-transform:uppercase;color:var(--pmuted)}
/* reviewer actions 310 */
.top{background:var(--brand);display:flex;align-items:center;gap:22px;padding:0 20px;height:64px;border-bottom:1px solid var(--line)}
.top .ref{border-color:var(--line);color:var(--muted)}
.top .who{display:flex;flex-direction:column;min-width:0;max-width:300px}
.top .who .k{font-family:var(--mono);font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
.top .who .n{font-size:20px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.top .pol{background:var(--accent);color:var(--panel-ink);border-radius:999px;padding:6px 14px;font-size:14.5px;white-space:nowrap}
.top .pol b{font-weight:600}
nav.tabs{display:flex;gap:4px;flex:1;min-width:0}
nav.tabs span{padding:8px 12px;border-radius:8px;font-size:15px;color:var(--muted);white-space:nowrap;cursor:default}
nav.tabs span.on{background:rgba(247,245,237,.14);color:var(--ink)}
.acts{display:flex;gap:10px}
.btn{border:1px solid var(--line);background:transparent;border-radius:8px;padding:8px 14px;font-size:15px;cursor:default;pointer-events:none;white-space:nowrap}
.btn.go{background:var(--ink);color:var(--panel-ink);border-color:var(--ink);font-weight:600}
.strip{font-family:var(--mono);font-size:13px;color:var(--muted);padding:6px 20px;border-bottom:1px solid var(--line)}
/* FIG. 3 block */
.fig{display:grid;grid-template-columns:410px minmax(0,1fr) 390px;gap:16px;padding:16px 20px;height:calc(100vh - 64px - 31px - 42px);min-height:700px}
.col{min-height:0;overflow-y:auto;display:flex;flex-direction:column;gap:10px;padding-right:2px;scrollbar-width:thin;scrollbar-color:rgba(247,245,237,.3) transparent}
.card{background:var(--panel);color:var(--panel-ink);border-radius:12px;padding:12px 16px}
.card h2{margin:0 0 6px;font-size:16.5px;font-weight:600;display:flex;align-items:center;gap:10px}
.ref{font-family:var(--mono);font-size:12px;font-weight:500;border:1px solid var(--pline);border-radius:6px;padding:1px 6px;color:var(--pmuted);flex:none;text-transform:none;letter-spacing:0}
.ref.plain{border-color:var(--brand);color:var(--brand)}
dl{display:grid;grid-template-columns:104px 1fr;gap:3px 10px;margin:0;font-size:14.5px}
dt{color:var(--pmuted)}
dd{margin:0;overflow-wrap:anywhere}
.na{display:inline-block;background:var(--chip);color:var(--pmuted);border-radius:6px;padding:0 7px;font-size:13px;line-height:1.4}
.chead{display:flex;gap:12px;align-items:center;margin-bottom:10px}
.avatar{width:46px;height:46px;border-radius:50%;object-fit:cover;background:var(--chip)}
.cname{font-weight:600;font-size:17.5px;line-height:1.2}
.small{font-size:13.5px;color:var(--pmuted);margin:8px 0 0}
.policy-chosen{display:flex;flex-direction:column;gap:2px;margin-bottom:6px}
.policy-chosen strong{font-size:16.5px}
.desc p{margin:0 0 7px;font-size:14px}
.desc{max-height:44px;overflow:auto}
.links{margin:8px 0 0;display:flex;flex-wrap:wrap;gap:5px}
.lk{font-size:12.5px;background:var(--chip);border-radius:6px;padding:1px 8px;color:var(--panel-ink)}
.card.hist{flex:1}
.card.hist p{margin:0}
/* data source selector 370 */
.src{display:flex;align-items:center;gap:12px;font-size:16px}
.cb{width:22px;height:22px;border:2px solid var(--panel-ink);border-radius:5px;display:inline-flex;align-items:center;justify-content:center;flex:none;background:#fff}
.cb.on{background:var(--brand);border-color:var(--brand)}
.cb.on::after{content:"";width:6px;height:11px;border:solid var(--ink);border-width:0 2.5px 2.5px 0;transform:rotate(45deg) translate(-1px,-1px)}
/* virtual assistant panel 360 */
.va{background:var(--panel);color:var(--panel-ink);border-radius:12px;display:flex;flex-direction:column;min-height:0;padding:14px 18px 14px;gap:10px;outline:3px solid var(--ink);outline-offset:-3px}
.va h2{margin:0;font-size:17px;font-weight:600;display:flex;gap:10px;align-items:center}
.va h2 .sub{font-size:13.5px;font-weight:400;color:var(--pmuted)}
.out{flex:1;min-height:0;border:1px solid var(--pline);border-radius:10px;display:flex;flex-direction:column;background:#fbfaf5}
.out .otag{padding:8px 14px 0;display:flex;gap:8px;align-items:center}
.msgs{flex:1;min-height:0;overflow-y:auto;padding:10px 14px 14px;display:flex;flex-direction:column;gap:9px;scrollbar-width:thin}
.msg{display:flex;flex-direction:column;gap:3px;max-width:82%}
.msg .lab{display:flex;gap:6px;align-items:center}
.msg.q{align-self:flex-start;align-items:flex-start}
.msg.a{align-self:flex-end;align-items:flex-end;max-width:90%}
.msg.a .bubble{align-self:stretch}
.msg .bubble{border-radius:12px;padding:10px 13px;font-size:15.5px;line-height:1.45}
.msg.q .bubble{background:var(--brand);color:var(--ink)}
.msg.a .bubble{background:#e9e5d6;text-align:left}
.msg.sys{align-self:center;max-width:100%}
.msg.sys .bubble{background:transparent;border:1px dashed var(--pline);font-size:13.5px;color:var(--pmuted);text-align:center}
.bubble p{margin:0 0 7px}
.bubble p:last-child{margin-bottom:0}
.bubble ul{margin:4px 0 6px;padding-left:20px}
.last5l{margin:8px 0 4px;padding:0;list-style:none;display:flex;flex-direction:column;gap:5px}
.last5l li{display:grid;grid-template-columns:34px 1fr auto;gap:8px;align-items:baseline;font-size:14.5px}
.last5l .n{font-size:12px;background:var(--brand);color:var(--ink);border-radius:5px;padding:0 5px;text-align:center}
.based{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px;align-items:center}
.chip{font-family:var(--mono);font-size:12px;background:#fff;border:1px solid var(--pline);border-radius:6px;padding:1px 7px;color:var(--panel-ink)}
.chip.vid{cursor:pointer}
.proxy{margin-top:8px}
.proxy table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:4px}
.proxy th{font-family:var(--mono);font-size:11.5px;font-weight:500;text-align:left;color:var(--pmuted);padding:3px 6px 3px 0;border-bottom:1px solid var(--pline)}
.proxy td{padding:3px 6px 3px 0;font-family:var(--mono);font-size:13px;border-bottom:1px solid rgba(16,32,28,.07)}
.proxy tr.med td{font-weight:600}
.extgrid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.extgrid p{margin:2px 0 0}
.pill{display:inline-block;font-family:var(--mono);font-size:12px;background:#fff;border:1px solid var(--pline);border-radius:999px;padding:2px 10px}
.srcs{margin:6px 0 0;padding-left:18px;font-size:13.5px}
.labels{margin:0;padding:10px 13px;border:1px dashed var(--pline);border-radius:12px;font-size:13.5px;color:var(--pmuted);align-self:stretch}
.input{display:flex;gap:10px;align-items:center}
.input .ref{border-color:transparent}
.input .box{flex:1;border:1px solid var(--pline);border-radius:999px;padding:9px 16px;color:var(--pmuted);font-size:14.5px;background:#fff;display:flex;align-items:center;gap:10px}
.input .box span.t{flex:1}
.input svg{width:20px;height:20px;stroke:var(--pmuted);fill:none;stroke-width:1.6;flex:none}
/* additions below the figure */
.adds{padding:8px 20px 28px}
.adds-h{border-top:1px solid var(--line);padding-top:22px;margin-bottom:16px;display:flex;flex-wrap:wrap;gap:6px 16px;align-items:baseline}
.adds-h .tagline{font-family:var(--mono);font-size:13px;letter-spacing:.05em;text-transform:uppercase;background:var(--accent);color:var(--panel-ink);border-radius:6px;padding:2px 9px}
.adds-h h2{margin:0;font-size:24px;font-weight:600}
.adds-h p{margin:0;color:var(--muted);font-size:15px;flex-basis:100%}
.card.notice{margin-bottom:22px}
.notice h2{margin-bottom:4px}
.notes{margin:12px 0 0;padding:0;list-style:none;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 26px;counter-reset:n}
.note{counter-increment:n}
.note p::before{content:counter(n) ". ";font-family:var(--mono);font-size:13px;color:var(--pmuted)}
.note p{margin:0 0 4px;font-size:15.5px;font-weight:500}
.ev{margin:0;padding-left:34px;font-size:12.5px;color:var(--pmuted);display:flex;flex-direction:column;gap:2px}
.vhead{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:6px}
.vhead h3{margin:0;font-size:20px;font-weight:600}
.seg{display:flex;border:1px solid var(--line);border-radius:9px;overflow:hidden}
.seg button{background:transparent;border:0;padding:6px 12px;font-size:14.5px;cursor:pointer;color:var(--muted)}
.seg button.on{background:var(--ink);color:var(--panel-ink)}
.section-t{font-family:var(--mono);font-size:13px;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);margin:14px 0 8px;display:flex;gap:12px;align-items:baseline}
.section-t small{font-size:12.5px;text-transform:none;letter-spacing:0}
.vgrid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.vcard{background:var(--panel);color:var(--panel-ink);border:0;border-radius:10px;padding:8px;text-align:left;cursor:pointer;display:flex;flex-direction:column;gap:5px;min-width:0}
.vcard:hover{outline:2px solid var(--muted)}
.vcard.last5{outline:3px solid var(--accent)}
.thumb{position:relative;aspect-ratio:16/9;border-radius:6px;overflow:hidden;background:var(--chip)}
.thumb img,.thumb .ph{width:100%;height:100%;object-fit:cover;display:block}
.badge{position:absolute;top:5px;left:5px;background:var(--brand);color:var(--ink);font-family:var(--mono);font-size:12px;padding:1px 6px;border-radius:5px}
.l5{position:absolute;top:5px;right:5px;background:var(--accent);color:var(--panel-ink);font-family:var(--mono);font-size:12px;padding:1px 6px;border-radius:5px;font-weight:600}
.dur{position:absolute;bottom:5px;right:5px;background:rgba(4,38,31,.88);color:var(--ink);font-family:var(--mono);font-size:12px;padding:0 5px;border-radius:4px}
.vt{font-size:14.5px;line-height:1.3;font-weight:600;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:2.6em}
.vm{font-size:12px;color:var(--pmuted);line-height:1.35}
.vtags{min-height:20px}
.tag{font-family:var(--mono);font-size:11.5px;background:var(--chip);border-radius:5px;padding:1px 6px;color:var(--brand)}
.hide{display:none}
/* footer */
footer{position:sticky;bottom:0;background:var(--canvas);border-top:1px solid var(--line);padding:10px 20px;font-size:13.5px;color:var(--muted);display:flex;gap:24px;justify-content:space-between;align-items:center;z-index:5}
footer a{color:var(--ink)}
footer .credit{white-space:nowrap}
/* drawer */
#drawer{position:fixed;inset:0;background:rgba(4,38,31,.82);display:none;align-items:center;justify-content:center;z-index:10;padding:30px}
#drawer.open{display:flex}
#drawer .sheet{background:var(--panel);color:var(--panel-ink);border-radius:14px;max-width:880px;width:100%;max-height:100%;overflow:auto;padding:22px 26px}
#drawer h3{margin:0 0 4px;font-size:22px;line-height:1.25}
#drawer .meta{font-family:var(--mono);font-size:13px;color:var(--pmuted);margin-bottom:12px}
#drawer h4{margin:14px 0 4px;font-family:var(--mono);font-size:12.5px;letter-spacing:.05em;text-transform:uppercase;color:var(--pmuted);font-weight:500}
#drawer pre{white-space:pre-wrap;font-family:var(--sans);font-size:15px;margin:0;line-height:1.5}
#drawer .x{float:right;border:1px solid var(--pline);background:#fff;border-radius:8px;padding:5px 12px;cursor:pointer;font-size:14px}
@media (max-width:1700px){.vgrid{grid-template-columns:repeat(5,minmax(0,1fr))}.notes{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:1280px){
.top{flex-wrap:wrap;height:auto;padding:10px 16px}
.fig{display:flex;flex-direction:column;height:auto;padding:12px 16px}
.col{overflow:visible}
.va{min-height:560px}
.vgrid{grid-template-columns:repeat(2,minmax(0,1fr))}
.notes{grid-template-columns:1fr}
footer{flex-direction:column;align-items:flex-start;gap:6px;position:static}
}
"""

JS = r"""
(function(){
var data=JSON.parse(document.getElementById('vdata').textContent);
var dr=document.getElementById('drawer');
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function open_(id){
  var v=data[id]; if(!v) return;
  var h='<button class="x" type="button" id="xclose">Close</button><h3>'+esc(v.title)+'</h3><div class="meta">'+esc(v.meta)+'</div>';
  h+='<h4>Description</h4><pre>'+esc(v.description||'No description')+'</pre>';
  if(v.transcript){h+='<h4>Transcript ('+esc(v.tsource)+', '+v.twords+' words)</h4><pre>'+esc(v.transcript)+(v.truncated?'\n\n[Shortened here. The assistant read the whole transcript.]':'')+'</pre>';}
  else{h+='<h4>Transcript</h4><pre>Not read for this video.</pre>';}
  dr.querySelector('.sheet').innerHTML=h; dr.classList.add('open');
  document.getElementById('xclose').onclick=close_;
}
function close_(){dr.classList.remove('open')}
document.addEventListener('click',function(e){
  var c=e.target.closest('.vcard,.chip.vid'); if(c&&c.dataset.id){open_(c.dataset.id);return}
  if(e.target===dr) close_();
});
if(location.hash.indexOf('#v=')===0){open_(location.hash.slice(3))}
document.addEventListener('keydown',function(e){if(e.key==='Escape')close_()});
var segs=document.querySelectorAll('.seg button');
segs.forEach(function(b){b.addEventListener('click',function(){
  segs.forEach(function(x){x.classList.toggle('on',x===b)});
  var w=b.dataset.show;
  document.querySelectorAll('[data-sec]').forEach(function(s){s.classList.toggle('hide',!(w==='both'||s.dataset.sec===w))});
})});
})();
"""


def build_page(data, review, facts, base_dir):
    ch = dict(data["channel"])
    recent = [dict(r) for r in data.get("recent") or []]
    popular = [dict(r) for r in data.get("popular") or []]
    for v in recent + popular:
        v["_thumb"] = data_uri(os.path.join(base_dir, "thumbs", v["id"] + ".jpg"))
    if ch.get("avatar_file"):
        ch["_avatar"] = data_uri(os.path.join(base_dir, ch["avatar_file"]))

    id_label = {}
    for i, v in enumerate(popular):
        id_label[v["id"]] = "P%d %s" % (i + 1, clip(v["title"], 24))
    for i, v in enumerate(recent):
        id_label[v["id"]] = "N%d %s" % (i + 1, clip(v["title"], 24))
    pop_rank = {v["id"]: i + 1 for i, v in enumerate(popular)}

    # drawer data
    vdata = {}
    for tag, vs in (("N", recent), ("P", popular)):
        for i, v in enumerate(vs):
            if v["id"] in vdata:
                continue
            tr = v.get("transcript")
            text = tr["text"] if tr else None
            vdata[v["id"]] = {
                "title": v["title"],
                "meta": "%s%d · %s · %s · %s views · %s likes · %s comments · %s" % (
                    tag, i + 1, day(v.get("published")), minutes(v.get("duration")), full_num(v.get("views")),
                    full_num(v.get("likes")), full_num(v.get("comments")), v["url"]),
                "description": (v.get("description") or "")[:2500],
                "transcript": text[:2400] if text else None,
                "truncated": bool(text and len(text) > 2400),
                "tsource": ("uploaded captions, " if tr and tr["kind"] == "uploaded" else "automatic captions, ") + tr["lang"] if tr else "",
                "twords": tr["words"] if tr else 0,
            }
    vjson = json.dumps(vdata, ensure_ascii=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")

    # answers
    ans = {a.get("id"): a for a in review.get("answers") or []}
    missing = [q for q in Q_IDS if q not in ans or not (ans[q].get("a") or "").strip()]
    if missing:
        sys.exit("error: review.json has no answer for: %s" % ", ".join(missing))
    msgs = ""
    summary = review.get("summary")
    if summary:
        msgs += '<div class="msg a"><div class="lab"><span class="ref">369</span>Response · summary before the first question</div><div class="bubble">%s</div></div>' % paras(summary)
    for n, (qid, qtext) in enumerate(QUESTIONS, 1):
        a = ans[qid]
        extra = ""
        if qid == "last5":
            extra = last5_list(recent)
        if qid == "interaction":
            extra = proxy_table(facts)
        body = paras(a["a"])
        if qid == "last5":
            body = last5_list(recent) + body
            extra = ""
        msgs += message_pair(n, len(QUESTIONS), qtext, body, extra, chips(a.get("based_on"), id_label))
    for f in review.get("follow_ups") or []:
        msgs += message_pair(0, 0, f.get("q"), paras(f.get("a")), "", chips(f.get("based_on"), id_label), prepop=False)
    ext = review.get("external") or {}
    msgs += external_block(ext)
    msgs += ('<div class="labels"><strong>Channel labels.</strong> In the patent the assistant can suggest channel labels and '
             'the human reviewer confirms them. The patent gives no list of labels and ties them to policy compliance, '
             'so this view suggests none.</div>')

    recent_cards = "".join(video_card(v, "N%d" % (i + 1), i < 5, id_label) for i, v in enumerate(recent))
    pop_cards = "".join(video_card(v, "P%d" % (i + 1), False, id_label) for i, v in enumerate(popular))
    method = data.get("popular_method")
    pop_note = ("YouTube's Popular sort" if method == "youtube-popular-sort"
                else "most viewed among the newest videos scanned, not all-time")
    videos = (
        '<div class="vhead"><h3>Videos</h3><div class="seg"><button type="button" class="on" data-show="both">Both</button>'
        '<button type="button" data-show="newest">Newest %d</button><button type="button" data-show="popular">Most viewed %d</button></div></div>'
        '<section data-sec="newest"><div class="section-t">Newest %d <small>Outlined: the last five. Click a video to open it.</small></div><div class="vgrid">%s</div></section>'
        '<section data-sec="popular"><div class="section-t">Most viewed %d <small>%s</small></div><div class="vgrid">%s</div></section>'
        % (len(recent), len(popular), len(recent), recent_cards, len(popular), esc(pop_note), pop_cards))

    ext = review.get("external") or {}
    left = channel_card(ch, recent, popular) + policy_card(review) + account_card(review) + description_card(ch)
    cb = '<span class="cb%s"></span>' % (" on" if ext.get("enabled") else "")
    selector = card("370", "Data source selector panel",
                    '<div class="src">%s<span>Include external information</span></div><p class="small">%s</p>' % (
                        cb, "On for this view." if ext.get("enabled") else "Off, which is the default in the patent: the assistant uses the platform's own information only."))
    right = selector + history_card(review)
    icons = "".join('<svg viewBox="0 0 20 20" aria-hidden="true">%s</svg>' % g for g in (
        '<path d="M4 16 10 4l6 12M6.5 12h7"/>', '<circle cx="10" cy="10" r="7"/><path d="M7 12c1.5 2 4.500 2 6 0M7.500 8v1M12.500 8v1"/>',
        '<rect x="3" y="4" width="14" height="12" rx="2"/><path d="m3 14 4-4 3 3 3-3 4 4"/>', '<path d="M10 14V4M6 8l4-4 4 4M4 16h12"/>',
        '<rect x="3" y="5" width="10" height="10" rx="2"/><path d="m13 9 4-2v6l-4-2"/>'))
    centre = (
        '<section class="va"><h2><span class="ref">360</span>Virtual assistant panel'
        '<span class="sub">Answers from channel metadata and video transcripts</span></h2>'
        '<div class="out"><div class="otag"><span class="ref">362</span><span class="lab">Output area</span></div><div class="msgs">%s</div></div>'
        '<div class="input"><span class="ref">361</span><div class="box"><span class="t">Input area: type your questions in your Claude chat</span>%s</div>'
        '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l13 6-13 6 2-6z"/></svg></div>'
        '</section>' % (msgs, icons))
    adds = (
        '<section class="adds" id="adds"><div class="adds-h"><span class="tagline">Added by this skill</span>'
        '<h2>Not in the patent: the videos and the skill\'s read</h2>'
        '<p>FIG. 3 above has no panel for the videos. A reviewer sees them on the Videos tab, so they are laid out here, '
        'together with the skill\'s own notes. None of this is part of the patent.</p></div>%s%s</section>'
        % (noticed_card(review.get("noticed"), id_label), videos))

    tabs = "".join('<span class="%s">%s</span>' % ("on" if t == "Videos" else "", esc(t)) for t in TABS)
    lang = review.get("lang") or "en"
    name = ch.get("name") or "Channel"
    footer = ('<footer><span>%s</span><span class="credit">Reviewer View by Enric (<a href="%s" target="_blank" rel="noopener noreferrer">x.com/enricpedro</a>) · '
              '<a href="%s" target="_blank" rel="noopener noreferrer">factumclub.com</a></span></footer>' % (esc(FOOTER_PATENT), SITE_X, SITE_FACTUM))
    return """<!doctype html>
<html lang="%(lang)s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Reviewer View: %(name)s</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>%(css)s</style></head><body>
<div class="top"><span class="ref">310</span><div class="who"><span class="k">Reviewer actions</span><span class="n">%(name)s</span></div>
<span class="pol">Policy under review: <b>%(policy)s</b></span>
<nav class="tabs" aria-label="Reviewer actions (inert)">%(tabs)s</nav>
<div class="acts"><span class="btn">Summary of actions</span><span class="btn go">Submit review</span></div></div>
<div class="strip">Reconstruction of FIG. 3, the channel review UI, from the patent text and figure. Inert: nothing here is sent anywhere. Not a YouTube screen.</div>
<main><section class="fig" aria-label="FIG. 3 layout"><div class="col">%(left)s</div>%(centre)s<div class="col">%(right)s</div></section>
%(adds)s</main>
%(footer)s
<div id="drawer" role="dialog" aria-modal="true"><div class="sheet"></div></div>
<script type="application/json" id="vdata">%(vjson)s</script>
<script>%(js)s</script></body></html>
""" % {"lang": esc(lang), "name": esc(name), "css": CSS, "policy": esc(review.get("policy") or "Not stated"), "tabs": tabs,
       "left": left, "centre": centre, "right": right, "adds": adds, "footer": footer, "vjson": vjson, "js": JS}


def render(channel_path, review_path, out, base_dir=None):
    data = load_json(channel_path)
    review = load_json(review_path)
    base_dir = base_dir or os.path.dirname(os.path.abspath(channel_path))
    facts = compute_facts(data)
    page = build_page(data, review, facts, base_dir)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    return {"out": out, "bytes": len(page.encode("utf-8"))}


# ---------------------------------------------------------------- selftest


def selftest():
    import tempfile
    tmp = tempfile.mkdtemp()
    recent = []
    for i in range(20):
        recent.append({"id": "vid%08d" % i, "url": "https://www.youtube.com/watch?v=vid%08d" % i,
                       "title": ("How thing%d works" % i) if i % 2 else ("Why thing%d is strange" % i),
                       "published": "2026-11-%02dT10:00:00Z" % (28 - i), "duration": 600 + i * 30, "views": 1000 + i * 100,
                       "likes": 50 + i, "comments": 5 + i, "description": "Line one\nSubscribe to the channel now\nhttps://example.com",
                       "age_limit": 0, "language": "en", "captions": {"kind": "auto", "lang": "en-orig"},
                       "transcript": {"kind": "auto", "lang": "en-orig", "words": 40,
                                      "text": "in this video we look at the thing and then we look at the other thing again and again and the end of it all comes %d" % i} if i < 5 else None})
    data = {"channel": {"name": "Test <b>", "handle": "@t", "created": "2020-01-01", "subscribers": 1200, "description": "Hello\n\nWorld", "links": []},
            "recent": recent, "popular": recent[:3], "popular_method": "youtube-popular-sort", "notes": []}
    review = {"policy": "Generic or repetitive content", "summary": "A test channel.",
              "answers": [{"id": q, "a": "Answer for %s." % q, "based_on": ["id:vid00000000", "transcripts of N1 to N5"]} for q in Q_IDS],
              "noticed": [{"text": "A note.", "evidence": ["N1 and N2 share an opening"]}]}
    cp, rp, op = [os.path.join(tmp, n) for n in ("channel.json", "review.json", "out.html")]
    json.dump(data, open(cp, "w"))
    json.dump(review, open(rp, "w"))
    facts = compute_facts(data)
    assert facts["sample"]["transcripts"] == 5 and facts["transcript_pairs"], facts["transcript_pairs"]
    render(cp, rp, op)
    page = open(op, encoding="utf-8").read()
    assert "Test &lt;b&gt;" in page and "Test <b>" not in page
    assert FOOTER_PATENT in page
    assert "\u2014" not in page and "\u2013" not in page
    ext = set(re.findall(r'(?:src|href)="(https?://[^"]+)"', page))
    allowed = ("https://fonts.googleapis.com", "https://fonts.gstatic.com", SITE_X, SITE_FACTUM)
    assert all(u.startswith(allowed) for u in ext), ext
    review["answers"].pop()
    json.dump(review, open(rp, "w"))
    try:
        render(cp, rp, op)
    except SystemExit:
        pass
    else:
        raise AssertionError("a missing answer must stop the build")
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description="Measure the fetched channel and render the reviewer screen.")
    ap.add_argument("cmd", nargs="?", choices=["facts", "render"])
    ap.add_argument("channel", nargs="?")
    ap.add_argument("review", nargs="?")
    ap.add_argument("--out")
    ap.add_argument("--dir", help="folder with thumbs/ and avatar.jpg (default: next to channel.json)")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    if args.cmd == "facts":
        if not args.channel:
            ap.error("facts needs channel.json")
        facts = compute_facts(load_json(args.channel))
        text = json.dumps(facts, ensure_ascii=False, indent=2)
        if args.out:
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(text)
        print(text)
    elif args.cmd == "render":
        if not (args.channel and args.review and args.out):
            ap.error("render needs channel.json review.json --out FILE")
        print(json.dumps(render(args.channel, args.review, args.out, args.dir), indent=2))
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
