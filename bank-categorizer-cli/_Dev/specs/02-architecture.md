# Architecture Specification

## 1. System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLI (typer)                               │
│                         app/main.py                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Core Layer                                 │
│                      app/core/config.py                          │
│  - Pydantic Settings (env vars)                                  │
│  - YAML Config Loader                                            │
│  - Config Resolution (--config → nearby → default)               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Services Layer                              │
│                                                                  │
│  ┌────────────────────┐    ┌────────────────────┐               │
│  │ categorizer.py     │    │ parsers/           │               │
│  │ - Orchestrates     │◄───│ - base.py          │               │
│  │   BAML calls       │    │ - costa_rica.py    │               │
│  │ - Batch processing │    │ - (future banks)   │               │
│  └────────────────────┘    └────────────────────┘               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Models Layer (BAML)                         │
│                      app/models/baml_src/                        │
│  - generators.baml  (Python code gen)                            │
│  - clients.baml     (LLM providers)                              │
│  - categorizer.baml (CategorizeTransactions function)            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                         ┌─────────┐
                         │   LLM   │
                         │ (Haiku) │
                         └─────────┘
```

## 2. Architectural Decisions

### ADR-01: Use BAML for LLM Orchestration

**Context**: Need structured output from LLM calls.

**Decision**: Use BAML (Boundary AI Markup Language) for:
- Type-safe LLM function definitions
- Automatic Python client generation
- Retry policies and fallbacks
- Provider abstraction (can swap Anthropic/OpenAI)

**Consequences**:
- Extra build step (`baml-cli generate`)
- Learning curve for BAML syntax
- Strong typing for LLM outputs

### ADR-02: Parser Abstraction

**Context**: Multiple bank formats need support.

**Decision**: Create abstract `BaseParser` class with bank-specific implementations.

**Interface**:
```python
class BaseParser(ABC):
    @abstractmethod
    def can_parse(self, content: str) -> bool: ...

    @abstractmethod
    def parse(self, content: str) -> list[RawTransaction]: ...
```

**Consequences**:
- Easy to add new banks
- Consistent interface for categorizer
- Parser auto-detection possible

### ADR-03: Config Resolution Chain

**Context**: Need project-specific categories without duplicating CLI tool.

**Decision**: Three-level config resolution:
1. Explicit `--config path/to/categories.yaml`
2. Auto-detect `categories.yaml` in same folder as input CSV
3. Fall back to `config/categories.default.yaml` in CLI project

**Consequences**:
- Zero-config for simple cases
- Full control when needed
- Project isolation

### ADR-04: Batch Processing for LLM

**Context**: Bank statements can have 100+ transactions.

**Decision**: Batch transactions in groups of 20-30 for LLM processing.

**Consequences**:
- Better context for categorization
- Reduced API calls
- Must handle batch failures gracefully

## 3. Data Flow

```
Input CSV ──────┐
                │
                ▼
        ┌───────────────┐
        │ Parser        │  Detects format, extracts raw transactions
        │ (costa_rica)  │
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │ Raw           │  fecha, descripcion, debito, credito, balance
        │ Transactions  │
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │ Config Loader │  Loads categories from YAML
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │ Categorizer   │  Batches and sends to BAML
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │ BAML/LLM      │  CategorizeTransactions function
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │ Categorized   │  fecha, descripcion_original, descripcion_limpia,
        │ Transactions  │  beneficiario, categoria, monto, tipo
        └───────────────┘
                │
                ▼
         Output CSV
```

## 4. File Structure Rationale

| Path | Purpose |
|------|---------|
| `app/main.py` | CLI entry point, thin layer |
| `app/core/config.py` | All config loading, env vars |
| `app/services/categorizer.py` | Business logic orchestration |
| `app/services/parsers/` | Bank-specific parsing |
| `app/models/baml_src/` | BAML definitions |
| `app/models/baml_client/` | Generated Python code |
| `config/` | Default categories |
| `specs/` | This documentation |

---
Last Updated: 2026-01-06
