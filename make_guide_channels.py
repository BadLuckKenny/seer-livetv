#!/usr/bin/env python3
"""Picks one TV-guide source per channel in lineup.m3u from iptv-org/epg's site list.

Usage: make_guide_channels.py lineup.m3u path/to/iptv-org-epg custom.channels.xml
Writes custom.channels.xml for the guide grabber, and rewrites each channel's tvg-id in
lineup.m3u to the guide's id so Jellyfin matches channels to listings automatically.
"""
import glob, html, re, sys

# Most reliable sources first.
PREFER = ["plex.tv", "xumo.tv", "tvtv.us", "tvpassport.com", "pluto.tv", "tvguide.com",
          "ionplustv.com", "beinsports.com", "gatotv.com", "ontvtonight.com", "i.mjh.nz"]

def rank(site):
    return PREFER.index(site) if site in PREFER else len(PREFER)

def main(m3u, epg_dir, out_xml):
    text = open(m3u, encoding="utf-8").read()
    ids = re.findall(r'tvg-id="([^"]+)"', text)
    want = {i.split("@")[0]: i for i in ids}
    best = {}
    for f in glob.glob(f"{epg_dir}/sites/*/*.channels.xml"):
        site = f.split("/")[-2]
        for m in re.finditer(r"<channel\b([^>]*)>([^<]*)</channel>", open(f, encoding="utf-8", errors="replace").read()):
            a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            x = a.get("xmltv_id", "")
            b = x.split("@")[0]
            if not x or b not in want:
                continue
            score = (rank(site), 0 if a.get("lang", "en") == "en" else 1)
            if b not in best or score < best[b][0]:
                best[b] = (score, site, a, m.group(2), x)
    out = ['<?xml version="1.0" encoding="UTF-8"?>', "<channels>"]
    for b, (_, site, a, name, x) in sorted(best.items()):
        attrs = " ".join(f'{k}="{html.escape(v, quote=True)}"' for k, v in a.items())
        out.append(f"  <channel {attrs}>{name}</channel>")
        text = text.replace(f'tvg-id="{want[b]}"', f'tvg-id="{x}"')
    out.append("</channels>")
    open(out_xml, "w", encoding="utf-8").write("\n".join(out) + "\n")
    open(m3u, "w", encoding="utf-8").write(text)
    print(f"Guide sources found for {len(best)} of {len(ids)} channels")
    print("No guide source: " + ", ".join(sorted(i for b, i in want.items() if b not in best)))

if __name__ == "__main__":
    main(*sys.argv[1:4])
