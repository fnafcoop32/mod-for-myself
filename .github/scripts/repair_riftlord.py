from pathlib import Path
import base64
import gzip

parts = [
    Path(f".github/scripts/repair-part-{index:02d}.b64").read_text(encoding="utf-8").strip()
    for index in range(3)
]
source = gzip.decompress(base64.b64decode("".join(parts)))
exec(compile(source, ".github/scripts/repair_riftlord_impl.py", "exec"))
