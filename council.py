"""The council: route, draft, test or review, vote, retry."""
import re
import time
from collections import Counter

from experts import ask
from tools import get_code, look_up, run_tests

TEAMS = {
    "coding": ["coder", "generalist", "freethinker"],
    "logic": ["thinker", "coder", "generalist"],
    "facts": ["generalist", "freethinker", "coder"],
    "creative": ["freethinker", "generalist"],
}

START = time.time()


def log(stage, message):
    print(f"[{time.time() - START:6.1f}s] {stage:<7} {message}", flush=True)


def route(request):
    """One small model reads the request and picks the team."""
    examples = [
        ("Write a Python function that reverses a string", "coding"),
        ("A car travels 60 km in 2 hours. What is its speed?", "logic"),
        ("Who painted the Mona Lisa?", "facts"),
        ("Write a poem about the sea", "creative"),
        ("Fix the error in my script", "coding"),
        ("If 5 apples cost 10 dollars, what do 8 cost?", "logic"),
    ]
    prompt = (
        "Sort each request into one category.\n"
        "coding = computer programs\nlogic = maths and number puzzles\n"
        "facts = questions about the real world\ncreative = writing and ideas\n\n"
    )
    for text, category in examples:
        prompt += f"Request: {text}\nCategory: {category}\n\n"
    prompt += f"Request: {request}\nCategory:"
    return ask("coder", prompt, temperature=0, max_tokens=5, choices=list(TEAMS))


def final_number(answer):
    """The boxed number in an answer, or else the last one."""
    answer = answer.replace(",", "")
    boxed = re.findall(r"boxed\{\D*(-?\d+(?:\.\d+)?)", answer)
    numbers = boxed or re.findall(r"-?\d+(?:\.\d+)?", answer)
    return f"{float(numbers[-1]):g}" if numbers else None


def vote(request, drafts):
    """Every expert votes for the best draft. Most votes wins."""
    names = list(drafts)
    if len(names) == 1:
        return names[0]
    sheet = "\n\n".join(f"ANSWER {i}:\n{drafts[n][:1500]}" for i, n in enumerate(names, 1))
    numbers = [str(i) for i in range(1, len(names) + 1)]
    ballots = Counter()
    for voter in names:
        prompt = f"Request: {request}\n\n{sheet}\n\nWhich answer is best? Number only:"
        pick = ask(voter, prompt, temperature=0, max_tokens=3, choices=numbers)
        ballots[names[int(pick) - 1]] += 1
        log("VOTE", f"{voter} votes for {names[int(pick) - 1]}")
    return ballots.most_common(1)[0][0]


def split_and_build(parts, final_tests, max_rounds=6):
    """Give each expert one part. Test every part, then the whole program."""
    team = TEAMS["coding"]
    done, notes = {}, {}
    for round_number in range(1, max_rounds + 1):
        log("ROUND", str(round_number))
        for i, (task, tests) in enumerate(parts):
            if i in done:
                continue
            # A failed part goes to the next expert, who starts fresh.
            # On a second turn, the expert sees its own mistake.
            name = team[(i + round_number - 1) % len(team)]
            code = get_code(ask(name, f"Write only this Python function: {task}"
                                      f"{notes.get((i, name), '')}", temperature=0.2))
            passed, error = run_tests(code, tests)
            log("TEST", f"part {i + 1} by {name}: {'PASS' if passed else 'FAIL'}")
            if passed:
                done[i] = code
            else:
                notes[i, name] = (f"\n\nThis attempt is wrong:\n{code}\n"
                                  f"It failed with:\n{error}\nWrite a corrected version.")
        if len(done) == len(parts):
            program = "\n\n".join(done[i].strip() for i in range(len(parts)))
            passed, _ = run_tests(program, final_tests)
            log("COLLATE", f"joined {len(parts)} parts: {'PASS' if passed else 'FAIL'}")
            return program if passed else None
        log("RETRY", "only the failed parts go to a new expert")
    log("FAILED", f"no working program after {max_rounds} rounds")
    return None


def review(request, author, team, draft, max_words):
    """Another expert reviews the draft, then the author can fix it."""
    reviewer = next(n for n in team if n != author)
    words = len(draft.split())
    if max_words and words > max_words:
        problem = f"It has {words} words. The limit is {max_words}."
    else:
        verdict = ask(reviewer, f"Request: {request}\n\nAnswer: {draft}\n\n"
                      "Does the answer do what was asked? OK or FIX:",
                      temperature=0, max_tokens=3, choices=["OK", "FIX"])
        if verdict == "OK":
            log("REVIEW", f"{reviewer} approves {author}")
            return draft
        problem = "A reviewer said it does not fully do what was asked."
    log("REVIEW", f"{author} must fix: {problem}")
    return ask(author, f"{request}\n\nYour draft:\n{draft}\n\n{problem} "
               "Write only the improved version.")


def solve(request, tests=None, topic=None, max_words=None, max_rounds=3):
    category = route(request)
    team = TEAMS[category]
    log("ROUTER", f"{category} -> {', '.join(team)}")

    task = request
    if topic:
        task += f"\n\nUse this source:\n{look_up(topic)}"
        log("SOURCE", f"checked online: {topic}")
    if category == "logic":
        task += "\n\nEnd with the final number on its own line."

    feedback = {}
    for round_number in range(1, max_rounds + 1):
        log("ROUND", str(round_number))
        drafts = {}
        for name in team:
            draft = ask(name, task + feedback.get(name, ""),
                        temperature=0.2 * round_number,
                        max_tokens=1800 if name == "thinker" else 700)
            drafts[name] = draft
            log("DRAFT", f"{name} finished")
            with open("drafts.log", "a") as file:
                file.write(f"\n##### {request[:60]} | {name}\n{draft}\n")

        if tests:
            passing = {}
            for name, draft in drafts.items():
                passed, error = run_tests(draft, tests)
                log("TEST", f"{name}: {'PASS' if passed else 'FAIL'}")
                if passed:
                    passing[name] = draft
                else:
                    feedback[name] = (f"\n\nYour last code:\n{draft}\n"
                                      f"It failed with:\n{error}\nFix it.")
            if passing:
                winner = vote(request, passing)
                log("WINNER", winner)
                return passing[winner]
            log("RETRY", "nothing passed, sending the errors back")

        elif category == "logic":
            results = {n: final_number(d) for n, d in drafts.items()}
            for name, value in results.items():
                log("ANSWER", f"{name}: {value}")
            value, count = Counter(results.values()).most_common(1)[0]
            if value is not None and count >= 2:
                log("AGREED", f"{count} of {len(team)} say {value}")
                return value
            log("RETRY", "no majority, trying again")

        else:
            for name in team:
                drafts[name] = review(task, name, team, drafts[name], max_words)
            if max_words:
                short = {n: d for n, d in drafts.items() if len(d.split()) <= max_words}
                if not short:
                    log("RETRY", "every draft is still too long")
                    continue
                drafts = short
            winner = vote(request, drafts)
            log("WINNER", winner)
            return drafts[winner]

    log("FAILED", f"no verified answer after {max_rounds} rounds")
    return None
