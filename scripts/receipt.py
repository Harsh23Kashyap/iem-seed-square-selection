"""Run one command and keep a gzip receipt: python scripts/receipt.py <receipt.json.gz> -- <cmd ...>"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit")))
from prt.integrity import run_with_receipt  # noqa: E402

sep = sys.argv.index("--")
r = run_with_receipt(sys.argv[sep + 1:], sys.argv[1], timeout=3600)
sys.stdout.write(r["stdout"][-2000:])
sys.stderr.write(r["stderr"][-2000:])
sys.exit(r["returncode"] if r["returncode"] is not None else 124)
