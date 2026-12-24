#!/usr/bin/env python3
"""
Zero-dependency podcast episode sync for LeYa – Dein Buchpodcast.

Uses only the Python 3 standard library (works reliably on GitHub Actions
without pip packages or version drift):
  1. Fetches Spotify's public show embed page (no API key required) to detect
     the newest published episode (ID, title, release date, duration, explicit
     flag, video flag).
  2. Optionally enriches the episode summary from `podcast.rssUrl` (if set in
     data/site.json) or Spotify Web API (if SPOTIFY_CLIENT_ID and
     SPOTIFY_CLIENT_SECRET are configured as repository secrets).
  3. Updates data/site.json only when a new episode is found, preserving
     existing curated summaries and keeping the newest non-explicit ("ohne
     Login") episode in slot 4 so logged-out visitors always have a playable
     episode.
"""

from __future__ import annotations

import base64
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "site.json"

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

GERMAN_MONTHS = {
    1: "Jan.",
    2: "Feb.",
    3: "März",
    4: "Apr.",
    5: "Mai",
    6: "Juni",
    7: "Juli",
    8: "Aug.",
    9: "Sep.",
    10: "Okt.",
    11: "Nov.",
    12: "Dez.",
}


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 20) -> bytes:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def format_german_date(iso_str: str) -> str:
    clean = iso_str.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(clean)
    return f"{dt.day:02d}. {GERMAN_MONTHS[dt.month]} {dt.year}"


def format_duration_ms(duration_ms: int) -> str:
    total_sec = max(0, round(duration_ms / 1000))
    hours, rem = divmod(total_sec, 3600)
    minutes, seconds = divmod(rem, 60)
    if hours > 0:
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    return f"{minutes}:{seconds:02d}"


def normalize_title(raw_title: str) -> str:
    title = html.unescape(raw_title).strip()
    # Match Spotify / site typographic en-dash style ("#035 – ...")
    title = re.sub(r"\s+-\s+", " – ", title, count=1)
    return title


def extract_short_num(title: str) -> str:
    m = re.search(r"#(\d+)", title)
    if m:
        return f"Folge #{m.group(1)}"
    m = re.search(r"Folge\s+(\d+)", title, re.IGNORECASE)
    if m:
        num = m.group(1).zfill(3) if len(m.group(1)) < 3 else m.group(1)
        return f"Folge #{num}"
    return "Neue Folge"


def format_tag(has_video: bool, is_explicit: bool) -> str:
    media = "Video" if has_video else "Audio"
    age = "18+" if is_explicit else "ohne Login"
    return f"{media} · {age}"


