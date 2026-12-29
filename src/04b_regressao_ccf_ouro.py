from pathlib import Path
import duckdb
import numpy as np
from sklearn.linear_model import LinearRegression

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "lakehouse_credito.duckdb"

con = duckdb.connect(str(DB_PATH))

# 1. Faz o JOIN da Prata (limites tratados) com a tabela de perda esperada
#    Atenção: se alguma coluna na sua ouro.fato_perda_esperada tiver nome diferente
#    (ex.: pd, lgd, dias_atraso, stage), ajuste apenas no SELECT abaixo!
df = con.execute("""
    SELECT
        l.id_contrato,
        l.modalidade,
        l.limite_total,
        l.saldo_utilizado,
        l.limite_disponivel,
        l.cancelavel_incondicionalmente,
        l.ccf_historico_observado,
        p.dias_atraso,
        p.pd,
        p.lgd,
        p.ead AS ead_anterior,
        p.perda_esperada_reais AS perda_esperada_anterior
    FROM prata.limites_tratados l
    INNER JOIN ouro.fato_perda_esperada p
        ON l.id_contrato = p.id_contrato
""").fetchdf()

print(f"Registros cruzados no JOIN (Prata x Ouro): {len(df)}")

# 2. Define as variáveis explicativas (X) e a variável alvo (y) para a regressão
X = df[["dias_atraso", "limite_disponivel"]]
y = df["ccf_historico_observado"]

# 3. Treina o modelo de Regressão Linear
modelo = LinearRegression()
modelo.fit(X, y)

# 4. Prevê o CCF e garante que fique dentro da faixa válida de 0% a 100% (0 a 1)
ccf_previsto = modelo.predict(X)
df["ccf_estimado"] = np.round(np.clip(ccf_previsto, 0.0, 1.0), 4)

# 5. Regra de negócio (Banco Central): recalcula a EAD e a nova Perda Esperada
#    Para limites canceláveis incondicionalmente, aplicamos um redutor (ex.: fator 0.50 no limite livre)
fator_cancelavel = np.where(df["cancelavel_incondicionalmente"], 0.50, 1.00)
df["ead_com_ccf"] = np.round(
    df["saldo_utilizado"] + (df["limite_disponivel"] * df["ccf_estimado"] * fator_cancelavel),
    2
)
df["perda_esperada_ccf"] = np.round(df["pd"] * df["lgd"] * df["ead_com_ccf"], 2)

# 6. Mostra o resumo comparativo no terminal
print("\n--- Coeficientes da Regressão Linear ---")
print(f"Intercepto: {modelo.intercept_:.4f}")
print(f"Peso (dias_atraso): {modelo.coef_[0]:.6f}")
print(f"Peso (limite_disponivel): {modelo.coef_[1]:.8f}")
print(f"R² do modelo: {modelo.score(X, y):.4f}")

print("\n--- Impacto Financeiro (Antes vs Depois do CCF) ---")
print(f"EAD Anterior:            R$ {df['ead_anterior'].sum():,.2f}")
print(f"EAD com CCF:             R$ {df['ead_com_ccf'].sum():,.2f}")
print(f"Perda Esperada Anterior: R$ {df['perda_esperada_anterior'].sum():,.2f}")
print(f"Perda Esperada com CCF:  R$ {df['perda_esperada_ccf'].sum():,.2f}")

# 7. Salva o DataFrame final na camada Ouro do DuckDB
con.register("df_resultado", df)
con.execute("CREATE SCHEMA IF NOT EXISTS ouro")
con.execute("""
    CREATE OR REPLACE TABLE ouro.fato_perda_esperada_ccf AS
    SELECT * FROM df_resultado
""")

print("\nTabela ouro.fato_perda_esperada_ccf criada com sucesso!")
con.close()
# teste para aprovacao de PR no git