"""Access check and inventory for the Farmtech data and documents.

Usage:
    python src/check_access.py urls
    python src/check_access.py inventory <folder> [--out data/access_log.md]

`urls` records the HTTP status of each public source.
`inventory` counts images per class folder and writes a SHA-256 manifest so
the split can be frozen and audited. Both append to the access log.
"""
import argparse
import hashlib
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

URLS = {
    "CCMT dataset DOI": "https://doi.org/10.17632/bwh3zbpkpv.1",
    "CCMT dataset page": "https://data.mendeley.com/datasets/bwh3zbpkpv",
    "FAO 2021 general guidelines (DOI)": "https://doi.org/10.4060/cb7549en",
    "FAO 2021 general guidelines (PDF)": "https://openknowledge.fao.org/server/api/core/bitstreams/a721f76e-2cf5-4dad-b3b1-6d1c07e3d481/content",
    "FAO Guidance Note 5 (PDF)": "https://openknowledge.fao.org/server/api/core/bitstreams/98d120e3-f29d-4696-86ec-c59111b1a855/content",
}
IMAGE_EXT = {".jpg", ".jpeg", ".png"}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def check_url(url, timeout=30):
    """Return (status, note). Never raises: failures are recorded, not hidden."""
    req = urllib.request.Request(url, headers={"User-Agent": "farmtech-access-check/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.headers.get("Content-Type", "")
    except Exception as e:  # network errors, HTTP errors, timeouts
        return None, f"{type(e).__name__}: {e}"


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def inventory(folder):
    """Return {class_name: [(relative_path, sha256), ...]} for image files."""
    root = Path(folder)
    if not root.is_dir():
        raise FileNotFoundError(f"Folder not found: {root}")
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix.lower() in IMAGE_EXT:
            cls = p.parent.name
            result.setdefault(cls, []).append((str(p.relative_to(root)), sha256(p)))
    return result


def append_log(out, text):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "a", encoding="utf-8") as f:
        f.write(text)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("urls")
    inv = sub.add_parser("inventory")
    inv.add_argument("folder")
    for p in sub.choices.values():
        p.add_argument("--out", default="data/access_log.md")
    args = ap.parse_args(argv)

    if args.cmd == "urls":
        lines = [f"\n## URL check, {now()}\n", "| Source | Status | Note |", "|---|---|---|"]
        for name, url in URLS.items():
            status, note = check_url(url)
            lines.append(f"| {name} | {status if status else 'FAILED'} | {note} |")
            print(name, status, note)
        append_log(args.out, "\n".join(lines) + "\n")
    else:
        inv = inventory(args.folder)
        total = sum(len(v) for v in inv.values())
        lines = [f"\n## Inventory of {args.folder}, {now()}\n", f"Total images: {total}\n", "| Class | Images |", "|---|---|"]
        for cls, files in inv.items():
            lines.append(f"| {cls} | {len(files)} |")
        append_log(args.out, "\n".join(lines) + "\n")
        manifest = Path(args.out).with_name("manifest_sha256.tsv")
        with open(manifest, "w", encoding="utf-8") as f:
            for cls, files in inv.items():
                for rel, digest in files:
                    f.write(f"{cls}\t{rel}\t{digest}\n")
        print(f"{total} images in {len(inv)} classes; manifest: {manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
