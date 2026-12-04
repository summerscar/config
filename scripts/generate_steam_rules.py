#!/usr/bin/env python3
"""Generate Steam-specific Clash/Mihomo rule-sets.

Goal: Steam download CDN goes DIRECT (fast, no proxy bandwidth), while store /
community traffic still goes through the proxy.

A rule-set YAML only carries a `payload` of domains (or IPs); the policy
(DIRECT / proxy) is chosen where the rule provider is referenced in the main
config. Therefore the two intents must be two separate rule-set files:

    media/steam/steam-download.yaml     -> RULE-SET(steam-download, DIRECT)
    media/steam/steam-proxy.yaml        -> RULE-SET(steam-proxy, <proxy policy>)
    media/steam/steam-download-ip.yaml  -> RULE-SET(steam-download-ip, DIRECT)
                                           (behavior: ipcidr, IP segments only)

Domain sources (researched 2026-12):
  https://linux.do/t/topic/280636
  https://www.icemilk.cc/archives/f5700483.html
  https://robinxb.com/posts/2025/clash-verge-with-steam

Note: Mihomo rule-set payload uses DOMAIN-SUFFIX semantics, so plain domains
cover their subdomains (e.g. `steamcontent.com` covers `*.steamcontent.com`).
Wildcards are intentionally omitted from the payload.
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA_DIR = os.path.join(ROOT, "media", "steam")

RAW = "https://raw.githubusercontent.com/summerscar/config/refs/heads/main/media/steam"

# Download CDN domains -> DIRECT
DOWNLOAD_DOMAINS = [
    # global
    "steamcontent.com",
    "fastly.cdn.steampipe.steamcontent.com",
    "steamcdn-a.akamaihd.net",
    "cm.steampowered.com",
    "steamserver.net",
    "fastly.steamstatic.com",
    # China-mainland download domains
    "dl.steam.clngaa.com",
    "dl.steam.ksyna.com",
    "st.dl.bscstorage.net",
    "st.dl.eccdnx.com",
    "st.dl.pinyuncloud.com",
    "steampipe.steamcontent.tnkjmec.com",
    "cdn.mileweb.cs.steampowered.com.8686c.com",
    "steampowered.com.8686c.com",
    "steamstatic.com.8686c.com",
    "cdn-ws.content.steamchina.com",
    "cdn-qc.content.steamchina.com",
    "cdn-cdn-ali.content.steamchina.com",
    "xz.pphimalayanrt.com",
]

# Download server IP segments -> DIRECT (separate rule-set, behavior: ipcidr)
DOWNLOAD_IPS = [
    "45.121.184.0/24",
    "103.10.124.0/23",
    "103.28.54.0/24",
    "146.66.152.0/24",
    "146.66.155.0/24",
    "153.254.86.0/24",
    "155.133.224.0/22",
    "155.133.232.0/23",
    "155.133.234.0/24",
    "155.133.236.0/22",
    "155.133.240.0/23",
    "155.133.244.0/23",
    "155.133.246.0/24",
    "155.133.248.0/21",
    "162.254.192.0/21",
    "185.25.182.0/23",
    "190.217.32.0/22",
    "192.69.96.0/22",
    "205.196.6.0/24",
    "208.64.200.0/22",
    "208.78.164.0/22",
]

# Store / community / chat / API -> proxy
PROXY_DOMAINS = [
    "store.steampowered.com",
    "steamcommunity.com",
    "steamgames.com",
    "steam-chat.com",
    "api.steampowered.com",
    "steamusercontent.com",
    "steamstatic.com",
    "valvesoftware.com",
    "s.team",
    "underlords.com",
]


def header(title, file_name, behavior, policy_hint):
    return [
        f"# {title}",
        "# Maintained by scripts/generate_steam_rules.py (edit the list there).",
        f"# Rule-set behavior: {behavior}",
        f"# Intended policy: {policy_hint}",
        "#",
        "# Usage in Mihomo main config:",
        "#   rule_providers:",
        "#     <name>:",
        "#       type: http",
        "#       format: yaml",
        f"#       behavior: {behavior}",
        f"#       url: {RAW}/{file_name}",
        f"#       path: ./rule_sets/{file_name}",
        "#       interval: 86400",
        "#   rules:",
        f"#     - RULE-SET(<name>, {policy_hint})",
        "payload:",
    ]


def write_rules(file_name, title, behavior, policy_hint, payload):
    lines = header(title, file_name, behavior, policy_hint)
    lines += [f"  - '{item}'" for item in payload]
    path = os.path.join(MEDIA_DIR, file_name)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {path} ({len(payload)} entries)")


def main():
    os.makedirs(MEDIA_DIR, exist_ok=True)
    write_rules(
        "steam-download.yaml",
        "Steam download CDN domains -> DIRECT",
        "domain",
        "DIRECT",
        sorted(set(DOWNLOAD_DOMAINS)),
    )
    write_rules(
        "steam-proxy.yaml",
        "Steam store / community / chat domains -> proxy",
        "domain",
        "<your proxy policy>",
        sorted(set(PROXY_DOMAINS)),
    )
    write_rules(
        "steam-download-ip.yaml",
        "Steam download server IP segments -> DIRECT",
        "ipcidr",
        "DIRECT",
        DOWNLOAD_IPS,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"generate steam rules failed: {exc}", file=sys.stderr)
        sys.exit(1)
