"""Run the local team on the benchmark sample. Saves as it goes.

Usage: python benchmark.py            all 60 questions
       python benchmark.py science    one subject
"""
import doctest, json, os, re, sys, time
from collections import Counter
from council import final_number, vote
from experts import ask
from tools import get_code, run_tests

OUT = "bench/team.jsonl"


def visible_examples(prompt):
    """Turn the examples printed in the question into tests."""
    lines = []
    for ex in doctest.DocTestParser().get_examples(prompt):
        if ex.want.strip():
            lines.append(f"assert repr({ex.source.strip()}) == repr({ex.want.strip()})")
    try:
        compile("\n".join(lines), "examples", "exec")
        return "\n".join(lines)
    except SyntaxError:
        return ""


def coding(q):
    header = q["question"]
    drafts = {}
    for name in ["coder", "generalist", "freethinker"]:
        code = get_code(ask(name, "Complete this Python function. Reply with the full "
                                  f"function in one code block:\n\n{header}", temperature=0.2))
        imports = "\n".join(l for l in header.split("\n") if l.startswith(("import", "from")))
        drafts[name] = f"```python\n{imports}\n{code}\n```"
    examples = visible_examples(header)
    good = {n: d for n, d in drafts.items() if run_tests(d, examples)[0]} or drafts
    return vote(header, good) if len(good) > 1 else next(iter(good)), drafts


def maths(q):
    drafts = {n: ask(n, q["question"] + "\n\nEnd with the final number on its own line.",
                     temperature=0.2, max_tokens=1500 if n == "thinker" else 500)
              for n in ["thinker", "coder", "generalist"]}
    values = {n: final_number(d) for n, d in drafts.items()}
    value, count = Counter(v for v in values.values() if v).most_common(1)[0]
    if count == 1:
        value = values["thinker"] or value
    return next(n for n in values if values[n] == value), drafts


def science(q):
    sheet = "\n".join(f"{k}. {v}" for k, v in q["options"].items())
    drafts = {n: ask(n, f"{q['question']}\n{sheet}\nAnswer with the letter only:",
                     temperature=0, max_tokens=3, choices=list(q["options"]))
              for n in ["generalist", "coder", "freethinker"]}
    pick = Counter(drafts.values()).most_common(1)[0][0]
    return next(n for n in drafts if drafts[n] == pick), drafts


if __name__ == "__main__":
    done = {json.loads(l)["id"] for l in open(OUT)} if os.path.exists(OUT) else set()
    questions = json.load(open("bench/questions.json"))
    for i, q in enumerate(questions, 1):
        if q["id"] in done or (sys.argv[1:] and q["kind"] not in sys.argv[1:]):
            continue
        start = time.time()
        winner, drafts = {"coding": coding, "maths": maths, "science": science}[q["kind"]](q)
        with open(OUT, "a") as f:
            f.write(json.dumps({"id": q["id"], "kind": q["kind"], "winner": winner,
                                "drafts": drafts, "seconds": round(time.time() - start, 1)}) + "\n")
        print(f"[{i:2}/60] {q['kind']:<8} {q['id']:<16} answered by {winner}", flush=True)
