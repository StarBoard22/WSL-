import time, hashlib, requests
from pathlib import Path
from urllib.robotparser import RobotFileParser

UA = "surf-dataset-project (your-real@email.com)"  # use your real email
HEADERS = {"User-Agent": UA}
RAW = Path("raw"); RAW.mkdir(exist_ok=True)

_robots = requests.get("https://www.worldsurfleague.com/robots.txt", headers=HEADERS, timeout=30)
rp = RobotFileParser()
rp.parse(_robots.text.splitlines())

def allowed(url):
    return rp.can_fetch(UA, url)

def fetch(url, delay=2, retries=3):
    if not allowed(url):
        raise RuntimeError(f"Blocked by robots.txt: {url}")
    path = RAW / (hashlib.md5(url.encode()).hexdigest() + ".html")
    if path.exists():
        return path.read_text(encoding="utf-8")
    for attempt in range(retries):
        r = requests.get(url, headers=HEADERS, timeout=30)
        if r.status_code == 200:
            path.write_text(r.text, encoding="utf-8")
            time.sleep(delay)
            return r.text
        time.sleep(delay * (attempt + 2))
    raise RuntimeError(f"Failed: {url} ({r.status_code})")