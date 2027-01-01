#!/usr/bin/env python3
"""Find a downloadable build in a GitHub project's releases.

    gh_asset.py OWNER/REPO ASSET_REGEX      prints "<tag> <url>", or exits 1 with the reason on stderr

Looks at the latest release first. If that one has no matching file, it follows a nightly-tag.txt asset
(llama.cpp's stable releases carry no builds, only the name of the nightly build they were made from), and
after that takes the newest release that does have a match. Set GITHUB_TOKEN to avoid GitHub's limit on
anonymous API calls.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

API = "https://api.github.com/repos/"


def fetch(url, api=True):
    req = urllib.request.Request(url, headers={"User-Agent": "aibox-kit"})
    tok = os.environ.get("GITHUB_TOKEN")
    if api:
        req.add_header("Accept", "application/vnd.github+json")
        if tok:
            req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def match(release, rx):
    for a in release.get("assets") or []:
        if rx.search(a["name"]):
            return release["tag_name"], a["browser_download_url"]
    return None


def find(repo, pattern, get=fetch):
    rx = re.compile(pattern)
    try:
        latest = json.loads(get(API + repo + "/releases/latest"))
    except urllib.error.HTTPError as e:
        if e.code != 404:               # 404 = the project only has pre-releases
            raise
        latest = {}
    hit = match(latest, rx)
    if hit:
        return hit
    for a in latest.get("assets") or []:
        if a["name"] == "nightly-tag.txt":
            tag = get(a["browser_download_url"], api=False).strip()
            if re.fullmatch(r"[A-Za-z0-9._-]+", tag):
                try:
                    hit = match(json.loads(get(API + repo + "/releases/tags/" + tag)), rx)
                except urllib.error.HTTPError as e:
                    if e.code != 404:
                        raise
                if hit:
                    return hit
    for r in json.loads(get(API + repo + "/releases?per_page=30")):
        if not r.get("draft"):
            hit = match(r, rx)
            if hit:
                return hit
    return None


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        res = find(sys.argv[1], sys.argv[2])
    except (OSError, ValueError) as e:
        sys.exit("could not read the releases of %s from GitHub: %s" % (sys.argv[1], e))
    if not res:
        sys.exit("no release of %s has a file matching %s" % (sys.argv[1], sys.argv[2]))
    print(*res)
