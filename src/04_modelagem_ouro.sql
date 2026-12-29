CREATE OR REPLACE TABLE ouro.fato_perda_esperada AS
WITH base_unificada AS (
    SELECT
        c.id_contrato,
        cl.cpf,
        cl.nome_cliente,
        b.score_credito,
        c.saldo_devedor AS ead,          -- Exposição no Default
        c.dias_atraso,
        -- Regra de negócio para PD (Probabilidade de Default)
        CASE
            WHEN c.dias_atraso > 90 THEN 0.85
            WHEN c.dias_atraso > 60 THEN 0.50
            WHEN c.dias_atraso > 30 THEN 0.25
            WHEN b.score_credito < 400 THEN 0.15
            ELSE 0.03
        END AS pd,
        -- LGD fixa de 60% para carteira sem garantia
        0.60 AS lgd
    FROM prata.contratos c
    LEFT JOIN prata.clientes cl ON c.cpf = cl.cpf
    LEFT JOIN prata.bureau b ON c.cpf = b.cpf
)
SELECT
    *,
    ROUND(ead * pd * lgd, 2) AS perda_esperada_reais,
    CASE
        WHEN dias_atraso <= 30 THEN 'Stage 1 (Adimplente / Risco Baixo)'
        WHEN dias_atraso <= 90 THEN 'Stage 2 (Aumento de Risco)'
        ELSE 'Stage 3 (Inadimplente / Default)'
    END AS stage_ifrs9
FROM base_unificada;
