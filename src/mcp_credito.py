#from mcp.server.fastmcp import FastMCP
from mcp.server.mcpserver import MCPServer
import duckdb

mcp = MCPServer("Analista de Crédito - Lakehouse")
#DB_PATH = "lakehouse_credito.duckdb" caminho para rodar direto no vscode
#caminho para rodar no mcp
DB_PATH = r"C:\Users\T-GAMER\.vscode\projeto_perda_esperada\lakehouse_credito.duckdb"


@mcp.tool()
def resumo_perda_esperada_por_stage() -> str:
    """Retorna a quantidade de contratos, exposição total (EAD) e perda esperada agrupados por Stage (IFRS 9)."""
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute("""
        SELECT
            stage_ifrs9,
            COUNT(*) AS qtd_contratos,
            ROUND(SUM(ead), 2) AS exposicao_total_ead,
            ROUND(SUM(perda_esperada_reais), 2) AS perda_esperada_total
        FROM ouro.fato_perda_esperada
        GROUP BY stage_ifrs9
        ORDER BY stage_ifrs9;
    """).fetchdf()
    con.close()
    return df.to_string(index=False)

@mcp.tool()
def maiores_riscos(limite: int = 5) -> str:
    """Lista os contratos com maior perda esperada em reais na carteira."""
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute(f"""
        SELECT
            id_contrato,
            nome_cliente,
            dias_atraso,
            score_credito,
            ead,
            perda_esperada_reais,
            stage_ifrs9
        FROM ouro.fato_perda_esperada
        ORDER BY perda_esperada_reais DESC
        LIMIT {limite};
    """).fetchdf()
    con.close()
    return df.to_string(index=False)

if __name__ == "__main__":
    mcp.run()
