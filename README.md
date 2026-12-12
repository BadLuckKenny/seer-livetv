# Seer Live TV

Channel list and TV guide for Jellyfin Live TV, rebuilt every day by GitHub Actions.

- **Channels:** `lineup.m3u`, major US channels from iptv-org's US list, **official free streams only**
  (network CDNs and free ad-supported services). Edit `LINEUP` in `build_lineup.py` to change it.
- **Guide:** `guide.xml`, built with [iptv-org/epg](https://github.com/iptv-org/epg) for just these channels.

In Jellyfin › Dashboard › Live TV:
- Tuner (M3U): `https://raw.githubusercontent.com/BadLuckKenny/seer-livetv/main/lineup.m3u`
- Guide (XMLTV): `https://raw.githubusercontent.com/BadLuckKenny/seer-livetv/main/guide.xml`
