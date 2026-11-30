#!/usr/bin/env python3
"""Fetch the public data a channel reviewer would see, with yt-dlp. No API key, no login.

Usage
  fetch_channel.py <channel url or @handle> --out DIR [--recent 20] [--popular 10] [--transcripts 5]
  fetch_channel.py --selftest

Writes DIR/channel.json plus DIR/thumbs/<video id>.jpg and DIR/avatar.jpg. Prints a short JSON
summary to stdout and progress to stderr.

What it gets
  channel     name, handle, created date, country, subscribers, video count, description, links,
              tags (About page + yt-dlp). The contact email is shown only to signed-in viewers, so it
              is never fetched.
  recent      the newest N long videos (default 20): title, date, duration, views, likes, comments,
              description, age limit, language.
  popular     the M most viewed (default 10), read from the channel's own "Popular" sort. If YouTube
              will not serve that sort, the script falls back to the most viewed among the newest
              videos it scanned and says so in `notes`.
  transcripts the captions of the newest T videos (default 5): uploaded captions if they exist,
              otherwise the automatic captions in the video's own language.

Standard library only; needs yt-dlp (pip install -U yt-dlp, or brew install yt-dlp). Python 3.9+.
Part of Reviewer View by Enric (x.com/enricpedro) · factumclub.com
"""

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timezone

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9",
           "Cookie": "CONSENT=YES+1; SOCS=CAI; PREF=hl=en"}
MIN_LONG_SECONDS = 61  # the /videos tab lists long videos; anything shorter is a Short that slipped in


def log(msg):
    sys.stderr.write(msg + "\n")
    sys.stderr.flush()


def die(msg, code=2):
    sys.stderr.write("error: %s\n" % msg)
    sys.exit(code)


# ---------------------------------------------------------------- yt-dlp


def ytdlp_cmd():
    exe = shutil.which("yt-dlp")
    if exe:
        return [exe]
    try:
        probe = subprocess.run([sys.executable, "-m", "yt_dlp", "--version"], capture_output=True, text=True)
        if probe.returncode == 0:
            return [sys.executable, "-m", "yt_dlp"]
    except OSError:
        pass
    die("yt-dlp is not installed. Install it (pip install -U yt-dlp, or brew install yt-dlp) and retry.")


def run_ytdlp(extra, timeout=900):
    cmd = ytdlp_cmd() + ["--no-warnings", "--ignore-errors", "--skip-download"] + extra
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None


def json_lines(text):
    out = []
    for line in (text or "").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


# ---------------------------------------------------------------- web


def http_get(url, timeout=30, data=None, headers=None):
    h = dict(HEADERS)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def page_json(html, name="ytInitialData"):
    i = html.find("var %s = " % name)
    if i < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(html[i + len("var %s = " % name):])
        return obj
    except ValueError:
        return None


def walk(obj, key, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                out.append(v)
            walk(v, key, out)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, key, out)
    return out


def base_url(raw):
    raw = raw.strip()
    if raw.startswith("@"):
        return "https://www.youtube.com/" + raw
    if not re.match(r"^https?://", raw):
        return "https://www.youtube.com/@" + raw.lstrip("@/")
    raw = raw.split("?")[0].rstrip("/")
    return re.sub(r"/(videos|about|featured|shorts|streams|playlists|community|popular|live|releases)$", "", raw)


def to_int(text):
    if text is None:
        return None
    m = re.search(r"([\d][\d,\.]*)", str(text))
    if not m:
        return None
    try:
        return int(m.group(1).replace(",", "").replace(".", ""))
    except ValueError:
        return None


def parse_joined(text):
    if not text:
        return None
    m = re.search(r"Joined\s+(.+)$", text)
    s = (m.group(1) if m else text).strip()
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return s or None


