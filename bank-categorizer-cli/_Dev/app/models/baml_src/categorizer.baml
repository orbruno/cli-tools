// Bank Transaction Categorizer
// Uses LLM to categorize bank transactions

// Input: Raw transaction from bank statement
class TransactionInput {
    fecha string @description("Transaction date")
    codigo string @description("Transaction code (TF, TS, MD, CP, etc.)")
    descripcion string @description("Original bank description")
    monto float @description("Transaction amount")
    tipo string @description("debito or credito")
}

// Output: Enriched transaction with category and project
class CategorizedTransaction {
    fecha string
    descripcion_original string
    descripcion_limpia string @description("Human-readable description in Spanish")
    beneficiario string @description("Person, company, or entity name extracted from description")
    categoria string @description("Category from the provided list")
    proyecto string @description("Project name if applicable, empty string if none")
    monto float
    tipo string
}

// Project definition for matching transactions
class ProjectDefinition {
    nombre string @description("Project name")
    descripcion string @description("What this project is about")
    keywords string[] @description("Keywords to match in transaction descriptions")
    fecha_inicio string @description("Project start date (DD/MM/YYYY)")
    fecha_fin string @description("Project end date, empty if ongoing")
}

// Main categorization function
function CategorizeTransactions(
    transactions: TransactionInput[],
    available_categories: string[],
    projects: ProjectDefinition[]
) -> CategorizedTransaction[] {
    client GeminiFlash
    prompt #"
        Eres un asistente financiero que categoriza transacciones bancarias de Costa Rica.

        ## Categorías Disponibles
        {{ available_categories }}

        ## Proyectos Activos
        {{ projects }}

        ## Transacciones a Categorizar
        {{ transactions }}

        Para cada transacción:
        1. Extrae el beneficiario (nombre de persona o empresa)
        2. Crea una descripción limpia y legible en español
        3. Asigna la categoría más apropiada de la lista
        4. Si la transacción coincide con un proyecto (por keywords, fecha, y descripción), asigna el nombre del proyecto. Si no aplica ningún proyecto, deja el campo "proyecto" como string vacío ""

        ### Asignación de Proyectos:
        - Revisa las keywords de cada proyecto contra la descripción
        - Verifica que la fecha de la transacción esté dentro del rango del proyecto
        - Si hay match, asigna el nombre del proyecto
        - Si no hay match o no hay proyectos definidos, usa ""

        ### Patrones Comunes:
        - SINPE MOVIL [nombre]_[descripcion] → Extraer nombre como beneficiario
        - INS[numeros] o MARIROLGAR → Seguros (INS Costa Rica)
        - DTR:Pago_electronico → Pago de tarjeta de crédito
        - VULTR, ANTHROPIC, CLOUDFLARE → Servicios tecnológicos
        - PAYPAL *[merchant] → Extraer nombre del merchant
        - TEF A : [numero] → Transferencia bancaria
        - Fideicomiso → Pago de hipoteca/fideicomiso

        ### Códigos de Transacción:
        - TF = Transferencia
        - TS = SINPE MOVIL
        - MD = Débito/Pago tarjeta
        - CP = Compra con tarjeta
        - WC = Crédito entrante (Wire Credit)
        - MC = Crédito SINPE entrante
        - 59 = Comisión
        - 3O = Intereses
        - 3V = Cargo por transferencia internacional

        {{ ctx.output_format }}
    "#
}

// Test case
test categorize_test {
    functions [CategorizeTransactions]
    args {
        transactions [
            {
                fecha "06/01/2025"
                codigo "TS"
                descripcion "SINPE MOVIL Fideicomiso_Bruno_"
                monto 354.58
                tipo "debito"
            },
            {
                fecha "12/11/2025"
                codigo "TS"
                descripcion "SINPE MOVIL Materiales_porton"
                monto 89.59
                tipo "debito"
            },
            {
                fecha "22/11/2025"
                codigo "TS"
                descripcion "SINPE MOVIL Fabio_y_soldador_p"
                monto 85.34
                tipo "debito"
            }
        ]
        available_categories [
            "Hipoteca/Fideicomiso",
            "Seguros",
            "Mantenimiento Casa",
            "Servicios Tech",
            "Otros"
        ]
        projects [
            {
                nombre "Portón Casa Paz"
                descripcion "Construcción del portón eléctrico de la casa"
                keywords ["porton", "soldador", "materiales_porton"]
                fecha_inicio "01/11/2025"
                fecha_fin "31/12/2025"
            }
        ]
    }
}
