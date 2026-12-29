-- 1. Prata: Clientes (limpa espaços do nome e padroniza CPF só com números)
CREATE OR REPLACE TABLE prata.clientes AS
SELECT DISTINCT
    id_cliente,
    REGEXP_REPLACE(cpf, '[^0-9]', '', 'g') AS cpf,
    TRIM(nome_cliente) AS nome_cliente,
    CAST(limite_aprovado AS DOUBLE) AS limite_aprovado,
    CAST(data_abertura AS DATE) AS data_abertura,
    dt_ingestao
FROM bronze.crm_clientes;

-- 2. Prata: Bureau (renomeia cpf_consulta para cpf e garante tipos corretos)
CREATE OR REPLACE TABLE prata.bureau AS
SELECT DISTINCT
    REGEXP_REPLACE(cpf_consulta, '[^0-9]', '', 'g') AS cpf,
    CAST(score_credito AS INTEGER) AS score_credito,
    CAST(possui_restricao_externa AS BOOLEAN) AS possui_restricao_externa,
    CAST(renda_presumida AS DOUBLE) AS renda_presumida,
    dt_ingestao
FROM bronze.api_bureau;

-- 3. Prata: Contratos (padroniza CPF e remove possíveis valores negativos)
CREATE OR REPLACE TABLE prata.contratos AS
SELECT DISTINCT
    id_contrato,
    REGEXP_REPLACE(cpf_cliente, '[^0-9]', '', 'g') AS cpf,
    CAST(saldo_devedor AS DOUBLE) AS saldo_devedor,
    CAST(dias_atraso AS INTEGER) AS dias_atraso,
    produto,
    dt_ingestao
FROM bronze.planilha_contratos
WHERE saldo_devedor > 0;
