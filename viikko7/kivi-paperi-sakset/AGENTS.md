# AGENTS.md

## Purpose
This file provides essential instructions and conventions for AI coding agents working in this codebase. It helps agents be immediately productive by summarizing build/test commands, architecture, and key conventions.

---

## Project Overview
- **Type:** App where you can play rock paper scissors with either another human, simple artificial intelligence or more complex artificial intelligence
- **Location:** All main source code is under `src/`
- **Match rule:** The match ends after at least three wins if a player leads by at least two wins; draws do not count.

## Build & Run
- **Run the web app:**
  - From the project root, use: `uv run --python 3.14 python src/index.py`
  - Then open `http://127.0.0.1:8765` in a browser.
- **Run the terminal game:** add `--cli` to the command above, or run `python3 index.py --cli` from `src/`.
- **Run tests:** from the project root, use `cd src && uv run --python 3.14 python -m unittest discover -s tests -v`.
- **Run Robot Framework browser tests:** with `robotcode[runner,analyze,repl]`, `robotframework-browser`, and Node.js/npm available in the environment, initialize Chromium with `rfbrowser init chromium`, then run `uv run --python 3.14 robotcode robot --outputdir /tmp/kps-robot-results src/tests/robot`.
  
## Dependencies
- Check possible dependencies from pyproject.toml

## Instructions
- Do not change the game logic
- you should utilize the existing code as much as possible

## Improving Agent Instructions
To refine these instructions or add project-specific skills, use `/chronicle improve` to analyze session history for friction points or missing conventions.
