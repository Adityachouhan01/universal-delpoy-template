import json
import os
import shutil
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

root = Path.cwd().resolve()
stage = Path(os.environ["RUNNER_TEMP"]) / "pages-site"
base = "/" + os.getenv("PAGES_BASE", "").strip("/")
base = base.rstrip("/") + "/"
cfgfile = root / "pages.config.json"
cfg = json.loads(cfgfile.read_text()) if cfgfile.exists() else {}
skip = set("node_modules dist build out coverage src server api backend tests test scripts __pycache__".split())
assets = set("html htm css js mjs svg png jpg jpeg gif webp avif ico woff woff2 ttf mp4 webm mp3 wasm webmanifest".split())

def fail(message):
    raise SystemExit(message)

def inside(parent, value):
    p = (parent / value).resolve()
    if not p.is_relative_to(parent):
        fail("Path outside project: " + str(value))
    return p

def scan(folder, detect=False):
    for directory, dirs, files in os.walk(folder):
        d = Path(directory)
        dirs[:] = [n for n in dirs if not n.startswith(".") and n not in skip and not (d/n).is_symlink()]
        yield d, files
        if detect and "package.json" in files:
            dirs.clear()

if "root" in cfg:
    project = inside(root, cfg["root"])
else:
    choices = [d for d, files in scan(root, True) if {"index.html","package.json"} & set(files)]
    if len(choices) != 1:
        fail(f"Expected one project, found {choices}. Set root in pages.config.json.")
    project = choices[0]
source = project
manifest = project / "package.json"
if manifest.exists():
    pkg = json.loads(manifest.read_text())
    deps = pkg.get("dependencies", {}) | pkg.get("devDependencies", {})
    cmd = pkg.get("scripts", {}).get("build", "")
    vite = "vite" in deps and "vite build" in cmd
    cra = "react-scripts" in deps and "react-scripts build" in cmd
    if not cmd or not (vite or cra or cfg.get("output")):
        fail("Select a static frontend or configure a static export and its output directory. Pages cannot run a server.")
    source = inside(project, cfg.get("output", "dist" if vite else "build"))
    if source == project or source.exists():
        fail("Build output must be a fresh subdirectory. Remove committed output or choose a fresh output path.")
    if not (project / "package-lock.json").is_file():
        fail("Commit package-lock.json beside package.json for npm ci.")
    env = os.environ | {"PUBLIC_URL": base, "PAGES_BASE": base, "GENERATE_SOURCEMAP":"false"}
    subprocess.run(["npm","ci"], cwd=project, env=env, check=True)
    subprocess.run(["npm","run","build"] + (["--","--base",base] if vite else []), cwd=project, env=env, check=True)
elif any((project / name).exists() for name in ["manage.py","requirements.txt","composer.json","Gemfile","go.mod"]):
    fail("Backend project detected. Select a dedicated static frontend directory.")
if not (source / "index.html").is_file() or not source.resolve().is_relative_to(project):
    fail(f"Missing static index.html in {source}. Check root or output.")
stage.mkdir(exist_ok=False)
for directory, files in scan(source):
    for name in files:
        p = directory / name
        if name.startswith(".") or p.is_symlink() or p.suffix.lower()[1:] not in assets:
            continue
        dest = stage / p.relative_to(source)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)

class Check(HTMLParser):
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        ref = a.get("src") if tag in ("script","img") else a.get("href") if tag == "link" and a.get("rel") == "stylesheet" else None
        if not ref:
            return
        url = urlsplit(ref)
        if url.scheme or url.netloc or not url.path:
            return
        path = unquote(url.path)
        if path.startswith("/"):
            if not path.startswith(base):
                fail(f"{page.name}: {ref} is outside {base}. Use a relative URL or configure the framework base.")
            target = stage / path[len(base):]
        else:
            target = page.parent / path
        if not target.resolve().is_relative_to(stage.resolve()) or not target.is_file():
            fail(f"{page.name}: missing staged asset {ref}. Check spelling, file type and base path.")

for page in stage.rglob("*.html"):
    Check().feed(page.read_text(encoding="utf-8-sig"))
print(f"Validated {source.relative_to(root)} for {base}")
