#!/usr/bin/env python3
"""Lädt XMLTV-Programmdaten und schreibt eine kompakte JSON-Datei für die Web-App.

Aufruf:
  python scripts/build_epg.py                 # lädt die Quellen aus EPG_SOURCES
  python scripts/build_epg.py --file guide.xml # nutzt eine lokale Datei (zum Testen)

Ausgabe: site/data/epg.json
"""
import argparse
import gzip
import io
import json
import re
import os
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

DEFAULT_SOURCES = "https://epgshare01.online/epgshare01/epg_ripper_DE1.xml.gz"
OUT = os.path.join(os.path.dirname(__file__), "..", "site", "data", "epg.json")
PAST_HOURS = 6          # so viel Vergangenheit behalten
FUTURE_DAYS = 8         # so weit in die Zukunft
DESC_MAX = 400          # Beschreibungen kürzen, damit die Datei klein bleibt


def parse_time(s):
    """XMLTV-Zeit '20261202201500 +0100' -> Unix-Sekunden."""
    s = s.strip()
    if " " in s:
        return int(datetime.strptime(s, "%Y%m%d%H%M%S %z").timestamp())
    return int(datetime.strptime(s[:14] + "+0000", "%Y%m%d%H%M%S%z").timestamp())


def _num(part):
    """'6 / 15' -> 6 (nullbasiert), '' -> None"""
    part = part.split("/")[0].strip()
    return int(part) if part.isdigit() else None


def episode(el, sub, desc):
    """Staffel/Folge als kurzer Text, z. B. 'S3 E12'. Leer, wenn unbekannt."""
    ons = xns = None
    for e in el.findall("episode-num"):
        sys_ = (e.get("system") or "").lower()
        val = (e.text or "").strip()
        if not val:
            continue
        if sys_ == "onscreen" and not ons:
            ons = val
        elif sys_ in ("xmltv_ns", "xmltvns", "") and not xns:
            xns = val
    if ons:
        m = re.match(r"^\s*S\s*(\d+)\s*[ .-]?\s*E\s*(\d+)", ons, re.I)
        if m:
            return f"S{int(m.group(1))} E{int(m.group(2))}"
        m = re.match(r"^\s*E\s*(\d+)\s*$", ons, re.I)
        if m:
            return f"E{int(m.group(1))}"
    if xns and xns.count(".") >= 1:
        parts = xns.split(".")
        se, ep = _num(parts[0]), _num(parts[1])
        if ep is not None:
            return f"S{se + 1} E{ep + 1}" if se is not None else f"E{ep + 1}"
        if se is not None:
            return f"S{se + 1}"
    if ons:
        return ons[:12]
    # Fallback: Angaben im Text, z. B. "Staffel 2, Folge 5"
    for t in (sub, desc[:200]):
        m = re.search(r"Staffel\s*(\d+)\D{0,6}(?:Folge|Episode)\s*(\d+)", t or "", re.I)
        if m:
            return f"S{int(m.group(1))} E{int(m.group(2))}"
    return ""


def open_source(src):
    if src.startswith("http"):
        req = urllib.request.Request(src, headers={"User-Agent": "tv-favoriten/1.0"})
        raw = urllib.request.urlopen(req, timeout=120).read()
    else:
        with open(src, "rb") as f:
            raw = f.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return io.BytesIO(raw)


def text(el, tag):
    """Erster Kind-Text, deutsche Variante bevorzugt."""
    best = None
    for c in el.findall(tag):
        if c.text and c.text.strip():
            if c.get("lang", "").lower().startswith("de"):
                return c.text.strip()
            best = best or c.text.strip()
    return best or ""


def collect(sources):
    now = time.time()
    lo, hi = now - PAST_HOURS * 3600, now + FUTURE_DAYS * 86400
    channels, progs = {}, {}
    for src in sources:
        print(f"Lade {src} …", file=sys.stderr)
        for _, el in ET.iterparse(open_source(src), events=("end",)):
            if el.tag == "channel":
                cid = el.get("id")
                if cid and cid not in channels:
                    icon = el.find("icon")
                    channels[cid] = {
                        "id": cid,
                        "n": text(el, "display-name") or cid,
                        "i": icon.get("src", "") if icon is not None else "",
                    }
                el.clear()
            elif el.tag == "programme":
                try:
                    start, stop = parse_time(el.get("start")), parse_time(el.get("stop") or el.get("start"))
                except (ValueError, TypeError):
                    el.clear(); continue
                if stop < lo or start > hi:
                    el.clear(); continue
                desc = text(el, "desc")
                sub = text(el, "sub-title")
                ep = episode(el, sub, desc)
                if len(desc) > DESC_MAX:
                    desc = desc[:DESC_MAX].rsplit(" ", 1)[0] + " …"
                item = [start, stop, text(el, "title"), sub, desc, text(el, "category"), ep]
                while item and item[-1] == "":
                    item.pop()
                progs.setdefault(el.get("channel"), {})[start] = item  # Duplikate je Startzeit entfernen
                el.clear()
    out_ch = []
    for cid, ch in channels.items():
        p = progs.get(cid)
        if not p:
            continue  # Sender ohne Programm weglassen
        ch["p"] = [p[k] for k in sorted(p)]
        out_ch.append(ch)
    out_ch.sort(key=lambda c: c["n"].lower())
    return {"updated": int(now), "channels": out_ch}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", action="append", help="lokale XMLTV-Datei (mehrfach möglich)")
    args = ap.parse_args()
    sources = args.file or [s.strip() for s in os.environ.get("EPG_SOURCES", DEFAULT_SOURCES).split(",") if s.strip()]
    data = collect(sources)
    if not data["channels"]:
        sys.exit("Keine Programmdaten gefunden – Quelle prüfen.")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    n = sum(len(c["p"]) for c in data["channels"])
    print(f"{len(data['channels'])} Sender, {n} Sendungen -> {os.path.getsize(OUT)//1024} KB", file=sys.stderr)


if __name__ == "__main__":
    main()
