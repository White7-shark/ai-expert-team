# AI expert team

A router sends each request to a team of local open models. They draft, test or review, vote and retry.

## Run it

1. `pip install llama-cpp-python` (needs Python and a C++ compiler)
2. `bash download_models.sh` (about 5 GB)
3. `python run_tests.py 1` (tests 1 to 7)

## Tests

1 write code, 2 fix a bug, 3 logic, 4 split the work, 5 check a fact (needs internet), 6 creative writing, 7 frozen program.
`python router_test.py` scores the router. The logs from the video are in `runs/`.

## Good to know

- `run_tests` runs code written by an AI. Use a virtual machine or a container.
- Results vary between computers and runs, and the team can be confidently wrong.
- Set `n_threads` in `experts.py` to your number of processor cores.
- Check each model's license page. Qwen2.5-Coder-3B has a different license from the others.
- You are responsible for how you use an uncensored model.

## License

The code is under the MIT License (see `LICENSE`). The AI models are not included and have their own licenses.
