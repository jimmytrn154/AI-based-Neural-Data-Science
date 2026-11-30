"""Build the file inventory and a ZIP containing the whole reproducible package."""
import csv
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main():
    root = Path(__file__).resolve().parents[1]
    excluded = {"FILE_MANIFEST.csv", "SHA256SUMS.txt"}
    files = sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.name not in excluded
        and "__pycache__" not in p.parts and p.suffix != ".pyc"
    )
    rows = [{"path": p.relative_to(root).as_posix(),
             "size_bytes": p.stat().st_size,
             "sha256": sha(p)}
            for p in files]
    with (root / "FILE_MANIFEST.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["path", "size_bytes", "sha256"])
        writer.writeheader()
        writer.writerows(rows)
    (root / "SHA256SUMS.txt").write_text(
        "".join(f"{r['sha256']}  {r['path']}\n" for r in rows), encoding="utf-8")
    destination = root.parent / "P2_3_Seonwoo_Team_Handoff_Updated.zip"
    with ZipFile(destination, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for p in files + [root / name for name in sorted(excluded)]:
            z.write(p, arcname=(Path(root.name) / p.relative_to(root)).as_posix())
    with ZipFile(destination) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError(f"ZIP CRC failed: {bad}")
    print(json.dumps({"status": "PASS", "zip": str(destination),
                      "data_code_result_files": len(rows),
                      "size_bytes": destination.stat().st_size,
                      "sha256": sha(destination)}, indent=2))


if __name__ == "__main__":
    main()
