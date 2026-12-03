# AGENTS.md

## Purpose
This file provides essential instructions and conventions for AI coding agents working in this codebase. It helps agents be immediately productive by summarizing build/test commands, architecture, and key conventions.

---

## Project Overview
- **Type:** App containing a query language for NHL statistics and a way to discriminate NHL statistics
- **Location:** All main source code is under `src/`
- **Testing:** in src/tests

## Build & Run
- **Run the app:**
  - From `src/`, run: `python3 index.py`
  - From the project root, use: `uv run --python 3.14 python src/index.py`
  - Or from `src/`, use: `uv run python index.py`

## Dependencies
- Check possible dependencies from pyproject.toml

## Architecture
- Query language implemented in matchers.py with a class named QueryBuilder

---

## Improving Agent Instructions
To refine these instructions or add project-specific skills, use `/chronicle improve` to analyze session history for friction points or missing conventions.
