"""The team: four open models, each with one job."""
from llama_cpp import Llama, LlamaGrammar

EXPERTS = {
    "coder": {
        "file": "models/qwen-coder.gguf",
        "job": "You are a senior Python developer. Write short, correct code.",
    },
    "thinker": {
        "file": "models/deepseek-reason.gguf",
        "job": "You solve logic and maths problems step by step.",
    },
    "generalist": {
        "file": "models/qwen-general.gguf",
        "job": "You are a clear and careful assistant.",
    },
    "freethinker": {
        "file": "models/dolphin-uncensored.gguf",
        "job": "You are a bold, creative writer who answers directly.",
    },
}

_loaded = {}


def load(name):
    """Load a model the first time it is needed, then keep it."""
    if name not in _loaded:
        _loaded[name] = Llama(
            model_path=EXPERTS[name]["file"],
            n_ctx=4096, n_threads=2, verbose=False,
        )
    return _loaded[name]


def ask(name, prompt, temperature=0.3, max_tokens=700, choices=None):
    """Ask one expert. `choices` forces it to pick from a fixed list."""
    grammar = None
    if choices:
        options = " | ".join(f'"{c}"' for c in choices)
        grammar = LlamaGrammar.from_string(f"root ::= {options}", verbose=False)
    reply = load(name).create_chat_completion(
        messages=[
            {"role": "system", "content": EXPERTS[name]["job"]},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature, max_tokens=max_tokens, grammar=grammar,
        repeat_penalty=1.0 if choices else 1.1,
    )
    text = reply["choices"][0]["message"]["content"]
    return text.split("</think>")[-1].strip()
