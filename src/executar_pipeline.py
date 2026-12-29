import duckdb
import subprocess

print("1/4 - Gerando dados simulados...")
subprocess.run(["python", "src/01_gerar_dados.py"], check=True)

print("2/4 - Executando ingestão na camada Bronze...")
subprocess.run(["python", "src/02_ingestao_bronze.py"], check=True)

con = duckdb.connect("lakehouse_credito.duckdb")

print("3/4 - Executando transformações da camada Prata...")
with open("src/03_transform_prata.sql", "r", encoding="utf-8") as f:
    con.execute(f.read())

print("4/4 - Construindo tabela final na camada Ouro (Perda Esperada)...")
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
con.close()