def fetch_about(base, notes):
    """The About data: joined date, country, links, counts. Best effort; the page layout changes."""
    info = {}
    try:
        html = http_get(base + "/about").decode("utf-8", "replace")
    except Exception as exc:  # network, 4xx, consent wall
        notes.append("About page not read (%s): created date, country and links are missing." % exc)
        return info, None
    data = page_json(html)
    if not data:
        notes.append("About page layout not recognised: created date, country and links are missing.")
        return info, html
    found = walk(data, "aboutChannelViewModel", [])
    if not found:
        notes.append("About panel not found on the page: created date, country and links are missing.")
        return info, html
    a = found[0]
    info["joined"] = parse_joined((a.get("joinedDateText") or {}).get("content"))
    info["country"] = a.get("country")
    info["subscriber_text"] = a.get("subscriberCountText")
    info["view_count_total"] = to_int(a.get("viewCountText"))
    info["video_count"] = to_int(a.get("videoCountText"))
    info["about_description"] = a.get("description")
    info["canonical_url"] = a.get("canonicalChannelUrl")
    info["email_gated"] = "signInForBusinessEmail" in a
    links = []
    for item in a.get("links") or []:
        v = item.get("channelExternalLinkViewModel") or {}
        title = (v.get("title") or {}).get("content")
        link = (v.get("link") or {}).get("content")
        if link:
            links.append({"title": title, "url": link})
    info["links"] = links
    return info, html


def popular_ids(base, html, want, notes):
    """Ids of the channel's most viewed videos, in YouTube's own Popular order."""
    try:
        page = http_get(base + "/videos").decode("utf-8", "replace")
        key = re.search(r'"INNERTUBE_API_KEY":"([^"]+)"', page)
        ctx_at = page.find('"INNERTUBE_CONTEXT":')
        data = page_json(page)
        if not key or ctx_at < 0 or not data:
            raise ValueError("page config not found")
        ctx, _ = json.JSONDecoder().raw_decode(page[ctx_at + len('"INNERTUBE_CONTEXT":'):])
        chips = walk(data, "chipViewModel", [])
        tokens = []
        for c in chips:
            cmd = ((c.get("tapCommand") or {}).get("innertubeCommand") or {}).get("continuationCommand") or {}
            if cmd.get("token"):
                tokens.append((c.get("text"), cmd["token"]))
        if len(tokens) < 2:
            raise ValueError("sort chips not found")
        label, token = tokens[1]  # order on the tab: Latest, Popular, Oldest
        if label and not re.search(r"popular|popul|mais|beliebt|plus", label, re.I):
            notes.append("Second sort chip is called %r, assumed to be the Popular sort." % label)
        body = json.dumps({"context": ctx, "continuation": token}).encode()
        raw = http_get("https://www.youtube.com/youtubei/v1/browse?key=" + key.group(1), data=body,
                       headers={"Content-Type": "application/json"}).decode("utf-8", "replace")
        ids = []
        for m in re.finditer(r'"(?:videoId|contentId)":\s*"([\w-]{11})"', raw):
            if m.group(1) not in ids:
                ids.append(m.group(1))
        if not ids:
            raise ValueError("no videos in the Popular response")
        return ids[: want + 3]
    except Exception as exc:
        notes.append("YouTube's Popular sort could not be read (%s)." % exc)
        return []


# ---------------------------------------------------------------- videos


def iso_date(info):
    ts = info.get("timestamp")
    if ts:
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ud = str(info.get("upload_date") or "")
    if re.match(r"^\d{8}$", ud):
        return "%s-%s-%s" % (ud[:4], ud[4:6], ud[6:])
    return None


def caption_choice(info):
    """(source, lang) for the best captions: uploaded in the video's language, else automatic original."""
    subs = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    lang = info.get("language")
    if subs:
        for k in subs:
            if lang and (k == lang or k.split("-")[0] == lang.split("-")[0]):
                return "uploaded", k
        k = next(iter(subs))
        return "uploaded", k
    orig = [k for k in auto if k.endswith("-orig")]
    if orig:
        return "auto", orig[0]
    if lang and lang in auto:
        return "auto", lang
    return None, None


