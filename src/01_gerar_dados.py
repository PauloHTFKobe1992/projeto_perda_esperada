import os
import json
import random
import pandas as pd
from faker import Faker

fake = Faker("pt_BR")
random.seed(42)

# Garante que a pasta de origem existe
os.makedirs("dados_origem", exist_ok=True)

clientes_crm = []
dados_api_bureau = []
contratos = []

for i in range(1, 51):  # 50 clientes fictícios
    cpf_limpo = fake.cpf().replace(".", "").replace("-", "")
    nome = fake.name()

    # 1. CRM (CSV): simula CPF com formatação (ponto e traço) e espaço extra no nome
    cpf_formatado = f"{cpf_limpo[:3]}.{cpf_limpo[3:6]}.{cpf_limpo[6:9]}-{cpf_limpo[9:]}"
    clientes_crm.append({
        "id_cliente": i,
        "cpf": cpf_formatado,
        "nome_cliente": f"  {nome.upper()}  ",
        "limite_aprovado": round(random.uniform(2000, 30000), 2),
        "data_abertura": fake.date_between(start_date="-3y", end_date="-30d").isoformat()
    })

    # 2. API de Bureau (JSON): simula CPF só com números e score de crédito
    dados_api_bureau.append({
        "cpf_consulta": cpf_limpo,
        "score_credito": random.randint(250, 950),
        "possui_restricao_externa": random.choice([True, False, False]),
        "renda_presumida": round(random.uniform(1800, 15000), 2)
    })

    # 3. Planilha de Contratos (CSV): cada cliente pode ter 1 ou 2 contratos ativos
    for c in range(random.randint(1, 2)):
        saldo = round(random.uniform(500, 12000), 2)
        # Maioria em dia (0 dias), alguns com atraso variado
        dias_atraso = random.choices(
            [0, 15, 45, 75, 110],
            weights=[55, 15, 12, 10, 8]
        )[0]
        contratos.append({
            "id_contrato": f"CTR-{i:03d}-{c+1}",
            "cpf_cliente": cpf_formatado if random.random() > 0.5 else cpf_limpo,
            "saldo_devedor": saldo,
            "dias_atraso": dias_atraso,
            "produto": random.choice(["Empréstimo Pessoal", "Cartão de Crédito", "Consignado"])
        })

# Salva os 3 arquivos
pd.DataFrame(clientes_crm).to_csv("dados_origem/crm_clientes.csv", index=False)
pd.DataFrame(contratos).to_csv("dados_origem/planilha_contratos.csv", index=False)

with open("dados_origem/api_bureau.json", "w", encoding="utf-8") as f:
    json.dump(dados_api_bureau, f, ensure_ascii=False, indent=2)

print("Sucesso! Arquivos gerados na pasta dados_origem/:")
print(f"- {len(clientes_crm)} clientes no CRM")
print(f"- {len(dados_api_bureau)} consultas na API do Bureau")
print(f"- {len(contratos)} contratos na Planilha de Operações")
