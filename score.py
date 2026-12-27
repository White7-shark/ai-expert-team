"""Mark the benchmark answers. The same rules for both sides."""
import json, os
from council import final_number
from tools import run_tests

QUESTIONS = json.load(open("bench/questions.json"))
KEY = json.load(open("bench/answers.json"))


def mark(q, answer):
    gold = KEY[q["id"]]
    if q["kind"] == "coding":
        return run_tests(answer, gold["test"] + f"\ncheck({gold['name']})")[0]
    if q["kind"] == "maths":
        return final_number(answer) == f"{float(gold):g}"
    return answer.strip() == gold


def table(answers):
    result = {}
    for q in QUESTIONS:
        if q["id"] in answers:
            result.setdefault(q["kind"], []).append((q["id"], mark(q, answers[q["id"]])))
    return result


def show(title, answers):
    marks = table(answers)
    points = {k: sum(ok for _, ok in rows) for k, rows in marks.items()}
    cells = "".join(f"{points.get(k, 0):>5}/{len(marks.get(k, []))}   " for k in ("coding", "maths", "science"))
    total = sum(len(rows) for rows in marks.values())
    print(f"{title:<18}{cells}{sum(points.values()):>5}/{total}")
    return marks


if __name__ == "__main__":
    print(f"{'':<18}   coding    maths     science     total")
    rows = [json.loads(l) for l in open("bench/team.jsonl")]
    team = show("Local team", {r["id"]: r["drafts"][r["winner"]] for r in rows})
    show("Generalist alone", {r["id"]: r["drafts"]["generalist"] for r in rows})
    claude = show("Claude Opus 5.6", json.load(open("bench/claude_answers.json"))["benchmark"])
    for name, marks in (("Local team", team), ("Claude", claude)):
        wrong = [i for r in marks.values() for i, ok in r if not ok]
        print(f"\n{name} missed: {', '.join(wrong)}")