def video_record(info):
    return {
        "id": info.get("id"),
        "url": "https://www.youtube.com/watch?v=%s" % info.get("id"),
        "title": info.get("title") or "",
        "published": iso_date(info),
        "duration": info.get("duration"),
        "views": info.get("view_count"),
        "likes": info.get("like_count"),
        "comments": info.get("comment_count"),
        "description": (info.get("description") or "")[:6000],
        "tags": info.get("tags") or [],
        "categories": info.get("categories") or [],
        "age_limit": info.get("age_limit"),
        "language": info.get("language"),
        "live_status": info.get("live_status"),
        "availability": info.get("availability"),
        "chapters": len(info.get("chapters") or []),
        "captions": dict(zip(("kind", "lang"), caption_choice(info))),
        "transcript": None,
    }


def full_info(ids_or_urls, label):
    """Full yt-dlp metadata for a list of video ids, ten per process."""
    urls = ["https://www.youtube.com/watch?v=%s" % i for i in ids_or_urls]
    out = []
    # one process per batch of 10 keeps progress visible and limits the damage of one bad id
    for i in range(0, len(urls), 10):
        proc = run_ytdlp(["--dump-json"] + urls[i:i + 10], timeout=900)
        if proc is None:
            continue
        out.extend(json_lines(proc.stdout))
        log("  %s: %d of %d" % (label, min(i + 10, len(urls)), len(urls)))
    return out


def recent_infos(base, count):
    proc = run_ytdlp(["--dump-json", "--playlist-end", str(count + 6), base + "/videos"], timeout=1500)
    if proc is None:
        die("yt-dlp timed out reading the Videos tab")
    infos = json_lines(proc.stdout)
    if not infos:
        err = (proc.stderr or "")[-500:]
        hint = ""
        if "reloaded" in err or "Sign in" in err or "HTTP Error" in err:
            hint = " Update yt-dlp first: pip install -U yt-dlp (or brew upgrade yt-dlp)."
        die("yt-dlp returned no videos for %s.%s Last output: %s" % (base, hint, err.strip()[-300:]))
    return infos, proc.stdout


def flat_ids(base, count):
    proc = run_ytdlp(["--flat-playlist", "--print", "%(id)s", "--playlist-end", str(count), base + "/videos"])
    if proc is None:
        return []
    return [l.strip() for l in proc.stdout.splitlines() if re.match(r"^[\w-]{11}$", l.strip())]


# ---------------------------------------------------------------- transcripts


