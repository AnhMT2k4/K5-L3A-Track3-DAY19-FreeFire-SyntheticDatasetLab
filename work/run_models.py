"""Run both independent labs with a local Gemini key, keeping probe data intact."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_local_key() -> None:
    path = ROOT / ".env.local"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("GEMINI_API_KEY="):
                os.environ["GEMINI_API_KEY"] = line.split("=", 1)[1].strip().strip('"\'')
    if not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit("Missing GEMINI_API_KEY. Put GEMINI_API_KEY=... in .env.local at repo root.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="gemini-2.5-flash")
    parser.add_argument("--tasks", type=int, default=5)
    parser.add_argument("--attempts", type=int, default=3)
    parser.add_argument("--only", choices=["a", "b", "both"], default="both")
    parser.add_argument("--a-difficulty", choices=["easy", "medium", "hard"], default="medium")
    args = parser.parse_args()
    if args.tasks < 1 or args.attempts < 1:
        parser.error("tasks and attempts must be positive")
    load_local_key()
    a_name = "gemini" if args.a_difficulty == "medium" else f"gemini_{args.a_difficulty}"
    a_out = ROOT / "work/a_arithmetic/data" / a_name
    b_out = ROOT / "work/b_schedule/data/gemini"
    commands = [
        [sys.executable, "work/a_arithmetic/runner.py", "run", "--backend", "gemini",
         "--model", args.model, "--count", str(args.tasks), "--attempts", str(args.attempts),
         "--difficulty", args.a_difficulty,
         "--out-dir", str(a_out)],
        [sys.executable, "work/a_arithmetic/runner.py", "reverify", "--input", str(a_out / "attempts.jsonl")],
        [sys.executable, "work/b_schedule/schedule_lab.py", "run", "--model", args.model,
         "--tasks", str(args.tasks), "--attempts", str(args.attempts), "--out", str(b_out)],
        [sys.executable, "work/b_schedule/schedule_lab.py", "audit", "--out", str(b_out)],
    ]
    selected = commands if args.only == "both" else commands[:2] if args.only == "a" else commands[2:]
    for command in selected:
        subprocess.run(command, cwd=ROOT, check=True, env=os.environ.copy())


if __name__ == "__main__":
    main()
