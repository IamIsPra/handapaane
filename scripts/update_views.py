"""Refresh the disposable Pages build. Never write the credential to disk or logs."""
import datetime as dt
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

def fetch(ids):
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        raise SystemExit("Add YOUTUBE_API_KEY under repository Actions secrets.")
    params = urllib.parse.urlencode(dict(part="statistics", id=",".join(ids),
        fields="items(id,statistics(viewCount))", key=key))
    for attempt in range(3):
        try:
            with urllib.request.urlopen("https://www.googleapis.com/youtube/v3/videos?" + params, timeout=25) as response:
                return json.load(response)["items"]
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise SystemExit(f"YouTube HTTP {error.code}. Check the key, API enablement, restrictions and quota.") from None
        except (OSError, ValueError, KeyError):
            pass
        if attempt < 2:
            time.sleep(2 ** (attempt + 1))
    raise SystemExit("YouTube request failed after three attempts. Retry later.")

def update(folder, request=fetch):
    path = folder / "songs.json"
    songs = json.loads(path.read_text(encoding="utf-8"))
    ids = sorted({s["v"] for s in songs if s.get("v")})
    counts = {}
    for start in range(0, len(ids), 50):
        batch = ids[start:start+50]
        for item in request(batch):
            value = str(item.get("statistics", {}).get("viewCount", ""))
            if item["id"] in batch and value.isdecimal():
                counts[item["id"]] = int(value)
    if not counts:
        raise SystemExit("No view counts returned. Publication cancelled.")
    for song in songs:
        if song.get("v") in counts:
            song["q"] = counts[song["v"]]
        else:
            song.pop("q", None)
    now = dt.datetime.now(ZoneInfo("Asia/Colombo")).strftime("%Y-%m-%d %H:%M")
    page = folder / "index.html"
    html = page.read_text(encoding="utf-8")
    if "{{UPDATED}}" not in html:
        raise SystemExit("Missing date marker. Use the packaged site/index.html.")
    page.write_text(html.replace("{{UPDATED}}", now), encoding="utf-8")
    path.write_text(json.dumps(songs, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Updated {len(counts)} of {len(ids)} YouTube IDs. Kept all {len(songs)} songs. Sri Lanka time {now}.")

if __name__ == "__main__":
    update(Path("site"))