def parse_json3(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    parts = []
    for ev in data.get("events", []):
        piece = "".join(seg.get("utf8", "") for seg in ev.get("segs") or [])
        piece = re.sub(r"\s+", " ", piece).strip()
        piece = re.sub(r"^-\s+", "", piece)
        if piece:
            parts.append(piece)
    text = " ".join(parts)
    text = re.sub(r"(^|\s)>>\s*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch_transcript(rec, workdir):
    kind, lang = rec["captions"].get("kind"), rec["captions"].get("lang")
    if not kind:
        return None, "no captions offered"
    flag = "--write-subs" if kind == "uploaded" else "--write-auto-subs"
    out_tpl = os.path.join(workdir, "%(id)s")
    proc = run_ytdlp([flag, "--sub-langs", lang, "--sub-format", "json3", "-o", out_tpl, rec["url"]], timeout=300)
    path = os.path.join(workdir, "%s.%s.json3" % (rec["id"], lang))
    if proc is None or not os.path.exists(path):
        err = (proc.stderr if proc else "timeout") or ""
        return None, "caption download failed (%s)" % err.strip().splitlines()[-1][:120] if err.strip() else "caption download failed"
    text = parse_json3(path)
    if len(text.split()) < 20:
        return None, "captions empty"
    return {"kind": kind, "lang": lang, "text": text, "words": len(text.split())}, None


# ---------------------------------------------------------------- images


def save_image(url, path):
    try:
        data = http_get(url, timeout=30)
        if len(data) < 500:
            return False
        with open(path, "wb") as fh:
            fh.write(data)
        return True
    except Exception:
        return False


def avatar_url(chan):
    best = None
    for t in chan.get("thumbnails") or []:
        if t.get("id") == "avatar_uncropped":
            best = t["url"]
    if not best:
        for t in chan.get("thumbnails") or []:
            if t.get("width") and t.get("height") and t["width"] == t["height"]:
                best = t["url"]
    if best:
        best = re.sub(r"=s\d+", "=s160", best)
    return best


# ---------------------------------------------------------------- main


def fetch(args):
    base = base_url(args.channel)
    out = args.out
    os.makedirs(os.path.join(out, "thumbs"), exist_ok=True)
    notes = []

    log("Channel page: %s" % base)
    about, html = fetch_about(base, notes)
    proc = run_ytdlp(["--flat-playlist", "--dump-single-json", "--playlist-items", "0", base + "/videos"], timeout=120)
    chan = {}
    if proc is not None and proc.stdout.strip().startswith("{"):
        try:
            chan = json.loads(proc.stdout)
        except ValueError:
            chan = {}
    if not chan and not about:
        die("could not read the channel at %s (check the URL; if it is right, run pip install -U yt-dlp)" % base)

    log("Newest %d videos (this takes a minute)" % args.recent)
    infos, _ = recent_infos(base, args.recent)
    recs = []
    for info in infos:
        dur = info.get("duration")
        if not dur or dur < MIN_LONG_SECONDS:
            continue
        recs.append(video_record(info))
    recent = recs[: args.recent]
    if len(recent) < args.recent:
        notes.append("Only %d long videos were found on the Videos tab (asked for %d)." % (len(recent), args.recent))
    recent_ids = {r["id"] for r in recent}

    log("Most viewed %d videos" % args.popular)
    pop_ids = popular_ids(base, html, args.popular, notes) if args.popular else []
    method = "youtube-popular-sort"
    pool = {r["id"]: r for r in recs}
    popular = []
    if pop_ids:
        need = [i for i in pop_ids if i not in pool]
        for info in full_info(need, "popular"):
            dur = info.get("duration")
            if dur and dur >= MIN_LONG_SECONDS:
                pool[info["id"]] = video_record(info)
        popular = [pool[i] for i in pop_ids if i in pool][: args.popular]
        if len(popular) < min(args.popular, 5):
            notes.append("Popular sort returned too few readable videos; used the fallback.")
            popular = []
    if args.popular and not popular:
        method = "fallback-most-viewed-of-scanned"
        ids = flat_ids(base, args.scan)
        need = [i for i in ids if i not in pool]
        for info in full_info(need, "scan"):
            dur = info.get("duration")
            if dur and dur >= MIN_LONG_SECONDS:
                pool[info["id"]] = video_record(info)
        scanned = [pool[i] for i in ids if i in pool]
        popular = sorted(scanned, key=lambda r: r["views"] or 0, reverse=True)[: args.popular]
        notes.append("Most viewed = the top %d by views among the newest %d videos on the channel, not the channel's "
                     "all-time list." % (len(popular), len(scanned)))

    log("Captions of the newest %d videos" % args.transcripts)
    workdir = tempfile.mkdtemp(prefix="reviewer-view-")
    try:
        for rec in recent[: args.transcripts]:
            tr, why = fetch_transcript(rec, workdir)
            rec["transcript"] = tr
            if not tr:
                notes.append("No transcript for %s: %s." % (rec["id"], why))
            time.sleep(0.8)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    for p in popular:  # reuse what the recent list already holds
        for r in recent:
            if r["id"] == p["id"]:
                p["transcript"] = r["transcript"]

    log("Thumbnails and avatar")
    jobs = []
    seen = set()
    for r in recent + popular:
        if r["id"] in seen:
            continue
        seen.add(r["id"])
        jobs.append((r["id"], "https://i.ytimg.com/vi/%s/mqdefault.jpg" % r["id"], os.path.join(out, "thumbs", r["id"] + ".jpg")))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(lambda j: save_image(j[1], j[2]), jobs))
    missing = sum(1 for ok in results if not ok)
    if missing:
        notes.append("%d thumbnails could not be downloaded." % missing)
    av = avatar_url(chan)
    avatar_file = None
    if av and save_image(av, os.path.join(out, "avatar.jpg")):
        avatar_file = "avatar.jpg"

    handle = chan.get("uploader_id")
    if not handle and "/@" in base:
        handle = "@" + base.split("/@")[-1]
    channel = {
        "id": chan.get("channel_id") or chan.get("id") or about.get("canonical_url"),
        "name": chan.get("channel") or chan.get("uploader"),
        "handle": handle,
        "url": base,
        "created": about.get("joined"),
        "country": about.get("country"),
        "subscribers": chan.get("channel_follower_count"),
        "subscribers_text": about.get("subscriber_text"),
        "video_count": about.get("video_count"),
        "view_count_total": about.get("view_count_total"),
        "description": chan.get("description") or about.get("about_description") or "",
        "links": about.get("links") or [],
        "tags": chan.get("tags") or [],
        "email_gated": about.get("email_gated"),
        "avatar_file": avatar_file,
    }
    result = {
        "tool": "reviewer-view fetch_channel.py",
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "channel": channel,
        "recent": recent,
        "popular": popular,
        "popular_method": method,
        "notes": notes,
    }
    path = os.path.join(out, "channel.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)
    got = sum(1 for r in recent if r["transcript"])
    return {"out": path, "channel": channel["name"], "recent": len(recent), "popular": len(popular),
            "popular_method": method, "transcripts": got, "notes": notes}


def selftest():
    assert base_url("@abc") == "https://www.youtube.com/@abc"
    assert base_url("https://www.youtube.com/@abc/videos?x=1") == "https://www.youtube.com/@abc"
    assert base_url("abc") == "https://www.youtube.com/@abc"
    assert base_url("https://www.youtube.com/channel/UC123/") == "https://www.youtube.com/channel/UC123"
    assert parse_joined("Joined Jul 21, 2010") == "2010-07-21"
    assert to_int("4,798,336,094 views") == 4798336094
    assert caption_choice({"subtitles": {"en": []}, "language": "en"}) == ("uploaded", "en")
    assert caption_choice({"automatic_captions": {"en": [], "es-orig": []}}) == ("auto", "es-orig")
    assert caption_choice({}) == (None, None)
    tmp = tempfile.mkdtemp()
    p = os.path.join(tmp, "a.json3")
    with open(p, "w") as fh:
        json.dump({"events": [{"segs": [{"utf8": "Hello"}, {"utf8": " there\n"}]}, {"segs": [{"utf8": ">> and more"}]}]}, fh)
    assert parse_json3(p) == "Hello there and more", parse_json3(p)
    shutil.rmtree(tmp)
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description="Fetch the public data a YouTube channel reviewer would see.")
    ap.add_argument("channel", nargs="?", help="channel URL or @handle")
    ap.add_argument("--out", help="output folder (created)")
    ap.add_argument("--recent", type=int, default=20, help="newest videos to read (default 20)")
    ap.add_argument("--popular", type=int, default=10, help="most viewed videos to read (default 10)")
    ap.add_argument("--transcripts", type=int, default=5, help="transcripts of the newest N videos (default 5)")
    ap.add_argument("--scan", type=int, default=60, help="fallback only: how many newest videos to scan for views")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    if not args.channel or not args.out:
        ap.error("channel and --out are required")
    summary = fetch(args)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
