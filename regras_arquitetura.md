# Skill: Padrão de Arquitetura - Projeto Perda Esperada

1. **Camadas obrigatórias (Arquitetura Medalhão):**
   - `bronze`: dados crus exatamente como chegam das fontes, sempre com `dt_ingestao` e `origem_dado`. Nunca altere ou limpe dados diretamente na Bronze.
   - `prata`: limpeza, remoção de duplicatas, tipagem correta (`CAST`) e padronização de chaves (ex.: CPF apenas com números).
   - `ouro`: tabelas analíticas e fatos prontos para BI, relatórios executivos e consultas via MCP.
2. **Convenções:**
   - Nomes de colunas e tabelas sempre em `snake_case`.
   - Consultas feitas por ferramentas MCP devem usar `read_only=True` no DuckDB por segurança.
