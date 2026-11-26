"""Gera o banco SQLite a partir das tabelas Gold e devolve o caminho do .db."""

import sqlite3
from pathlib import Path

from pyspark.sql import DataFrame, functions as F

def gravar_sqlite(tabelas: dict[str, DataFrame], destino: Path) -> Path:
    destino.parent.mkdir(parents=True, exist_ok=True)

    if destino.exists():
        destino.unlink()

    conexao = sqlite3.connect(destino)
    try:
        conexao.executescript("""
            CREATE TABLE dim_data (
            cod_data INTEGER PRIMARY KEY, data TEXT NOT NULL, ano INTEGER, mes INTEGER, dia INTEGER,
            trimestre INTEGER, dia_semana INTEGER, eh_fim_de_semana INTEGER, ano_mes INTEGER
            );
            CREATE TABLE dim_cliente (
            cod_cliente INTEGER PRIMARY KEY, customer_unique_id TEXT NOT NULL,
            cidade TEXT, estado TEXT, cep_prefixo TEXT
            );
            CREATE TABLE dim_vendedor (
            cod_vendedor INTEGER PRIMARY KEY, seller_id TEXT NOT NULL,
            cidade TEXT, estado TEXT, cep_prefixo TEXT
            );
            CREATE TABLE dim_produto (
            cod_produto INTEGER PRIMARY KEY, product_id TEXT NOT NULL,
            categoria_pt TEXT, categoria_en TEXT, peso_g INTEGER,
            comprimento_cm INTEGER, altura_cm INTEGER, largura_cm INTEGER, fotos_qty INTEGER
            );
            CREATE TABLE fato_itens (
            order_id TEXT NOT NULL, order_item_id INTEGER NOT NULL, cod_cliente INTEGER NOT NULL REFERENCES dim_cliente(cod_cliente), cod_produto INTEGER NOT NULL REFERENCES dim_produto(cod_produto),
            cod_vendedor INTEGER NOT NULL REFERENCES dim_vendedor(cod_vendedor), cod_data INTEGER NOT NULL REFERENCES dim_data(cod_data), price NUMERIC(12,2), freight_value NUMERIC(12,2),
            PRIMARY KEY (order_id, order_item_id)
            );
            CREATE TABLE fato_pagamentos (
            order_id TEXT NOT NULL, payment_sequential INTEGER NOT NULL, cod_cliente INTEGER NOT NULL REFERENCES dim_cliente(cod_cliente), cod_data INTEGER NOT NULL REFERENCES dim_data(cod_data),
            payment_type TEXT, payment_installments INTEGER, payment_value NUMERIC(12,2),
            PRIMARY KEY (order_id, payment_sequential)
            );
            """)
        ordem_tabelas = [
            "dim_data",
            "dim_cliente",
            "dim_vendedor",
            "dim_produto",
            "fato_itens",
            "fato_pagamentos",
        ]

        conexao.execute("PRAGMA foreign_keys = ON;")

        for nome_tabela in ordem_tabelas:
            tabela = tabelas[nome_tabela]
            for coluna, tipo in tabela.dtypes:
                if tipo.startswith("decimal"):
                    tabela = tabela.withColumn(coluna, F.col(coluna).cast("double"))
            tabela.toPandas().to_sql(
                nome_tabela,
                conexao,
                if_exists="append",
                index=False,
            )

        conexao.executescript("""

            -- ============================================================
            -- 1. CHAVES ESTRANGEIRAS (FKs) DE fato_itens
            -- ============================================================
            CREATE INDEX idx_fato_itens_cod_cliente  ON fato_itens(cod_cliente);
            CREATE INDEX idx_fato_itens_cod_produto  ON fato_itens(cod_produto);
            CREATE INDEX idx_fato_itens_cod_vendedor ON fato_itens(cod_vendedor);
            CREATE INDEX idx_fato_itens_cod_data     ON fato_itens(cod_data);

            -- ============================================================
            -- 2. CHAVES ESTRANGEIRAS (FKs) DE fato_pagamentos
            -- ============================================================
            CREATE INDEX idx_fato_pagamentos_cod_cliente ON fato_pagamentos(cod_cliente);
            CREATE INDEX idx_fato_pagamentos_cod_data    ON fato_pagamentos(cod_data);

            -- ============================================================
            -- 3. AGRUPAMENTOS E FILTROS FREQUENTES DE BI
            -- ============================================================
            CREATE INDEX idx_dim_data_ano_mes            ON dim_data(ano_mes);
            CREATE INDEX idx_dim_produto_categoria_pt   ON dim_produto(categoria_pt);
            CREATE INDEX idx_fato_pagamentos_tipo        ON fato_pagamentos(payment_type);
            CREATE INDEX idx_dim_vendedor_estado         ON dim_vendedor(estado);
        """)

    finally:
        conexao.close()

    return destino
