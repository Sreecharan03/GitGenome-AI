#!/bin/bash

vllm serve Qwen/Qwen3-72B-Instruct \
    --host 0.0.0.0 \
    --port 8001 \
    --gpu-memory-utilization 0.90 \
    --max-model-len 32768
