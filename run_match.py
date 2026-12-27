"""The local team plays the three locked rounds against Claude."""
import json
from benchmark import coding
from council import log, solve
from match_checks import check

result = {}
for q in json.load(open("match.json")):
    if q["kind"] == "coding":
        winner, drafts = coding(q)
        answer = drafts[winner]
        log("WINNER", winner)
    else:
        answer = solve(q["question"], max_words=59 if q["kind"] == "writing" else None)
    passed, why = check(q["id"], answer or "")
    log("RESULT", f"{q['id']}: {'PASS' if passed else 'FAIL'} {why}")
    result[q["id"]] = {"answer": answer, "passed": passed, "why": why}
json.dump(result, open("bench/team_match.json", "w"), indent=1)
