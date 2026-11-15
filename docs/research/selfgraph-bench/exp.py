from __future__ import annotations

import asyncio
import json
import resource
import shutil
import sys
import time
from pathlib import Path

from selfgraph import KuzuStore, SelfGraph

HERE = Path(__file__).resolve().parent
SCHEMA = {
    "entities": [{"name": "Person"}, {"name": "Company"}],
    "relations": [{"type": "WORKS_AT", "from": {"types": ["Person"], "max_count": 1}, "to": {"types": ["Company"]}}],
}


def fresh(name: str) -> Path:
    """
    Create an empty database path for one experiment.

    Args:
        name: Directory name under the work folder.

    Returns:
        The path to hand to KuzuStore.
    """
    root = HERE / "db" / name
    shutil.rmtree(root, ignore_errors=True)
    root.mkdir(parents=True)
    return root / "g.kuzu"


def dir_mb(path: Path) -> float:
    """
    Sum the size of every file under a directory.

    Args:
        path: Directory to measure.

    Returns:
        Size in megabytes.
    """
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file()) / 1e6


async def e1_modes() -> dict:
    """
    Experiment 1: schema max_count contradiction modes and time travel.

    Args:
        None.

    Returns:
        Result dict per mode.
    """
    out: dict = {}
    for mode in ("warn", "supersede", "off"):
        async with SelfGraph(store=KuzuStore(str(fresh(f"e1_{mode}"))), schema=SCHEMA, contradiction=mode) as g:
            warns = []
            for company, when in (("acme", "2020-01-01"), ("globex", "2022-01-01"), ("initech", "2024-01-01")):
                r = await g.insert.facts({
                    "entities": [{"id": "person:ann", "type": "Person", "name": "Ann"}, {"id": f"company:{company}", "type": "Company", "name": company.title()}],
                    "relations": [{"from_entity": "person:ann", "type": "WORKS_AT", "to_entity": f"company:{company}", "event_time": when}],
                })
                warns += [getattr(w, "code", None) or str(w)[:60] for w in (getattr(r, "warnings", None) or [])]
            now = await g.retrieve("where does Ann work")
            y21 = await g.retrieve("where does Ann work", as_of="2021-06-01")
            out[mode] = {"warnings": warns, "now": now.context[:400], "as_of_2021": y21.context[:400]}
    return out


async def e2_noschema() -> dict:
    """
    Experiment 2: conflicting facts with no schema and no LLM.

    Args:
        None.

    Returns:
        What the default level did with the conflict.
    """
    async with SelfGraph(store=KuzuStore(str(fresh("e2")))) as g:
        warns = []
        for company, when in (("acme", "2020-01-01"), ("globex", "2022-01-01")):
            r = await g.insert.facts({
                "entities": [{"id": "person:ann", "type": "Person", "name": "Ann"}, {"id": f"company:{company}", "type": "Company", "name": company.title()}],
                "relations": [{"from_entity": "person:ann", "type": "WORKS_AT", "to_entity": f"company:{company}", "event_time": when}],
            })
            warns += [str(w)[:100] for w in (getattr(r, "warnings", None) or [])]
        now = await g.retrieve("where does Ann work")
        return {"tiers": str(g.tiers), "warnings": warns, "now": now.context[:500]}


async def e3_text() -> dict:
    """
    Experiment 3: LLM-free extraction from conflicting prose.

    Args:
        None.

    Returns:
        Entities and relations extracted by the regex tier.
    """
    texts = [
        "Ann Lee works at Acme. Bob Chen works at Globex.",
        "In 2022, Ann Lee left Acme and joined Globex as CTO.",
        "Acme acquired Beta Corp in 2021. Jane Doe led the deal.",
    ]
    async with SelfGraph(store=KuzuStore(str(fresh("e3")))) as g:
        res = []
        for i, t in enumerate(texts):
            r = await g.insert.text(t, source_id=f"doc{i}")
            res.append({"text": t, "entities": [getattr(e, "name", str(e)) for e in (await g.entities.list(limit=1000)).items][:20] if i == len(texts) - 1 else None})
        rels = (await g.relations.list(limit=1000)).items
        return {"results": res, "relations": [f"{r.from_entity} -{r.type}-> {r.to_entity}" for r in rels]}


