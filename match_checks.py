"""Checks for the head-to-head rounds. Written before anyone answered."""
import re
from tools import get_code, run_tests

CALC = """
for text, want in [('2 + 3 * 4', 14), ('(2 + 3) * 4', 20), ('-3 + 10 / 4', -0.5),
                   ('10 - 4 - 3', 3), ('100 / 10 / 2', 5), ('2 * (3 + (4 - 1)) / 3', 4),
                   ('-(2 + 3) * 2', -10), ('1.5 * 4', 6), ('  7  ', 7), ('2 * -3', -6)]:
    got = calculate(text)
    assert abs(got - want) < 1e-9, f'{text} gave {got}, expected {want}'
"""

def check(round_id, answer):
    if round_id == "round1":
        if re.search(r"\b(eval|exec)\(", get_code(answer)):
            return False, "used eval or exec"
        return run_tests(answer, CALC)
    if round_id == "round2":
        text = answer.strip().strip('"“”').strip()
        sentences = [s for s in re.split(r"(?<=[.!?])[\"”]?\s+", text) if s]
        problems = []
        if len(sentences) != 5: problems.append(f"{len(sentences)} sentences")
        if len(text.split()) >= 60: problems.append(f"{len(text.split())} words")
        if "gravity" not in text.lower(): problems.append("no gravity")
        if not text.endswith("?"): problems.append("does not end with a question")
        return not problems, ", ".join(problems)
    numbers = re.findall(r"\d+", answer)
    return numbers[:1] == ["2"], "" if numbers[:1] == ["2"] else f"said {answer[:60]}"
