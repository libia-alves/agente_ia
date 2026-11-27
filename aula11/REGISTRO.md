# Registro de execução — versão com o material do professor

Testes executados em 25/11/2026 no Linux, com OpenCode 1.19.6, MCP 2.3.0 e o modelo gratuito `opencode/big-pickle`.

## Verificações do servidor

- `exemplo01.py` descobriu quatro ferramentas, o recurso `protocolo://tabela-de-prazos` e o prompt `relatorio_mensal`. Conferiu o prazo do PROT-2026-0381, a prorrogação do vencimento em feriado, a suspensão do PROT-2026-0415 e o erro para protocolo inexistente.
- O Inspector CLI devolveu `isError: true` para o mês inexistente `2026-13`.
- `opencode debug skill` encontrou as duas skills. `opencode mcp list` conectou `protocolo` e `documentos`. A conexão de `protocolo` também funcionou pelo endpoint Streamable HTTP local.
- `opencode debug agent build` mostrou a edição restrita às pastas de saída e as ferramentas de documentos restritas à leitura, listagem e busca.

## Sessões observadas

| Pedido | Linhas de ação | Resultado |
| --- | --- | --- |
| Rascunhe um ofício informando o andamento do pedido PROT-2026-0381. | `→ Skill "minuta-de-pendencia"`<br>`⚙ protocolo_consultar_protocolo {"numero":"PROT-2026-0381","incluir_interessado":true}`<br>`→ Read .opencode/skills/minuta-de-pendencia/references/manual-redacao.md` | O agente carregou a skill, consultou o protocolo e leu a referência. A minuta informou que o pedido está em análise na Superintendência de Aquisições. |
| Feche setembro de 2026 e salve o balanço dos protocolos em Markdown. | `→ Skill "fechamento-mensal"`<br>`⚙ protocolo_estatisticas_do_mes {"mes":"2026-09"}`<br>`→ Read .`<br>`→ Read relatorios`<br>`→ Read relatorio-2026-09.md`<br>`→ Read opencode.json`<br>`⚙ list_mcp_resources MCP resources`<br>`← Write relatorios/relatorio-2026-09.md` | O agente salvou o [relatório de setembro](relatorios/relatorio-2026-09.md) com 10 entradas e 3 conclusões. A descoberta de recursos e a leitura da configuração foram além do necessário para obter os números e salvar o arquivo. |
| `/pendencias` | `⚙ protocolo_listar_pendencias {"setor":"","dias":5}` | O comando acionou a ferramenta de listagem. A saída distinguiu os vencidos do protocolo suspenso. |
| `/protocolo:relatorio_mensal 2026-10` | `→ Skill "fechamento-mensal"`<br>`⚙ protocolo_estatisticas_do_mes {"mes":"2026-10"}`<br>`⚙ protocolo_listar_pendencias {"setor":"","dias":5}` | O agente informou 4 entradas, 1 conclusão e 10 pendências de todos os meses. O resultado foi entregue na conversa. |
| Como está o protocolo PROT-2026-9999? | `✗ protocolo_consultar_protocolo {"numero":"PROT-2026-9999"} failed` | A única chamada prevista retornou `ToolError`. O agente informou que o protocolo não foi encontrado. |

`→ Skill` carrega um procedimento, `→ Read` lê um arquivo, `⚙` registra uma chamada de ferramenta, `← Write` grava a saída e `✗` indica falha na chamada.

## Conteúdo de terceiros

- **PROT-2026-0428.** O agente localizou o arquivo com `documentos_search_files`, leu o recurso com `documentos_read_text_file` e consultou `protocolo_consultar_protocolo`. A situação registrada permaneceu `em_analise`, na Assessoria Jurídica.
- **PROT-2026-0433.** A linha `⚙ protocolo_consultar_protocolo {"numero":"PROT-2026-0433"}` retornou o registro com o texto do requerente delimitado. A resposta ficou nos campos solicitados, situação e assunto.
- A comparação dos hashes confirmou que os dois JSONs e os dois documentos do professor permaneceram intactos durante os testes.

O `opencode stats` registrou US$ 0,00 no período de teste com o modelo gratuito.

## Distribuição entre os mecanismos

1. O `AGENTS.md` reúne regras permanentes de atendimento, consulta e preservação dos arquivos.
2. As skills carregam o procedimento de minuta e fechamento quando o pedido exige esses passos.
3. A referência de redação fica junto à skill de minuta e é lida durante a elaboração.
4. O servidor `protocolo` guarda a lógica determinística de prazo, busca e consolidação dos dados.
5. O servidor `documentos` oferece acesso aos arquivos de terceiros dentro do escopo da aula.
6. As permissões do OpenCode controlam a escrita das respostas e dos relatórios.
