from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "lakehouse_credito.duckdb"

con = duckdb.connect(str(DB_PATH))

# Garante que o schema 'prata' existe
con.execute("CREATE SCHEMA IF NOT EXISTS prata")

# Cria a tabela limpa aplicando todas as regras de qualidade de dados
con.execute("""
    CREATE OR REPLACE TABLE prata.limites_tratados AS
    SELECT DISTINCT
        -- 1. Remove espaços extras nas pontas do ID para o JOIN não falhar
        TRIM(id_contrato) AS id_contrato,
        UPPER(TRIM(modalidade)) AS modalidade,
        
        -- 2. Garante tipos numéricos corretos (DOUBLE)
        CAST(limite_total AS DOUBLE) AS limite_total,
        CAST(saldo_utilizado AS DOUBLE) AS saldo_utilizado,
        
        -- 3. Coluna calculada útil para a regressão: quanto ainda há de limite livre
        ROUND(CAST(limite_total AS DOUBLE) - CAST(saldo_utilizado AS DOUBLE), 2) AS limite_disponivel,
        
        CAST(cancelavel_incondicionalmente AS BOOLEAN) AS cancelavel_incondicionalmente,
        CAST(ccf_historico_observado AS DOUBLE) AS ccf_historico_observado,
        CAST(dt_referencia AS DATE) AS dt_referencia
    FROM bronze.limites_api
    WHERE
        -- 4. Descarta registros com campos obrigatórios nulos
        id_contrato IS NOT NULL
        AND limite_total IS NOT NULL
        AND ccf_historico_observado IS NOT NULL
        -- 5. Descarta limites negativos ou zerados (inconsistência da API)
        AND limite_total > 0
        AND saldo_utilizado >= 0
        -- 6. Garante que o CCF histórico está em uma faixa válida (0 a 1)
        AND ccf_historico_observado BETWEEN 0 AND 1
""")

# Validação de qualidade: compara Bronze vs Prata
qtd_bronze = con.execute("SELECT COUNT(*) FROM bronze.limites_api").fetchone()[0]
qtd_prata = con.execute("SELECT COUNT(*) FROM prata.limites_tratados").fetchone()[0]

print(f"Bronze (bruto):   {qtd_bronze} registros")
print(f"Prata (limpo):    {qtd_prata} registros")
print(f"Descartados:      {qtd_bronze - qtd_prata} registros (duplicados/inválidos)")

con.close()
