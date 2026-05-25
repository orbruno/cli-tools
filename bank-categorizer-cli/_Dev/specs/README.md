# Bank Categorizer CLI - Specifications

Following **Spec-First Development** principles: Specifications are the primary artifact, code is downstream.

## Specification Documents

| Document | Purpose |
|----------|---------|
| [01-requirements.md](./01-requirements.md) | Functional requirements and use cases |
| [02-architecture.md](./02-architecture.md) | Architectural decisions and component design |
| [03-data-models.md](./03-data-models.md) | Data schemas and BAML type definitions |

## Quick Reference

**Problem**: Bank statements are cryptic and hard to categorize manually.

**Solution**: CLI tool that uses LLM (via BAML) to intelligently categorize transactions.

**Key Features**:
- Multi-bank support (extensible parsers)
- Project-specific YAML config for categories
- Extracts: Category + Clean Description + Beneficiary
- Outputs organized CSV

---
Last Updated: 2026-01-06
