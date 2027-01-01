"""python3 -m unittest discover -s tests"""
import json
import os
import sys
import unittest
import urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
import gh_asset  # noqa: E402

RX = r"bin-ubuntu-vulkan-x64\.(tar\.gz|zip)$"


def rel(tag, *names, **kw):
    return dict(tag_name=tag, assets=[{"name": n, "browser_download_url": "https://dl/%s/%s" % (tag, n)} for n in names], **kw)


def build(tag):
    return rel(tag, "llama-%s-bin-ubuntu-x64.tar.gz" % tag, "llama-%s-bin-ubuntu-vulkan-x64.tar.gz" % tag)


def server(latest=None, nightly=None, tags=(), listing=()):
    def get(url, api=True):
        if url.endswith("/releases/latest"):
            found = latest
        elif "/releases/tags/" in url:
            found = {r["tag_name"]: r for r in tags}.get(url.rsplit("/", 1)[1])
        elif "/releases?" in url:
            found = list(listing)
        else:
            return nightly
        if found is None:
            raise urllib.error.HTTPError(url, 404, "Not Found", None, None)
        return json.dumps(found)
    return get


class FindTests(unittest.TestCase):
    def find(self, **kw):
        r = gh_asset.find("a/b", RX, get=server(**kw))
        return r and r[0]

    def test_latest_release_has_the_build(self):
        self.assertEqual(self.find(latest=build("b100")), "b100")

    def test_stable_release_points_at_its_nightly(self):
        self.assertEqual(self.find(latest=rel("v1.3.0", "nightly-tag.txt"), nightly="b13865\n",
                                   tags=[build("b13865")], listing=[build("b13880")]), "b13865")

    def test_falls_back_to_newest_release_with_a_build(self):
        self.assertEqual(self.find(latest=rel("v1.3.0", "nightly-tag.txt"), nightly="b1",
                                   listing=[build("b9") | {"draft": True}, rel("v1.3.0"), build("b8"), build("b7")]), "b8")

    def test_only_prereleases(self):
        self.assertEqual(self.find(listing=[build("b5")]), "b5")

    def test_odd_nightly_tag_is_ignored(self):
        self.assertEqual(self.find(latest=rel("v1", "nightly-tag.txt"), nightly="../../evil", listing=[build("b2")]), "b2")

    def test_nothing_matches(self):
        self.assertIsNone(self.find(latest=rel("v1"), listing=[rel("v1")]))


if __name__ == "__main__":
    unittest.main()
