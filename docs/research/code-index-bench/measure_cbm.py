from __future__ import annotations

import json
import os
import re
import shutil
import resource
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIN  = HERE / "bin/node_modules/.bin/codebase-memory-mcp"


def dir_size(path: Path) -> int:
    """
    Sum the size of all files under a directory.

    Args:
        path: Directory to measure.

    Returns:
        Total size in bytes.
    """
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) if path.exists() else 0


def _rss_mb() -> float:
    """
    Sum resident memory of every running codebase-memory process.

    Args:
        None.

    Returns:
        Total RSS in megabytes.
    """
    total = 0
    for d in Path("/proc").glob("[0-9]*"):
        try:
            if "codebase-memory" in (d / "cmdline").read_text():
                total += int(re.search(r"VmRSS:\s+(\d+)", (d / "status").read_text()).group(1))
        except (OSError, AttributeError):
            continue
    return total / 1024


def main(argv: list[str]) -> None:
    """
    Index one repository and report wall time, peak RSS and index size.

    Args:
        argv: [repo name, optional extra args JSON].

    Returns:
        None.
    """
    name = argv[0]
    env  = {**os.environ, "CBM_CACHE_DIR": str(HERE / "cache"), "HOME": str(HERE / "home")}
    t0   = time.time()
    p    = subprocess.Popen([str(BIN), "cli", "--quiet", "index_repository", json.dumps({"repo_path": str(HERE / "repos" / name), **({"mode": argv[1]} if len(argv) > 1 else {})})],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
    peak = 0.0
    while p.poll() is None:
        peak = max(peak, _rss_mb())
        free = shutil.disk_usage(HERE).free / 1e9
        if peak > 12000 or free < 4 or time.time() - t0 > 570:
            print(f"GUARD KILL: rss={peak:.0f}MB free={free:.1f}GB t={time.time() - t0:.0f}s cache={dir_size(HERE / 'cache') / 1e6:.0f}MB")
            subprocess.run(["pkill", "-f", "codebase-memory"])
            p.kill()
            break
        time.sleep(0.5)
    out, err = p.communicate()
    proc = subprocess.CompletedProcess(p.args, p.returncode, out, err)
    wall = time.time() - t0
    print(f"{name}: rc={proc.returncode} wall={wall:.1f}s peakRSS={peak:.0f}MB cache={dir_size(HERE / 'cache') / 1e6:.0f}MB")
    print((proc.stdout or proc.stderr)[-600:])


if __name__ == "__main__":
    main(sys.argv[1:])
