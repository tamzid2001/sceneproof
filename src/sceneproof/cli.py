"""CLI: python -m sceneproof demo | verify --seed 7 | counterfactual ..."""
from __future__ import annotations
import argparse, json, sys
from .engine import Engine
from .ledger import ApprovalRequired
from .models import Intervention
from .scene import generate

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="sceneproof")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("demo", "verify"):
        s = sub.add_parser(name); s.add_argument("--seed", type=int, default=7)
    c = sub.add_parser("counterfactual")
    c.add_argument("--seed", type=int, default=7); c.add_argument("--action", default="move")
    c.add_argument("--object", default="crate-b"); c.add_argument("--dx", type=float, default=0.0)
    c.add_argument("--dy", type=float, default=0.0); c.add_argument("--approve", action="store_true")
    c.add_argument("--approver", default="cli-operator")
    inspect = sub.add_parser("inspect", help="Review local geometry without model calls")
    inspect.add_argument("input", help="Scene JSON file or - for standard input")
    inspect.add_argument("--compare", help="Second scene JSON file")
    a = p.parse_args(argv)
    if a.cmd == "inspect":
        from .review import compare_packet, scene_document, scene_packet

        def read(name):
            if name == "-":
                return scene_document(sys.stdin.buffer.read(65537))
            with open(name, "rb") as stream:
                return scene_document(stream.read(65537))

        try:
            first = read(a.input)
            if a.compare is None:
                packet = scene_packet(first)
                verdict = packet["verdict"]
            else:
                packet = compare_packet(first, read(a.compare))
                verdict = packet["after"]["verdict"]
        except (ValueError, OSError) as exc:
            print(json.dumps({"error": str(exc)}), file=sys.stderr)
            return 2
        print(json.dumps(packet, indent=2, sort_keys=True, allow_nan=False))
        return 0 if verdict["feasible"] else 1
    eng, scene = Engine(), generate(a.seed)
    try:
        if a.cmd in ("demo", "verify"):
            rep = eng.run(scene)
        else:
            iv = Intervention(a.action, a.object, dx=a.dx, dy=a.dy)
            rep = eng.run(scene, iv, approver=a.approver if a.approve else None, approved=a.approve)
    except ValueError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    except ApprovalRequired as e:
        print(json.dumps({"status": "APPROVAL_REQUIRED", "detail": str(e)}), file=sys.stderr); return 3
    print(json.dumps(rep.to_dict(), indent=2))
    print(f"\nledger_head={rep.ledger_head} chain_valid={eng.ledger.verify_chain()} source={rep.explanation_source}")
    print(rep.explanation)
    return 0 if (rep.intervened or rep.baseline).feasible else 1

if __name__ == "__main__":
    raise SystemExit(main())
