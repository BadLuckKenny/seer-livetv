#!/usr/bin/env python3
"""Builds a "major channels" M3U from iptv-org's US list, keeping only official free streams.

Keeps a channel only if (1) its name is in LINEUP below and (2) its stream comes from the
network's own servers or a free ad-supported service (Pluto, Roku, Vizio, Samsung, Tubi, Xumo...).
Run: python3 build_lineup.py [output.m3u]   (downloads the latest list each time)
"""
import re, sys, urllib.request

SOURCE = "https://iptv-org.github.io/iptv/countries/us.m3u"

# Channel name (as iptv-org writes it, without the "(1080p)" part) -> guide group in Jellyfin.
LINEUP = {
    # News
    "ABC News Live 1": "News", "CBS News 24/7": "News", "NBC News NOW": "News",
    "LiveNOW from FOX": "News", "Fox Weather": "News", "Scripps News": "News",
    "Reuters TV": "News", "Bloomberg TV Live Event": "News", "Newsmax 2": "News",
    "CNN Originals": "News", "Court TV": "News", "AccuWeather NOW": "News",
    "CBS News New York": "News", "CBS News Los Angeles": "News", "Dateline 24/7": "News",
    # Entertainment
    "ION TV": "Entertainment", "ION Plus": "Entertainment", "ION Mystery": "Entertainment",
    "Hallmark Movies & More": "Entertainment", "AMC Thrillers": "Entertainment",
    "E! Keeping Up": "Entertainment", "Grit Xtra": "Entertainment", "Bounce XL": "Entertainment",
    "Judge Nosey": "Entertainment", "History Hit": "Entertainment",
    "Antiques Roadshow UK": "Entertainment",
    # Kids
    "PBS Kids": "Kids", "PBS Kids Pacific": "Kids", "MeTV Toons": "Kids", "Baby Shark TV": "Kids",
    "HappyKids": "Kids", "Kartoon Channel!": "Kids", "Lego Channel": "Kids", "Ninja Kidz TV": "Kids",
    "Ryan and Friends": "Kids", "ToonGoggles": "Kids", "TG Junior": "Kids",
    # Holiday
    "Stingray Greatest Holiday Hits": "Holiday",
    # Sports
    "Fox Deportes": "Sports", "beIN SPORTS XTRA": "Sports", "ACC Digital Network": "Sports",
    "CBS Sports HQ": "Sports", "NBC Sports NOW": "Sports", "Stadium": "Sports",
}

# Streams must come from one of these (official network CDNs and free ad-supported services).
OFFICIAL = re.compile(r"(amagi\.tv|wurl\.(tv|com)|roku\.com|tubi\.io|nbcuni\.com|cbsnews\.com|"
                      r"abcnews-livestreams\.akamaized\.net|bloomberg\.com|transmit\.live|uplynk\.com|"
                      r"weigel\d*\.akamaized\.net|pluto\.tv|samsung|xumo|cbssports|nbcsports|"
                      r"reuters|scripps|newsmax|courttv|accuweather|pbskids\.org|cloudfront\.net)", re.I)

# Cable-style channel numbers: each group starts at its own hundred, in LINEUP order.
GROUP_BASE = {"News": 101, "Entertainment": 201, "Sports": 301, "Kids": 401, "Holiday": 501}


def number_channels(entries):
    """entries: list of (base_name, extinf, extra_lines, url). Returns them sorted, with tvg-chno set."""
    order = list(LINEUP)
    entries.sort(key=lambda e: (GROUP_BASE.get(LINEUP[e[0]], 900), order.index(e[0])))
    next_num = dict(GROUP_BASE)
    out = []
    for base, inf, extra, url in entries:
        group = LINEUP[base]
        num = next_num.get(group, 901)
        next_num[group] = num + 1
        inf = re.sub(r'\s*tvg-chno="[^"]*"', "", inf)
        inf = inf.replace("#EXTINF:-1", f'#EXTINF:-1 tvg-chno="{num}"', 1)
        out.append((inf, extra, url))
    return out


def main(out_path):
    text = urllib.request.urlopen(SOURCE, timeout=60).read().decode("utf-8", "replace")
    lines, entries, found, cur = text.splitlines(), [], set(), []
    for line in lines:
        if line.startswith("#EXTINF"):
            cur = [line]
        elif line.startswith("#EXTVLCOPT") and cur:
            cur.append(line)
        elif line.strip() and not line.startswith("#") and cur:
            inf, url = cur[0], line.strip()
            name = inf.rsplit(",", 1)[-1].strip()
            base = re.sub(r"\s*\((\d+p)\)|\s*\[.*?\]", "", name).strip()
            host = re.sub(r"^https?://([^/:]+).*", r"\1", url)
            if (base in LINEUP and base not in found and OFFICIAL.search(host)
                    and not re.match(r"^\d+\.\d+\.\d+\.\d+$", host) and "[Geo-blocked]" not in name):
                inf = re.sub(r'group-title="[^"]*"', f'group-title="{LINEUP[base]}"', inf)
                inf = inf.rsplit(",", 1)[0] + "," + base
                entries.append((base, inf, cur[1:], url))
                found.add(base)
            cur = []
    out = ["#EXTM3U"]
    for inf, extra, url in number_channels(entries):
        out += [inf] + extra + [url]
    open(out_path, "w", encoding="utf-8").write("\n".join(out) + "\n")
    missing = sorted(set(LINEUP) - found)
    print(f"Wrote {len(found)} channels to {out_path}")
    if missing:
        print("Not available as an official free stream right now: " + ", ".join(missing))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "major-us.m3u")
