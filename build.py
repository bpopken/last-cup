#!/usr/bin/env python3
"""Build Last Cup's web folder for the iOS app.

The web app is one self-contained index.html with no build step, so the "build" copies it and
its manifest and icons into www/, the folder Capacitor bundles into the iOS app (capacitor.config.json: webDir).
GitHub Pages keeps serving the repo root, so the live site doesn't depend on this.

    python3 build.py          # copy into www/
    npm run sync              # build, then npx cap sync ios
"""
import os, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "www")
FILES = ["index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "apple-touch-icon.png", "og.png"]

def main():
    missing = [f for f in FILES if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        sys.exit("Missing: " + ", ".join(missing))
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    if "\u2014" in html:
        sys.exit("index.html has an em dash; the project rules don't allow them")
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    for f in FILES:
        shutil.copy2(os.path.join(ROOT, f), os.path.join(OUT, f))
    print(f"Copied {len(FILES)} files to www/ ({len(html)//1024} KB index.html)")

if __name__ == "__main__":
    main()
