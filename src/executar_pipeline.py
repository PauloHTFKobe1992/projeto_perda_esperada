import duckdb
import subprocess
import sys

# ==========================================
# PARTE 1: PIPELINE PRINCIPAL (IFRS 9 BASE)
# ==========================================

print("1/8 - Gerando dados simulados...")
subprocess.run([sys.executable, "src/01_gerar_dados.py"], check=True)

print("2/8 - Executando ingestão na camada Bronze...")
subprocess.run([sys.executable, "src/02_ingestao_bronze.py"], check=True)

con = duckdb.connect("lakehouse_credito.duckdb")

print("3/8 - Executando transformações da camada Prata...")
with open("src/03_transform_prata.sql", "r", encoding="utf-8") as f:
    con.execute(f.read())

print("4/8 - Construindo tabela final na camada Ouro (Perda Esperada)...")
with open("src/04_modelagem_ouro.sql", "r", encoding="utf-8") as f:
    con.execute(f.read())

print("\n=== RESUMO EXECUTIVO: PERDA ESPERADA POR STAGE (IFRS 9) ===")
resumo = con.execute("""
    SELECT
        stage_ifrs9,
        COUNT(*) AS qtd_contratos,
        ROUND(SUM(ead), 2) AS exposicao_total_ead,
        ROUND(SUM(perda_esperada_reais), 2) AS perda_esperada_total
    FROM ouro.fato_perda_esperada
    GROUP BY stage_ifrs9
    ORDER BY stage_ifrs9;
""").fetchdf()

print(resumo.to_string(index=False))

# Importante: fecha a conexão antes de chamar os próximos scripts Python,
# senão o DuckDB bloqueia o arquivo por "database lock"!
con.close()

# ==========================================
# PARTE 2: ESTEIRA DE LIMITES E CCF (API)
# ==========================================
print("\n5/8 - Gerando API simulada de limites...")
subprocess.run([sys.executable, "src/01b_gerar_api_limites.py"], check=True)

print("6/8 - Executando ingestão da API na camada Bronze...")
subprocess.run([sys.executable, "src/02b_ingestao_bronze_limites.py"], check=True)

print("7/8 - Executando limpeza de limites na camada Prata...")
subprocess.run([sys.executable, "src/03b_transform_prata_limites.py"], check=True)

print("8/8 - Executando regressão do CCF e gerando nova tabela Ouro...")
subprocess.run([sys.executable, "src/04b_regressao_ccf_ouro.py"], check=True)

print("\nPipeline completo (Base + CCF) executado com sucesso!")
# linha de testes para ver no git a mudanca