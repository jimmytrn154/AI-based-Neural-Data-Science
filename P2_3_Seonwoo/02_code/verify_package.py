"""Verify the supplied SHA-256 file inventory. Standard library only."""
import csv, hashlib, json
from pathlib import Path

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main():
    root=Path(__file__).resolve().parents[1]
    rows=list(csv.DictReader((root/"FILE_MANIFEST.csv").open(encoding="utf-8")))
    failures=[]
    for row in rows:
        f=(root/row["path"]).resolve()
        if root not in f.parents or not f.is_file():
            failures.append({"path":row["path"],"reason":"missing or unsafe path"}); continue
        if f.stat().st_size != int(row["size_bytes"]):
            failures.append({"path":row["path"],"reason":"size mismatch"}); continue
        if sha(f) != row["sha256"]:
            failures.append({"path":row["path"],"reason":"hash mismatch"})
    print(json.dumps({"status":"PASS" if not failures else "FAIL","checked_files":len(rows),"failures":failures},indent=2))
    if failures: raise SystemExit(1)

if __name__=="__main__": main()
