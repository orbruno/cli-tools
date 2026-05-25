# E1 — Foundation: BCR Categorizer

**Status**: Done
**Completed**: 2026-05-18

## Goal

Build a working CLI that parses BCR (Costa Rica) CSV statements and categorizes transactions using Gemini via BAML.

## Stories

| ID | Story | Status |
|----|-------|--------|
| E1-S1 | Project scaffold (uv, pyproject, BAML) | Done |
| E1-S2 | BCR CSV parser (hardcoded) | Done |
| E1-S3 | LLM categorization via BAML/Gemini | Done |
| E1-S4 | CLI entry point (Typer + Rich) | Done |
| E1-S5 | Structured error handling + exit codes | Done |
| E1-S6 | `--dry-run` flag | Done |
| E1-S7 | TTY/pipe output routing | Done |
| E1-S8 | PRD v0.2 + _Design/ SDD structure | Done |
| E1-S9 | Project moved to CLI-Tools, _Dev/ refactor | Done |
