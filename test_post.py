"""python3 test_post.py — publish() makes the right calls and records .posted."""
import os, pathlib, shutil, tempfile, unittest
from unittest import mock
import post


class PublishTest(unittest.TestCase):
    def test_carousel_flow(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        d = tmp / "posts" / "2026-11-28"
        d.mkdir(parents=True)
        for n in ("01", "02"):
            (d / f"{n}.jpg").write_bytes(b"x")
        (d / "caption.txt").write_text("hi")
        calls = []

        def fake(method, path, **p):
            calls.append((method, path, p))
            if method == "GET":
                return {"status_code": "FINISHED"}
            return {"id": f"id{len(calls)}"}

        env = {"GITHUB_REPOSITORY": "o/r", "GITHUB_SHA": "abc"}
        with mock.patch.object(post, "ROOT", tmp), mock.patch.object(post, "call", fake), mock.patch.dict(os.environ, env):
            dd, imgs, cap, probs = post.load("2026-11-28")
            self.assertEqual(probs, [])
            post.publish(dd, imgs, cap)
        posts = [c for c in calls if c[0] == "POST"]
        self.assertEqual(posts[0][2]["image_url"], "https://raw.githubusercontent.com/o/r/abc/posts/2026-11-28/01.jpg")
        self.assertEqual(posts[2][2]["media_type"], "CAROUSEL")
        self.assertEqual(posts[2][2]["caption"], "hi")
        self.assertEqual(posts[3][1], "me/media_publish")
        self.assertTrue((d / ".posted").exists())
        shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
