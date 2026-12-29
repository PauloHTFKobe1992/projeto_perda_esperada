import json
import random
from pathlib import Path
import duckdb

# 1. Garante reprodutibilidade: toda vez que rodar, gera os mesmos dados aleatórios
random.seed(42)

# 2. Define os caminhos usando Path (funciona igual no Windows, Mac e Linux)
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "lakehouse_credito.duckdb"
SAIDA_JSON = BASE_DIR / "dados_origem" / "api_limites.json"

# Garante que a pasta dados_origem existe antes de salvar o arquivo
SAIDA_JSON.parent.mkdir(parents=True, exist_ok=True)

# 3. Lê os contratos reais que já existem no seu Lakehouse (para o JOIN bater depois!)
con = duckdb.connect(str(DB_PATH), read_only=True)
contratos = con.execute("""
    SELECT id_contrato, ead, dias_atraso
    FROM ouro.fato_perda_esperada
""").fetchall()
con.close()

registros_api = []

# 4. Para cada contrato, simula o retorno de uma API de limites rotativos
for id_contrato, saldo_utilizado, dias_atraso in contratos:
    # Simula um limite total sempre maior que o saldo já utilizado
    fator_limite = random.uniform(1.15, 2.8)
    limite_total = round(float(saldo_utilizado) * fator_limite, 2)
    saldo_devedor = round(float(saldo_utilizado), 2)

    # Regra de negócio: calcula o histórico de quanto o cliente costuma puxar do limite livre (0 a 1)
    # Clientes com mais dias de atraso tendem a usar mais do limite antes do default
    base_ccf = 0.25 + (min(dias_atraso, 120) / 120) * 0.55
    ccf_historico_observado = round(min(max(base_ccf + random.uniform(-0.10, 0.10), 0.05), 0.95), 4)

    # Regra do Banco Central (Res. 4.966): limites canceláveis incondicionalmente têm tratamento diferente
    cancelavel_incondicionalmente = random.choice([True, False])

    registro = {
        "id_contrato": f" {id_contrato} " if random.random() < 0.2 else id_contrato,  # sujeira: espaços extras
        "modalidade": random.choice(["CARTAO_CREDITO", "CHEQUE_ESPECIAL"]),
        "limite_total": limite_total,
        "saldo_utilizado": saldo_devedor,
        "cancelavel_incondicionalmente": cancelavel_incondicionalmente,
        "ccf_historico_observado": ccf_historico_observado,
        "dt_referencia": "2026-12-29"
    }
    registros_api.append(registro)

# 5. Injeta "sujeira" proposital de API real para tratarmos na Camada Prata:
# a) Registros duplicados
for _ in range(4):
    registros_api.append(random.choice(registros_api).copy())

# b) Limite negativo (erro de digitação/sistema na origem)
registros_api.append({
    "id_contrato": "CTR-INVALIDO-NEG",
    "modalidade": "CARTAO_CREDITO",
    "limite_total": -5000.00,
    "saldo_utilizado": 1200.00,
    "cancelavel_incondicionalmente": False,
    "ccf_historico_observado": 0.50,
    "dt_referencia": "2026-12-29"
})

# c) Limite nulo (campo ausente no payload da API)
registros_api.append({
    "id_contrato": "CTR-INVALIDO-NULL",
    "modalidade": "CHEQUE_ESPECIAL",
    "limite_total": None,
    "saldo_utilizado": 800.00,
    "cancelavel_incondicionalmente": True,
    "ccf_historico_observado": None,
    "dt_referencia": "2026-12-29"
})

# 6. Salva tudo no formato JSON (exatamente como uma resposta REST de API)
with open(SAIDA_JSON, "w", encoding="utf-8") as f:
    json.dump(registros_api, f, ensure_ascii=False, indent=2)

print(f"API simulada gerada com sucesso em: {SAIDA_JSON}")
print(f"Total de registros no payload (com sujeiras): {len(registros_api)}")
