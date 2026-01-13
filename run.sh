#!/bin/bash

# auto-gtask 실행 스크립트
cd "$(dirname "$0")"
source .venv/bin/activate
python main.py "$@"