async def e4_resolution() -> dict:
    """
    Experiment 4: entity resolution on name variants.

    Args:
        None.

    Returns:
        Entity ids left after inserting variants.
    """
    out: dict = {}
    for mode in ("exact", "default", "fuzzy"):
        async with SelfGraph(store=KuzuStore(str(fresh(f"e4_{mode}"))), resolver=mode) as g:
            await g.insert.facts({"entities": [{"type": "Company", "name": "International Business Machines", "aliases": ["IBM"]}, {"type": "Company", "name": "Acme Corp"}]})
            await g.insert.facts({"entities": [{"type": "Company", "name": "IBM"}, {"type": "Company", "name": "Acme Inc"}, {"type": "Company", "name": "Acme Corporaton"}, {"type": "Company", "name": "Big Blue"}]})
            out[mode] = sorted(e.id for e in (await g.entities.list(limit=1000)).items)
    return out


async def e5_scale(n: int) -> dict:
    """
    Experiment 5: bulk load with job changes under supersede.

    Args:
        n: Number of people.

    Returns:
        Timing, size and memory figures.
    """
    path = fresh(f"e5_{n}")
    companies = max(10, n // 20)
    async with SelfGraph(store=KuzuStore(str(path)), schema=SCHEMA, contradiction="supersede") as g:
        t0 = time.time()
        batch = 2000
        for start in range(0, n, batch):
            ents = [{"id": f"person:p{i}", "type": "Person", "name": f"Person {i}"} for i in range(start, min(n, start + batch))]
            cs = [{"id": f"company:c{i % companies}", "type": "Company", "name": f"Company {i % companies}"} for i in range(start, min(n, start + batch))]
            rels = [{"from_entity": f"person:p{i}", "type": "WORKS_AT", "to_entity": f"company:c{i % companies}", "event_time": "2020-01-01"} for i in range(start, min(n, start + batch))]
            await g.insert.facts({"entities": ents + cs, "relations": rels})
        load = time.time() - t0
        t1 = time.time()
        changed = n // 10
        for start in range(0, changed, batch):
            rels = [{"from_entity": f"person:p{i}", "type": "WORKS_AT", "to_entity": f"company:c{(i + 7) % companies}", "event_time": "2023-01-01"} for i in range(start, min(changed, start + batch))]
            await g.insert.facts({"entities": [], "relations": rels})
        upd = time.time() - t1
        lat = {}
        for label, kw in (("now", {}), ("as_of_2021", {"as_of": "2021-06-01"})):
            t2 = time.time()
            r = await g.retrieve("where does Person 5 work", **kw)
            lat[label] = round(time.time() - t2, 3)
            lat[label + "_ctx"] = r.context[:160].replace("\n", " ")
    return {"n": n, "load_s": round(load, 1), "update_s": round(upd, 1), "changed": changed, "disk_mb": round(dir_mb(path.parent), 1), "peak_rss_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), "latency": lat}


async def main(argv: list[str]) -> None:
    """
    Run the named experiments and print JSON.

    Args:
        argv: Experiment names, e.g. e1 e5:10000.

    Returns:
        None.
    """
    for name in argv:
        t0 = time.time()
        try:
            if name.startswith("e5:"):
                res = await e5_scale(int(name[3:]))
            else:
                res = await {"e1": e1_modes, "e2": e2_noschema, "e3": e3_text, "e4": e4_resolution}[name]()
        except Exception as exc:  # noqa: BLE001
            res = {"error": f"{type(exc).__name__}: {exc}"[:600]}
        print(json.dumps({name: res, "secs": round(time.time() - t0, 1)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:]))
