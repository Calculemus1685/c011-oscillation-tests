"""Reconstruct the original results offline using public inputs and a fresh directory."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

CODE = Path(__file__).resolve().parent
PROJECT = CODE.parent
REQUIRED = set("db.json doi.json db.whl 2012.pdf 2211.14988.pdf 1311.4750.pdf 1502.01550.pdf 1308.0465.pdf".split())


def verify(path, row):
    data = path.read_bytes()
    if len(data) != int(row["bytes"]) or sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"Manifest mismatch for {path}")


def run(script, *args):
    subprocess.run([sys.executable, "-B", CODE/script, *args], check=True)


def reconstruct(raw, out):
    out.mkdir()
    with (CODE/"DATA-MANIFEST.tsv").open() as f:
        manifest = list(csv.DictReader(f, delimiter="\t"))
    run("validate.py", out/"synthetic.json")
    found = set()
    for row in manifest:
        name = Path(row["path"])
        if name.parent == Path("raw") and (name.name in REQUIRED or (raw/name.name).exists()):
            verify(raw/name.name, row)
            found.add(name.name)
    if not REQUIRED <= found:
        raise ValueError("Incomplete manifest")
    print("Verified raw files:", len(found))
    # The original CLI expects a record of the input tables. Generate it here.
    run("extract.py", raw, out/"files")
    files = []
    for row in manifest:
        name = Path(row["path"])
        if name.parent == Path("data"):
            verify(out/"files"/name.name, row)
            files.append(dict(path=str(name), bytes=int(row["bytes"]), sha256=row["sha256"],
                              sealed_path="files/"+name.name))
    if len(files) != 11:
        raise ValueError("Expected eleven tables")
    (out/"SEALED-RECORD.json").write_text(json.dumps(dict(schema_version=1, files=files)))
    run("analyse.py", out, out)
    for name in ("synthetic.json", "analysis.json", "observations.tsv", "figures/test.pdf"):
        generated = out/name if name == "synthetic.json" else out/"results"/name
        print(name, "identical" if generated.read_bytes() == (PROJECT/"results"/name).read_bytes()
              else "differs from archived bytes, check software versions and values")


if __name__ == "__main__":
    reconstruct(*map(Path, sys.argv[1:]))
