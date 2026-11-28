"""Check that the C4 model and spec.md agree (used by /gdd:specreview, /gdd:specstate, /gdd:specclose and CI).

Reads `likec4 export json` output and ../spec.md, then reports:
  * model elements (containers, stores, components, interfaces) without `metadata.spec`;
  * spec references (F-NN, BR-NN, SC-NN, ERR-NN, §N.N, ranges like F-10..F-17) that don't exist in spec.md;
  * F-NN features in spec.md that no model element or relation references;
  * elements whose status tag is missing or not exactly one of implemented/partial/planned
    (#extra elements — code not in the target — must carry no status tag and need no spec ids);
  * task tags (#task_<stem>, tasks.c4) without a matching tasks/<stem>.md (stale), and task files
    without any tagged element (reported as notes, not failures).

Usage: npm run check   (= likec4 validate && likec4 export json -o dist/model.json . && python3 check_spec_refs.py dist/model.json)
Exit code 1 when any problem is found.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = (HERE.parent / "spec.md").read_text()

TASKS = HERE.parent / "tasks"
STATUS_TAGS = {"implemented", "partial", "planned"}
STATUS_KINDS = {"system", "container", "store", "component", "interface"}
REF = re.compile(r"(F|BR|SC|ERR)-(\d+)(?:\.\.(?:\1-)?(\d+))?|§(\d+\.\d+)(?:[–-](\d+\.\d+))?")


def spec_ids():
    ids = set(re.findall(r"^### (F-\d+):", SPEC, re.M))
    ids |= set(re.findall(r"^\| ((?:BR|SC|ERR)-\d+) \|", SPEC, re.M))
    ids |= {"§" + s for s in re.findall(r"^#{2,3} (\d+\.\d+)\b", SPEC, re.M)}
    return ids


def expand(text):
    for m in REF.finditer(text):
        if m.group(1):
            prefix, lo, hi = m.group(1), int(m.group(2)), m.group(3)
            for n in range(lo, int(hi) + 1 if hi else lo + 1):
                yield f"{prefix}-{n:02d}"
        else:
            lo, hi = m.group(4), m.group(5)
            if not hi:
                yield "§" + lo
            else:
                major, a = lo.split(".")
                _, b = hi.split(".")
                for n in range(int(a), int(b) + 1):
                    yield f"§{major}.{n}"


def task_tag(stem):
    return "task_" + re.sub(r"[^A-Za-z0-9]", "_", stem)


def main(path):
    model = json.loads(Path(path).read_text())
    known = spec_ids()
    problems, notes, referenced, task_tags = [], [], set(), set()

    items = [("element", k, v) for k, v in model["elements"].items()]
    items += [("relation", f"{v['source']['model'] if isinstance(v['source'], dict) else v['source']} -> "
               f"{v['target']['model'] if isinstance(v['target'], dict) else v['target']}", v)
              for v in model["relations"].values()]

    for what, name, obj in items:
        tags = set(obj.get("tags") or [])
        task_tags |= {t for t in tags if t.startswith("task_")}
        if what == "element" and "extra" in tags:
            if tags & STATUS_TAGS:
                problems.append(f"#extra element must not carry a status tag: {name}")
            continue
        ref = (obj.get("metadata") or {}).get("spec")
        if isinstance(ref, list):
            ref = " ".join(ref)
        if what == "element" and obj.get("kind") in STATUS_KINDS - {"system"} and not ref:
            problems.append(f"no spec reference: {name}")
        for rid in expand(ref or ""):
            referenced.add(rid)
            if rid not in known:
                problems.append(f"unknown spec id {rid} in {what} {name}")
        if what == "element" and obj.get("kind") in STATUS_KINDS:
            status = STATUS_TAGS & tags
            if len(status) != 1:
                problems.append(f"status tag count {len(status)} on {name}")

    for fid in sorted(i for i in known if i.startswith("F-")):
        if fid not in referenced:
            problems.append(f"feature {fid} not referenced by the model")

    task_files = {task_tag(f.stem): f.name for f in TASKS.glob("*.md") if f.name != "PLAN.md"} if TASKS.is_dir() else {}
    for t in sorted(task_tags - set(task_files)):
        problems.append(f"stale task tag #{t}: no matching file in tasks/")
    for t in sorted(set(task_files) - task_tags):
        notes.append(f"task {task_files[t]} has no tagged model elements (tasks.c4)")

    for n in notes:
        print("·", n)
    for p in problems:
        print("✗", p)
    print(f"{len(problems)} problem(s); {len(referenced & known)} spec ids referenced")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else HERE / "dist" / "model.json"))
