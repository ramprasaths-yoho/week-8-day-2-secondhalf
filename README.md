# Week 8 - Day 2: AI Agents + Capstone — Guardrails

A small, dependency-free Python project implementing input validation, PII masking,
output validation, and an indirect prompt-injection demonstration.

## Requirements
- Python 3.10+
- No third-party packages required (pytest is optional for running tests).

## Run the demonstrations
From this project folder:

```powershell
python -m src.task1_input_guard
python -m src.task2_output_guard
```

## Run tests
```powershell
python -m pytest -q
```

## Project structure
```text
week8_day2_secondhalf/
├── src/
│   ├── __init__.py
│   ├── guards.py
│   ├── task1_input_guard.py
│   └── task2_output_guard.py
├── tests/
│   └── test_guards.py
├── requirements.txt
└── README.md
```

## Scope
The example business scope is sales and customer analytics. Input checks block
prompt-injection language and off-topic requests, and mask detected PII before
text is passed to an LLM. Output checks block detected PII, secrets, and a small
set of harmful-content indicators. These lightweight rules are educational
examples, not a substitute for production security review.
