"""Pytest configuration and fixtures."""

import pytest
from pathlib import Path


@pytest.fixture
def sample_bcr_content() -> str:
    """Sample BCR bank statement content."""
    return '''Número de Clientes, Nombre, Producto, Moneda, Saldo Inicial
1681107, ORLANDO BRUNO, CR45010200009504224515, USD, 1090.99

Detalle de Estado Bancario
Fecha de Transacción, Referencia de Transacción, Código de Transacción, Descripción de Transacción, Débito de Transacción, Crédito de Transacción, Balance de Transacción
02/01/2025, 406406891, TF, TEF A : 908787542, 250.00, 0.00, 840.99
03/01/2025, 958439668, TS, SINPE MOVIL Fabio_bono_2024, 49.80, 0.00, 791.19
06/01/2025, 108581, WC, I000108581 PAYPAL PRIVATE LIMI, 0.00, 1111.43, 918.66

Resumen de Estado Bancario
'''


@pytest.fixture
def temp_config_file(tmp_path: Path) -> Path:
    """Create a temporary categories config file."""
    config = tmp_path / "categories.yaml"
    config.write_text('''
version: 1
categories:
  - name: "Test Category"
    keywords:
      - test
settings:
  default_category: "Otros"
  batch_size: 10
''')
    return config
