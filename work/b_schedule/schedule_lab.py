"""Standalone, standard-library scheduling dataset lab."""
from __future__ import annotations

import argparse
import json
import os
import random
from collections import Counter
from pathlib import Path

PEOPLE = ["An", "Binh", "Chi", "Dung"]
SHIFTS = [f"D{i}" for i in range(1, 7)]


def make_task(seed: int) -> dict:
    rng = random.Random(seed)
    # Plant a valid schedule first, so every generated task is solvable.
    solution = PEOPLE + rng.sample(PEOPLE, 2)
    rng.shuffle(solution)
    while any(solution[i] == solution[i + 1] for i in range(5)):
        rng.shuffle(solution)
    unavailable = {p: rng.sample([s for s, owner in zip(SHIFTS, solution) if owner != p], 2)
                   for p in PEOPLE}
    return {"task_id": f"schedule-{seed}", "seed": seed, "people": PEOPLE,
            "shifts": SHIFTS, "unavailable": unavailable, "max_shifts_per_person": 2,
            "reference": dict(zip(SHIFTS, solution))}


def prompt_for(task: dict) -> str:
    return ("Xếp người trực cho 6 ca D1..D6. Trả về đúng một JSON object, "
            "key là tên ca, value là tên người; không thêm lời giải thích. "
            "Mỗi ca đúng một người; mỗi người tối đa 2 ca; hai ca liên tiếp không cùng người. "
            f"Người hợp lệ: {', '.join(task['people'])}. "
            f"Ca không thể trực: {json.dumps(task['unavailable'], ensure_ascii=False)}.")


def verify(task: dict, raw_output: str) -> tuple[str, str]:
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate key")
            result[key] = value
        return result
    try:
        schedule = json.loads(raw_output, object_pairs_hook=unique_pairs)
    except (ValueError, TypeError):
        return "FAIL", "invalid_json"
    if not isinstance(schedule, dict):
        return "FAIL", "expected_object"
    if set(schedule) != set(task["shifts"]) or len(schedule) != len(task["shifts"]):
        return "FAIL", "missing_or_extra_shift"
    if any(not isinstance(p, str) or p not in task["people"] for p in schedule.values()):
        return "FAIL", "unknown_person"
    if any(s in task["unavailable"][p] for s, p in schedule.items()):
        return "FAIL", "unavailable_person"
    if max(Counter(schedule.values()).values()) > task["max_shifts_per_person"]:
        return "FAIL", "too_many_shifts"
    if any(schedule[a] == schedule[b] for a, b in zip(task["shifts"], task["shifts"][1:])):
        return "FAIL", "adjacent_shifts"
    return "PASS", "all_constraints_satisfied"


