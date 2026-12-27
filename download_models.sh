#!/bin/bash
# Downloads the four open models (about 5 GB in total).
mkdir -p models
get() { [ -f "models/$2" ] || curl -L -o "models/$2" "https://huggingface.co/$1"; }

get Qwen/Qwen2.5-Coder-3B-Instruct-GGUF/resolve/main/qwen2.5-coder-3b-instruct-q4_k_m.gguf qwen-coder.gguf
get bartowski/DeepSeek-R1-Distill-Qwen-1.5B-GGUF/resolve/main/DeepSeek-R1-Distill-Qwen-1.5B-Q4_K_M.gguf deepseek-reason.gguf
get Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/qwen2.5-1.5b-instruct-q4_k_m.gguf qwen-general.gguf
get bartowski/Dolphin3.0-Qwen2.5-1.5B-GGUF/resolve/main/Dolphin3.0-Qwen2.5-1.5B-Q4_K_M.gguf dolphin-uncensored.gguf
ls -lh models
