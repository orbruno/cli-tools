# Project Charter — bank-categorizer-cli

**Owner**: Orlando Bruno
**Created**: 2026-01-06
**Last Updated**: 2026-05-18
**Status**: Active

---

## Vision

A local CLI that turns any bank's CSV export into a categorized, analysis-ready file — with zero manual effort and no bank-specific code to maintain.

## Goals

- Eliminate ~40 min/month of manual transaction categorization
- Support any bank's CSV via a YAML adapter file (no Python changes)
- Generate a shareable PDF finance report for joint accounts (Shirlando use case)
- Keep LLM usage optional — rule-based matching handles known transactions

## Scope

**In scope**:
- CSV parsing via YAML bank adapters
- Rule-based + LLM-fallback categorization
- PDF report: monthly summary, balance tracker, shared expense view
- Banks: BCR (Costa Rica), DKB (Germany), BAC San José (Costa Rica)

**Out of scope**:
- Web UI or mobile interface
- Real-time / scheduled processing
- Multi-user or sharing features
- Budget aggregation across multiple statements

## Stakeholders

- **Orlando Bruno** — sole user, owner, and developer

## Constraints

- macOS (Apple Silicon) only
- Python 3.11+ via `uv`
- PDF generation via `~/.local/bin/md2pdf`
- No telemetry, no data logged to disk

## Definition of Done (Project)

- [ ] BCR, DKB, and BAC adapters ship as YAML files (no hardcoded parsers)
- [ ] Shirlando `report` command generates a PDF with 4 sections
- [ ] ≥ 80% line test coverage
- [ ] All commands documented in README
