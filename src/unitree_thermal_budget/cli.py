"""Command-line interface for unitree-thermal-sim."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .profiles import ROBOT_THERMAL_PROFILES, TASK_PROFILES
from .simulator import format_sweep_markdown, simulate_budget


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-thermal-sim",
        description="Unitree joint torque margin, actuator winding thermal rise & battery endurance simulator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    profiles = sorted(ROBOT_THERMAL_PROFILES.keys())
    tasks = sorted(TASK_PROFILES.keys())

    for cmd_name, desc in (
        ("sim", "Simulate a single operating point."),
        ("demo", "Run a quick reference simulation."),
    ):
        p = sub.add_parser(cmd_name, help=desc)
        p.add_argument("--profile", choices=profiles, default="g1-edu")
        p.add_argument("--task", choices=tasks, default="flat_walk")
        p.add_argument("--payload-kg", type=float, default=0.0)
        p.add_argument("--duty", type=float, default=0.80)
        p.add_argument("--ambient-c", type=float, default=25.0)
        p.add_argument("--strict", action="store_true", help="Exit code 2 on WARN status.")
        p.add_argument("--format", choices=["text", "json"], default="text")
        p.add_argument("--out", help="Write report output to a file path.")

    p_sw = sub.add_parser("sweep", help="Sweep ambient temperatures into a Markdown table.")
    p_sw.add_argument("--profile", choices=profiles, default="g1-edu")
    p_sw.add_argument("--task", choices=tasks, default="flat_walk")
    p_sw.add_argument("--payload-kg", type=float, default=0.0)
    p_sw.add_argument("--duty", type=float, default=0.80)
    p_sw.add_argument("--temps", default="-10,25,45", help="Comma-separated ambient temperatures in C.")
    p_sw.add_argument("--out", help="Write Markdown table output to a file path.")

    return parser


def _normalize_negative_option_values(raw_argv: List[str]) -> List[str]:
    """Rewrite `--opt -10,25,45` or `--ambient-c -10` so argparse accepts leading minus."""
    out: List[str] = []
    i = 0
    while i < len(raw_argv):
        tok = raw_argv[i]
        if tok in {"--temps", "--ambient-c"} and i + 1 < len(raw_argv) and raw_argv[i + 1].startswith("-"):
            out.append(f"{tok}={raw_argv[i + 1]}")
            i += 2
        else:
            out.append(tok)
            i += 1
    return out


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    raw_args = list(sys.argv[1:] if argv is None else argv)
    args = parser.parse_args(_normalize_negative_option_values(raw_args))

    if args.command == "sweep":
        temps = [float(t.strip()) for t in args.temps.split(",") if t.strip()]
        rendered = format_sweep_markdown(
            args.profile,
            task_mode=args.task,
            payload_kg=args.payload_kg,
            duty_cycle=args.duty,
            temps_c=temps,
        )
        if args.out:
            Path(args.out).write_text(rendered + "\n", encoding="utf-8")
        else:
            print(rendered)
        return 0

    rep = simulate_budget(
        args.profile,
        task_mode=args.task,
        payload_kg=args.payload_kg,
        duty_cycle=args.duty,
        ambient_c=args.ambient_c,
    )
    rendered = json.dumps(rep.to_dict(), indent=2) if args.format == "json" else rep.to_text()
    if args.out:
        Path(args.out).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

    if rep.status == "REJECT":
        return 1
    if rep.status == "WARN" and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
