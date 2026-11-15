from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sample(pid: int) -> float:
    """
    Read resident memory of a process and its children.

    Args:
        pid: Parent process id.

    Returns:
        RSS in megabytes.
    """
    total = 0
    for d in Path("/proc").glob("[0-9]*"):
        try:
            st = (d / "status").read_text()
            ppid = int(st.split("PPid:")[1].split()[0])
            if int(d.name) == pid or ppid == pid:
                total += int(st.split("VmRSS:")[1].split()[0])
        except (OSError, IndexError, ValueError):
            continue
    return total / 1024


def main(argv: list[str]) -> None:
    """
    Run graft build on one repo copy and print time, memory and output size.

    Args:
        argv: [repo name].

    Returns:
        None.
    """
    repo = HERE / "repos" / argv[0]
    env  = {**os.environ, "HOME": str(HERE / "home"), "DO_NOT_TRACK": "1"}
    t0   = time.time()
    p    = subprocess.Popen([str(HERE / "node_modules/.bin/graft"), "build", str(repo)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
    peak = 0.0
    while p.poll() is None:
        peak = max(peak, sample(p.pid))
        time.sleep(0.4)
        if time.time() - t0 > 400:
            p.kill()
            print("TIMEOUT")
            break
    out = p.communicate()[0]
    gdir = repo / "graft"
    size = sum(f.stat().st_size for f in gdir.rglob("*") if f.is_file()) if gdir.exists() else 0
    nfiles = sum(1 for f in gdir.rglob("*") if f.is_file()) if gdir.exists() else 0
    print(f"{argv[0]}: rc={p.returncode} wall={time.time() - t0:.1f}s peakRSS={peak:.0f}MB graft_dir={size / 1e6:.1f}MB files={nfiles}")
    print(out[-300:])


if __name__ == "__main__":
    main(sys.argv[1:])
