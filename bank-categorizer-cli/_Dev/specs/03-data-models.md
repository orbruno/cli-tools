# Data Models Specification

## 1. Input Schema (Costa Rica BCR)

### CSV Structure
```
Line 1: Header with account info
Line 2: Account details (client number, name, product, currency, balances)
Line 3: Empty
Line 4: "Detalle de Estado Bancario"
Line 5: Column headers
Lines 6+: Transaction data
```

### Transaction Columns
| Column (Spanish) | Column (English) | Type | Example |
|------------------|------------------|------|---------|
| Fecha de Transacción | Transaction Date | date | 02/01/2025 |
| Referencia de Transacción | Reference | string | 406406891 |
| Código de Transacción | Code | string | TF, TS, MD, CP |
| Descripción de Transacción | Description | string | SINPE MOVIL Fabio... |
| Débito de Transacción | Debit | float | 250.00 |
| Crédito de Transacción | Credit | float | 0.00 |
| Balance de Transacción | Balance | float | 840.99 |

### Transaction Codes
| Code | Meaning |
|------|---------|
| TF | Transferencia (Wire Transfer) |
| TS | SINPE MOVIL Transfer |
| MD | Débito (Debit/Card Payment) |
| WC | Wire Credit (Incoming) |
| CP | Card Payment (Purchase) |
| 59 | Commission/Fee |
| 3O | Interest |
| 3V | International Transfer Fee |
| MC | Mobile Credit (SINPE incoming) |
| CM | Card Fee |

## 2. Internal Data Models (Python)

### RawTransaction
```python
@dataclass
class RawTransaction:
    """Raw transaction from parser before LLM processing"""
    fecha: str                    # Original date string
    referencia: str               # Transaction reference
    codigo: str                   # Transaction code (TF, TS, MD, etc.)
    descripcion: str              # Original description
    debito: float                 # Debit amount (expense)
    credito: float                # Credit amount (income)
    balance: float                # Running balance
```

### CategorizedTransaction
```python
@dataclass
class CategorizedTransaction:
    """Enriched transaction after LLM processing"""
    fecha: str                    # Original date
    descripcion_original: str     # Original cryptic description
    descripcion_limpia: str       # Human-readable description
    beneficiario: str             # Who received/sent money
    categoria: str                # Category from YAML
    monto: float                  # Amount (positive)
    tipo: str                     # "debito" | "credito"
```

## 3. BAML Type Definitions

### categorizer.baml
```baml
// Input: What we send to the LLM
class TransactionInput {
    fecha string
    codigo string
    descripcion string
    monto float
    tipo string  // "debito" | "credito"
}

// Output: What LLM returns
class CategorizedTransaction {
    fecha string
    descripcion_original string
    descripcion_limpia string @description("Human-readable description in Spanish")
    beneficiario string @description("Person, company, or entity name")
    categoria string @description("Must be from the provided category list")
    monto float
    tipo string
}

// Main function
function CategorizeTransactions(
    transactions: TransactionInput[],
    available_categories: string[]
) -> CategorizedTransaction[] {
    client CustomHaiku
    prompt #"
        You are a financial assistant helping categorize Costa Rican bank transactions.

        ## Categories Available
        {{ available_categories }}

        ## Transactions to Categorize
        {{ transactions }}

        For each transaction:
        1. Extract the beneficiary (person/company name)
        2. Create a clean Spanish description
        3. Assign the most appropriate category

        Common patterns:
        - SINPE MOVIL [name]_[description] → Extract name as beneficiary
        - INS[numbers] → Insurance (Seguros)
        - DTR:Pago_electronico → Credit card payment
        - VULTR, ANTHROPIC, CLOUDFLARE → Tech services
        - PAYPAL *[merchant] → Extract merchant name

        {{ ctx.output_format }}
    "#
}
```

## 4. Configuration Schema (YAML)

### categories.yaml
```yaml
# Category definitions for transaction classification
version: 1

# Categories with keywords for hint-based matching
categories:
  - name: "Hipoteca/Fideicomiso"
    description: "Pagos de hipoteca y fideicomiso"
    keywords:
      - fideicomiso
      - hipoteca
      - bruno

  - name: "Seguros"
    description: "Pagos de seguros (INS, etc.)"
    keywords:
      - INS
      - seguro
      - MARIROLGAR

  - name: "Servicios Tech"
    description: "Servicios de tecnología y cloud"
    keywords:
      - VULTR
      - ANTHROPIC
      - CLOUDFLARE
      - PROTON
      - NAME-CHEAP

  - name: "Mantenimiento Casa"
    description: "Gastos de mantenimiento del hogar"
    keywords:
      - pintura
      - limpieza
      - porton
      - fumigacion
      - verjas
      - soldador

  - name: "Transferencias SINPE"
    description: "Transferencias via SINPE MOVIL"
    keywords:
      - SINPE MOVIL

  - name: "Tarjeta de Crédito"
    description: "Pagos de tarjeta de crédito"
    keywords:
      - DTR:Pago_electronico
      - Pago_electronico_de_tarjet

  - name: "Ingresos PayPal"
    description: "Ingresos via PayPal/Transferencias"
    keywords:
      - PAYPAL PRIVATE
      - STOKER PLUMBING

  - name: "Comisiones Bancarias"
    description: "Comisiones y cargos bancarios"
    keywords:
      - COMISION
      - VALOR DE TARJETA

  - name: "Intereses"
    description: "Intereses ganados"
    keywords:
      - INTERESES

  - name: "Compras Online"
    description: "Compras en línea"
    keywords:
      - AMAZON
      - PAYPAL *

  - name: "Vehículo"
    description: "Gastos relacionados al vehículo"
    keywords:
      - Marchamo
      - CRV
      - Grua

  - name: "Telecomunicaciones"
    description: "Servicios de telefonía e internet"
    keywords:
      - ICE KOLBI
      - RECARGA

  - name: "Otros"
    description: "Transacciones no categorizadas"
    keywords: []

# Settings
settings:
  default_category: "Otros"
  batch_size: 25
```

## 5. Output Schema (CSV)

### Categorized Output
```csv
fecha,descripcion_original,descripcion_limpia,beneficiario,categoria,monto,tipo
02/01/2025,TEF A : 908787542,Transferencia bancaria,Cuenta 908787542,Transferencias SINPE,250.00,debito
03/01/2025,SINPE MOVIL Fabio_bono_2024,Bono 2024,Fabio,Transferencias SINPE,49.80,debito
06/01/2025,I000108581 PAYPAL PRIVATE LIMI,Pago recibido de PayPal,PayPal,Ingresos PayPal,1111.43,credito
```

---
Last Updated: 2026-01-06
