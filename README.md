# AI expert team

Four small open AI models that work as a team on one ordinary computer. A router sends each request to the right experts. They draft, test or review, vote and retry. One of them is an uncensored model.

If you find it interesting, please give it a star.

## Run it

1. `pip install llama-cpp-python` (needs Python and a C++ compiler)
2. `bash download_models.sh` (about 5 GB)
3. `python run_tests.py 1` (tests 1 to 7)

Tests: 1 write code, 2 fix a bug, 3 logic, 4 split the work, 5 check a fact (needs internet), 6 creative writing, 7 frozen program.

## Benchmark results

20 random questions from each public benchmark (seed 2026), on two processor cores with no graphics card.

| | HumanEval (coding) | GSM8K (maths) | ARC-Challenge (science) | Total |
|---|---|---|---|---|
| Generalist alone | 12/20 | 11/20 | 14/20 | 37/60 |
| Local team | 16/20 | 17/20 | 13/20 | 46/60 |
| Claude Opus 5.6 | 20/20 | 20/20 | 19/20 | 59/60 |

- `python score.py` marks the saved answers again.
- `python benchmark.py` runs the team. Move `bench/team.jsonl` away first, or it skips the finished questions.
- `python score_match.py` checks rounds 1 to 3 of the match with Claude.

### How it was done

- The questions, answer key and match checks were fixed before anyone answered. Their fingerprints are in `bench/locked.txt`.
- Claude answered in one attempt, without tools. Its answers are in `bench/claude_answers.json`.
- Claude helped build this project and make the video, and it wrote the match checks. Please check the results yourself.
- The first marker misread some maths answers. It now uses the boxed number if there is one, for both sides. That raised the generalist alone from 8 to 11. The team and Claude did not change.
- This is a small sample, not the full benchmarks. The questions are public, so any model may have seen them in training.

`make_benchmark.py` picks the questions. It needs `pyarrow` and these files in `bench/data/`:
[HumanEval](https://github.com/openai/human-eval) as `he.gz`, [GSM8K](https://github.com/openai/grade-school-math) `test.jsonl` as `gsm.jsonl`, and [ARC-Challenge](https://huggingface.co/datasets/allenai/ai2_arc) test as `arc.parquet`.

## Good to know

- This project runs code written by an AI. Use a virtual machine or a container.
- Results vary between computers and runs, and the team can be confidently wrong.
- Set `n_threads` in `experts.py` to your number of processor cores.
- You are responsible for how you use an uncensored model.

## License

The code is under the MIT License (see `LICENSE`). The AI models are not included and have their own licenses, and Qwen2.5-Coder-3B is more restricted than the others. The benchmark questions in `bench/` belong to their authors: HumanEval and GSM8K are under MIT, and ARC is under CC BY-SA 4.0.
