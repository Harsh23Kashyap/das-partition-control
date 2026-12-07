"""Run the sealed extension once through prt.integrity.run_with_receipt, with credential variables removed.

Usage: python3 scripts/launch_extension.py <out_dir> <receipt_name>
Run it under `python3 -m prt heavy --` from the toolkit directory.
"""
import os
import sys
import time
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, os.environ.get("PRT_TOOLKIT", str(PKG.parents[1] / "toolkit")))
from prt import integrity  # noqa: E402

CREDENTIAL_WORDS = ("AWS", "TOKEN", "SECRET", "PASS", "CRED", "KEY", "AUTH", "COOKIE")


def stamp():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def main(out_dir, receipt_name):
    py = str(PKG / "environment" / ".venv" / "bin" / "python")
    runner = str(PKG / "scripts" / "run_extension.py")
    env = {k: v for k, v in os.environ.items() if not any(w in k.upper() for w in CREDENTIAL_WORDS)}
    inputs = [runner, str(PKG / "src" / "das_eq.py"), str(PKG / "environment" / "uv.lock"), str(PKG / "PROTOCOL.md")]
    print("started", stamp(), flush=True)
    r = integrity.run_with_receipt([py, runner, out_dir], str(PKG / "results" / "receipts" / receipt_name),
                                   cwd=str(PKG), timeout=7200, env=env, inputs=inputs)
    print("finished", stamp())
    print("returncode", r["returncode"], "seconds", r["seconds"], "timed_out", r["timed_out"])
    print(r["stdout"])
    print(r["stderr"][-4000:])
    return 0 if r["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