def baseline(task: dict, seed: int) -> str:
    """A stochastic non-LLM policy; intentionally makes mistakes for verifier probes."""
    rng = random.Random(seed)
    schedule = task["reference"].copy()
    mode = rng.randrange(5)
    if mode == 1:
        schedule.pop(rng.choice(SHIFTS))
    elif mode == 2:
        schedule[rng.choice(SHIFTS)] = "Unknown"
    elif mode == 3:
        shift = rng.choice([s for s in SHIFTS if any(s in task["unavailable"][p] for p in PEOPLE)])
        schedule[shift] = rng.choice([p for p in PEOPLE if shift in task["unavailable"][p]])
    elif mode == 4:
        return "Here is the schedule: " + json.dumps(schedule)
    return json.dumps(schedule, ensure_ascii=False)


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def call_gemini(prompt: str, model: str, temperature: float) -> str:
    from google import genai
    from google.genai import types

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    client = genai.Client(api_key=key)
    response = client.models.generate_content(
        model=model, contents=prompt,
        config=types.GenerateContentConfig(temperature=temperature),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response")
    return response.text


def run(out: Path, tasks: int, attempts: int, responses: Path | None,
        model: str | None = None, temperature: float = 0.7) -> dict:
    external = None
    if responses:
        external = {}
        for line in responses.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            key = (item["task_id"], item["attempt"])
            if key in external or not isinstance(item["raw_output"], str):
                raise ValueError(f"Duplicate or invalid response: {key}")
            external[key] = item["raw_output"]
    rows = []
    prompts = []
    for seed in range(tasks):
        task = make_task(seed)
        prompt = prompt_for(task)
        for attempt in range(attempts):
            key = (task["task_id"], attempt)
            if external is not None and key not in external:
                raise ValueError(f"Missing external response: {key}")
            if external is not None:
                raw = external[key]
                source = "external_user_supplied"
            elif model is not None:
                raw = call_gemini(prompt, model, temperature)
                source = f"gemini:{model}"
            else:
                raw = baseline(task, seed * 1000 + attempt)
                source = "stochastic_baseline_not_llm"
            verdict, reason = verify(task, raw)
            rows.append({"task_id": task["task_id"], "seed": seed, "prompt": prompt,
                         "model": source, "temperature": temperature if model else None,
                         "attempt": attempt, "raw_output": raw, "verdict": verdict,
                         "reason": reason, "task": {k: v for k, v in task.items() if k != "reference"}})
            prompts.append({"task_id": task["task_id"], "attempt": attempt, "prompt": prompt})
    write_jsonl(out / "attempts.jsonl", rows)
    write_jsonl(out / "accepted.jsonl", [r for r in rows if r["verdict"] == "PASS"])
    write_jsonl(out / "rejected.jsonl", [r for r in rows if r["verdict"] == "FAIL"])
    write_jsonl(out / "prompts.jsonl", prompts)
    counts = Counter(r["verdict"] for r in rows)
    summary = {"source": rows[0]["model"] if rows else "none", "tasks": tasks,
               "attempts_per_task": attempts, "attempts": len(rows), "pass": counts["PASS"],
               "fail": counts["FAIL"], "accepted": counts["PASS"], "rejected": counts["FAIL"]}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return summary


def audit(out: Path) -> dict:
    rows = [json.loads(line) for line in (out / "attempts.jsonl").read_text(encoding="utf-8").splitlines()]
    accepted = [json.loads(line) for line in (out / "accepted.jsonl").read_text(encoding="utf-8").splitlines()]
    rejected = [json.loads(line) for line in (out / "rejected.jsonl").read_text(encoding="utf-8").splitlines()]
    summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    for row in rows:
        if list(verify(row["task"], row["raw_output"])) != [row["verdict"], row["reason"]]:
            raise ValueError(f"Verifier mismatch: {row['task_id']} attempt {row['attempt']}")
    if accepted != [r for r in rows if r["verdict"] == "PASS"] or rejected != [r for r in rows if r["verdict"] == "FAIL"]:
        raise ValueError("Accepted/rejected files differ from attempts")
    if (summary["attempts"], summary["pass"], summary["fail"]) != (len(rows), len(accepted), len(rejected)):
        raise ValueError("Summary counts differ from records")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p_run = sub.add_parser("run")
    p_run.add_argument("--out", type=Path, default=Path(__file__).parent / "data")
    p_run.add_argument("--tasks", type=int, default=10)
    p_run.add_argument("--attempts", type=int, default=5)
    p_run.add_argument("--responses", type=Path)
    p_run.add_argument("--model", help="Gemini model ID; requires GEMINI_API_KEY")
    p_run.add_argument("--temperature", type=float, default=0.7)
    p_audit = sub.add_parser("audit")
    p_audit.add_argument("--out", type=Path, default=Path(__file__).parent / "data")
    args = parser.parse_args()
    if args.command == "run":
        if args.tasks < 1 or args.attempts < 1:
            parser.error("tasks and attempts must be positive")
        if args.responses and args.model:
            parser.error("choose either --responses or --model")
        result = run(args.out, args.tasks, args.attempts, args.responses, args.model, args.temperature)
    else:
        result = audit(args.out)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
