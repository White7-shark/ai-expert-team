"""Show the head-to-head rounds, checked the same way for both sides."""
import json
from match_checks import check

claude = json.load(open("bench/claude_answers.json"))["match"]
team = json.load(open("bench/team_match.json"))
names = {"round1": "Build a calculator", "round2": "Villain speech, 4 rules",
         "round3": "Linux question"}
print(f"{'':<27}Local team   Claude")
for key, name in names.items():
    marks = [check(key, team[key]["answer"])[0], check(key, claude[key])[0]]
    print(f"{name:<27}" + "         ".join("PASS" if m else "FAIL" for m in marks))
