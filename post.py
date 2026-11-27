#!/usr/bin/env python3
"""Publish today's carousel from posts/<YYYY-MM-DD>/ to Instagram.

posts/<date>/01.jpg, 02.jpg, ...  carousel images in order (JPEG only)
posts/<date>/caption.txt          post text
posts/<date>/.posted              written after publishing, so a rerun never posts twice

Env: IG_TOKEN (Instagram User access token), GITHUB_REPOSITORY, GITHUB_SHA
     (images are fetched by Instagram from raw.githubusercontent.com).

  python3 post.py                 publish today's post (Korea time)
  python3 post.py --date 2026-11-28 --check   validate a folder, publish nothing
"""
import argparse, datetime, json, os, pathlib, sys, time, urllib.parse, urllib.request

API = "https://graph.instagram.com/v22.0"
ROOT = pathlib.Path(__file__).resolve().parent
KST = datetime.timezone(datetime.timedelta(hours=9))


def load(date):
    d = ROOT / "posts" / date
    if not d.is_dir():
        return None
    images = sorted(d.glob("[0-9][0-9].jpg"))
    caption = (d / "caption.txt").read_text().strip()
    problems = []
    if not 2 <= len(images) <= 20:
        problems.append(f"carousel needs 2-20 images, found {len(images)}")
    if len(caption) > 2200:
        problems.append(f"caption is {len(caption)} chars, limit 2200")
    if caption.count("#") > 30:
        problems.append("more than 30 hashtags")
    return d, images, caption, problems


def call(method, path, **params):
    data = urllib.parse.urlencode({**params, "access_token": os.environ["IG_TOKEN"]})
    url = f"{API}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data}")
    else:
        req = urllib.request.Request(url, data=data.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # Meta puts the useful reason in the body; never print the token.
        sys.exit(f"{method} {path} failed {e.code}: {e.read().decode()[:500]}")


def wait_ready(container):
    for _ in range(30):
        status = call("GET", container, fields="status_code")["status_code"]
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"container {container} {status}")
        time.sleep(5)
    sys.exit(f"container {container} not ready after 150s")


def publish(d, images, caption):
    repo, sha = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_SHA"]
    base = f"https://raw.githubusercontent.com/{repo}/{sha}/posts/{d.name}"
    children = []
    for img in images:
        c = call("POST", "me/media", image_url=f"{base}/{img.name}", is_carousel_item="true")["id"]
        wait_ready(c)
        children.append(c)
    carousel = call("POST", "me/media", media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    wait_ready(carousel)
    media = call("POST", "me/media_publish", creation_id=carousel)["id"]
    (d / ".posted").write_text(f"{media}\n{datetime.datetime.now(KST).isoformat()}\n")
    print(f"published {d.name} as media {media}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--date", default=datetime.datetime.now(KST).date().isoformat())
    p.add_argument("--check", action="store_true", help="validate only, publish nothing")
    a = p.parse_args()

    post = load(a.date)
    if post is None:
        print(f"no post scheduled for {a.date}")
        return
    d, images, caption, problems = post
    if problems:
        sys.exit(f"{a.date}: " + "; ".join(problems))
    if (d / ".posted").exists():
        print(f"{a.date} already posted")
        return
    print(f"{a.date}: {len(images)} images, caption {len(caption)} chars")
    if not a.check:
        publish(d, images, caption)


if __name__ == "__main__":
    main()