def trim_summary(text: str, max_len: int = 190) -> str:
    clean = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    clean = re.sub(r"\s+", " ", clean).strip()
    if not clean:
        return ""
    if len(clean) <= max_len:
        return clean
    cut = clean[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–")
    return f"{cut} …"


def extract_show_id(spotify_url: str) -> str:
    m = re.search(r"/show/([A-Za-z0-9]+)", spotify_url)
    if not m:
        raise ValueError(f"Could not extract Spotify show ID from {spotify_url!r}")
    return m.group(1)


def fetch_latest_from_embed(show_id: str) -> dict[str, Any]:
    embed_page_url = f"https://open.spotify.com/embed/show/{show_id}"
    body = http_get(embed_page_url).decode("utf-8", errors="replace")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', body, re.S)
    if not m:
        raise RuntimeError("Spotify embed page did not contain __NEXT_DATA__ JSON")
    payload = json.loads(m.group(1))
    entity = (
        payload.get("props", {})
        .get("pageProps", {})
        .get("state", {})
        .get("data", {})
        .get("entity", {})
    )
    ep_id = entity.get("id")
    if not ep_id or entity.get("type") != "episode":
        raise RuntimeError("Unexpected Spotify embed payload structure")

    title = normalize_title(entity.get("title") or entity.get("name") or "")
    iso_date = (entity.get("releaseDate") or {}).get("isoString") or datetime.now(timezone.utc).isoformat()
    duration_ms = int(entity.get("duration") or 0)
    is_explicit = bool(entity.get("isExplicit"))
    has_video = bool(entity.get("hasVideo", True))

    return {
        "id": ep_id,
        "shortNum": extract_short_num(title),
        "title": title,
        "date": format_german_date(iso_date),
        "duration": format_duration_ms(duration_ms),
        "tag": format_tag(has_video, is_explicit),
        "summary": "Neue Folge von LeYa – Dein Buchpodcast auf Spotify.",
        "url": f"https://open.spotify.com/episode/{ep_id}",
        "embedUrl": f"https://open.spotify.com/embed/episode/{ep_id}/video?utm_source=oembed",
    }


def fetch_summary_from_rss(rss_url: str, target_title: str) -> str:
    if not rss_url:
        return ""
    try:
        xml_bytes = http_get(rss_url)
        root = ET.fromstring(xml_bytes)
    except Exception as exc:
        print(f"Note: could not read optional RSS feed ({exc})", file=sys.stderr)
        return ""

    norm_target = re.sub(r"\W+", "", target_title.lower())
    for item in root.findall("./channel/item"):
        item_title = (item.findtext("title") or "").strip()
        if re.sub(r"\W+", "", item_title.lower()) == norm_target:
            desc = item.findtext("description") or ""
            return trim_summary(desc)
    return ""


def fetch_summary_from_spotify_api(ep_id: str) -> str:
    client_id = os.environ.get("SPOTIFY_CLIENT_ID", "").strip()
    client_secret = os.environ.get("SPOTIFY_CLIENT_SECRET", "").strip()
    if not client_id or not client_secret:
        return ""
    try:
        auth = base64.b64encode(f"{client_id}:{client_secret}".encode("utf-8")).decode("ascii")
        token_req = urllib.request.Request(
            "https://accounts.spotify.com/api/token",
            data=urllib.parse.urlencode({"grant_type": "client_credentials"}).encode("utf-8"),
            headers={
                "Authorization": f"Basic {auth}",
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": USER_AGENT,
            },
            method="POST",
        )
        with urllib.request.urlopen(token_req, timeout=15) as resp:
            token = json.loads(resp.read().decode("utf-8")).get("access_token")
        if not token:
            return ""
        ep_data = json.loads(
            http_get(
                f"https://api.spotify.com/v1/episodes/{ep_id}?market=DE",
                headers={"Authorization": f"Bearer {token}"},
            ).decode("utf-8")
        )
        return trim_summary(ep_data.get("description") or "")
    except Exception as exc:
        print(f"Note: Spotify Web API enrichment skipped ({exc})", file=sys.stderr)
        return ""


def is_non_explicit(ep: dict[str, Any]) -> bool:
    return "ohne Login" in (ep.get("tag") or "")


def merge_episodes(existing: list[dict[str, Any]], latest: dict[str, Any], limit: int = 4) -> list[dict[str, Any]]:
    # If the latest episode is already first, keep existing curated list unchanged
    if existing and existing[0].get("id") == latest["id"]:
        return existing

    # Remove duplicate if latest was already lower in the list
    ordered = [latest] + [ep for ep in existing if ep.get("id") != latest["id"]]
    if len(ordered) <= limit:
        return ordered

    top = ordered[:limit]
    if any(is_non_explicit(ep) for ep in top):
        return top

    # Keep the newest non-explicit episode in slot 4 so logged-out visitors can play it
    fallback = next((ep for ep in ordered[limit:] if is_non_explicit(ep)), None)
    if fallback:
        return ordered[: limit - 1] + [fallback]
    return top


def main() -> int:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    podcast = data["podcast"]
    show_id = extract_show_id(podcast["spotifyUrl"])

    latest = fetch_latest_from_embed(show_id)
    existing = podcast.get("episodes") or []

    if existing and existing[0].get("id") == latest["id"]:
        print(f"Podcast already up to date ({latest['shortNum']}: {latest['title']}).")
        return 0

    # Try enriching summary via optional Spotify Web API or RSS feed
    enriched_summary = (
        fetch_summary_from_spotify_api(latest["id"])
        or fetch_summary_from_rss(podcast.get("rssUrl", ""), latest["title"])
    )
    if enriched_summary:
        latest["summary"] = enriched_summary

    updated = merge_episodes(existing, latest, limit=4)
    podcast["episodes"] = updated
    DATA_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Synced new podcast episode: {latest['shortNum']} – {latest['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
