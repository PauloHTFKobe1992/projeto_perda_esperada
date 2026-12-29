from pathlib import Path
import duckdb

# 1. Define os caminhos relativos à raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "lakehouse_credito.duckdb"
ARQUIVO_JSON = BASE_DIR / "dados_origem" / "api_limites.json"

# 2. Abre o Lakehouse em modo escrita (padrão)
con = duckdb.connect(str(DB_PATH))

# 3. Garante que o schema 'bronze' existe (se já existir, não dá erro)
con.execute("CREATE SCHEMA IF NOT EXISTS bronze")

# 4. Lê o JSON bruto direto com read_json_auto e salva na tabela bronze.limites_api
#    Mantém TODAS as sujeiras (duplicados, espaços, nulos e negativos) de propósito!
con.execute(f"""
    CREATE OR REPLACE TABLE bronze.limites_api AS
    SELECT
        *,
        CURRENT_TIMESTAMP AS dt_ingestao,
        'api_limites.json' AS origem_dado
    FROM read_json_auto('{ARQUIVO_JSON.as_posix()}')
""")

# 5. Confere quantos registros entraram na Bronze
qtd = con.execute("SELECT COUNT(*) FROM bronze.limites_api").fetchone()[0]
print(f"Camada Bronze atualizada: bronze.limites_api com {qtd} registros brutos.")

con.close()
