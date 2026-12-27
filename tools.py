"""Two tools: run code to test it, and look up a fact online."""
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request


def get_code(answer):
    """Pull the Python code out of a model's reply."""
    blocks = re.findall(r"```(?:python)?\n(.*?)```", answer, re.S)
    return blocks[0] if blocks else answer


def run_tests(answer, tests):
    """Run the code with its tests in a separate process."""
    program = get_code(answer) + "\n\n" + tests + "\nprint('ALL TESTS PASSED')\n"
    with tempfile.TemporaryDirectory() as folder:
        try:
            result = subprocess.run(
                [sys.executable, "-I", "-c", program],
                capture_output=True, text=True, timeout=10, cwd=folder,
            )
        except subprocess.TimeoutExpired:
            return False, "Timed out after 10 seconds"
    passed = result.returncode == 0 and "ALL TESTS PASSED" in result.stdout
    return passed, "" if passed else result.stderr.strip()[-500:]


def look_up(topic, tries=4):
    """Get the opening text of a topic from Wikipedia."""
    query = urllib.parse.urlencode({
        "action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1,
        "redirects": 1, "format": "json", "titles": topic,
    })
    url = f"https://en.wikipedia.org/w/api.php?{query}"
    request = urllib.request.Request(url, headers={"User-Agent": "council-demo/1.0"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                pages = json.load(response)["query"]["pages"]
            return next(iter(pages.values()))["extract"][:2500]
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == tries - 1:
                raise
            time.sleep(15 * (attempt + 1))
