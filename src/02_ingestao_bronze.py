import duckdb
from datetime import datetime

# Conecta (ou cria) o seu Data Lakehouse local
con = duckdb.connect("lakehouse_credito.duckdb")

# Cria os schemas das 3 camadas da Arquitetura Medalhão
con.execute("CREATE SCHEMA IF NOT EXISTS bronze;")
con.execute("CREATE SCHEMA IF NOT EXISTS prata;")
con.execute("CREATE SCHEMA IF NOT EXISTS ouro;")

agora = datetime.now().isoformat()

# 1. Ingestão da API (JSON) para a camada Bronze
con.execute(f"""
    CREATE OR REPLACE TABLE bronze.api_bureau AS
    SELECT 
        *,
        '{agora}' AS dt_ingestao,
        'API_BUREAU_JSON' AS origem_dado
    FROM read_json_auto('dados_origem/api_bureau.json');
""")

# 2. Ingestão do CRM (CSV) para a camada Bronze
con.execute(f"""
    CREATE OR REPLACE TABLE bronze.crm_clientes AS
    SELECT 
        *,
        '{agora}' AS dt_ingestao,
        'CRM_INTERNO' AS origem_dado
    FROM read_csv_auto('dados_origem/crm_clientes.csv');
""")

# 3. Ingestão da Planilha de Contratos (CSV) para a camada Bronze
con.execute(f"""
    CREATE OR REPLACE TABLE bronze.planilha_contratos AS
    SELECT 
        *,
        '{agora}' AS dt_ingestao,
        'PLANILHA_OPERACOES' AS origem_dado
    FROM read_csv_auto('dados_origem/planilha_contratos.csv');
""")

print("Ingestão na camada Bronze concluída com sucesso!")
con.close()
