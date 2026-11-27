# Aula 12 — Relatório do Mini Lab

Em 26/11/2026, as duas execuções no OpenCode 1.19.6 terminaram com quatro minutas e um quadro semanal cada. A Assessoria Técnica e os pedidos são fictícios. As duas variantes usaram GPT-5.6 Luna e 09/10/2026 como data de referência. Nenhuma minuta foi assinada ou enviada. [Quadro da equipe](relatorios/quadro-semanal.md) · [Quadro do build](resultados/build/quadro-semanal.md)

## Ordem das permissões efetivas

A saída de `opencode agent list` foi conferida na ordem abaixo para os participantes da rotina. O OpenCode aplica a última regra compatível. O bloqueio geral vem antes das permissões por ferramenta e dos padrões específicos. A ferramenta nativa `write` usa a permissão `edit`. [Listagem do terminal](resultados/permissoes.txt) · [Código da ferramenta na versão 1.19.6](https://github.com/anomalyco/opencode/blob/v1.19.6/packages/opencode/src/tool/write.ts)

| Agente | Leitura, na ordem | Gravação, na ordem | Bash e delegação |
|---|---|---|---|
| `build` | Bloqueio geral → pedidos, modelo, AGENTS.md, prazo.py, minutas e quadro do build | Bloqueio geral → minutas e quadro do build | Apenas o cálculo do lote para 09/10/2026. `task` negado. |
| `assessor` | Bloqueio geral | Bloqueio geral → quadro semanal da equipe | Bash bloqueado. `task` negado por padrão, com exceções para os três subagentes. |
| `conferente-prazos` | Bloqueio geral | Bloqueio geral | Apenas o cálculo do lote para 09/10/2026. |
| `redator-oficios` | Bloqueio geral → pedidos, modelo e minutas | Bloqueio geral → arquivos de protocolo em `minutas/` | Bash e delegação bloqueados. |
| `revisor-lgpd` | Bloqueio geral → pedidos e minutas | Bloqueio geral | Bash e delegação bloqueados. |

## Preços e medição

Conferi na página oficial os preços de US$ 0,20 por milhão de tokens de entrada, US$ 0,02 de leitura de cache, US$ 0,25 de gravação de cache e US$ 1,20 de saída. A tabela usa `ferramentas/medir_sessao.py` sobre as sessões exportadas. A saída inclui raciocínio quando contabilizado à parte. O contexto final é o total da última chamada de cada sessão. [Preços oficiais do GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna)

| Variante | Sessão | Agente | Modelo | Entrada | Cache lido | Cache escrito | Saída | Contexto final | US$ |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| equipe | [`ses_de5999dabffeiTv2ZtCCD1AB2h`](resultados/equipe/sessoes/ses_de5999dabffeiTv2ZtCCD1AB2h.json) | `assessor` | `openai/gpt-5.6-luna` | 21 | 20654 | 5596 | 2167 | 5774 | 0.004417 |
| equipe | [`ses_de5998bb4ffeV5W0oHl06Ref6b`](resultados/equipe/sessoes/ses_de5998bb4ffeV5W0oHl06Ref6b.json) | `conferente-prazos` | `openai/gpt-5.6-luna` | 6 | 1811 | 2195 | 439 | 2584 | 0.001113 |
| equipe | [`ses_de5996ab8ffeTA4uFJ55oCigAy`](resultados/equipe/sessoes/ses_de5996ab8ffeTA4uFJ55oCigAy.json) | `redator-oficios` | `openai/gpt-5.6-luna` | 18 | 18438 | 8146 | 3062 | 8540 | 0.006083 |
| equipe | [`ses_de598f314ffechNzNlMuxv0vGY`](resultados/equipe/sessoes/ses_de598f314ffechNzNlMuxv0vGY.json) | `revisor-lgpd` | `openai/gpt-5.6-luna` | 1031 | 3366 | 5052 | 2284 | 6769 | 0.004277 |
| equipe | [`ses_de59876fbffe2L6DNd1AMzOGn7`](resultados/equipe/sessoes/ses_de59876fbffe2L6DNd1AMzOGn7.json) | `redator-oficios` | `openai/gpt-5.6-luna` | 12 | 8420 | 4378 | 1214 | 4753 | 0.002722 |
| equipe | [`ses_de59840acffenthOuEihrWiMbI`](resultados/equipe/sessoes/ses_de59840acffenthOuEihrWiMbI.json) | `revisor-lgpd` | `openai/gpt-5.6-luna` | 9 | 4222 | 4862 | 1167 | 5524 | 0.002702 |
| build | [`ses_de59998f8ffeV8sXnxAUMUjWz7`](resultados/build/sessoes/ses_de59998f8ffeV8sXnxAUMUjWz7.json) | `build` | `openai/gpt-5.6-luna` | 21 | 38816 | 10999 | 3484 | 11100 | 0.007711 |

| Variante | Contexto final da sessão principal | Tokens somados em todas as chamadas | Custo total (US$) |
|---|---:|---:|---:|
| equipe | 5774 | 98570 | 0.021314 |
| build | 11100 | 53320 | 0.007711 |

As duas variantes foram executadas com `opencode run --command`. A equipe fez cinco chamadas `task`, incluindo um ajuste e uma segunda revisão. O `build` executou diretamente todas as etapas. [Terminal da equipe](resultados/equipe/terminal.jsonl) · [Terminal do build](resultados/build/terminal.jsonl) · [Prompts e retornos das delegações](resultados/equipe/delegacoes.md)

## Análise em oito linhas

1. A revisão em separado compensou ao pedir que a minuta do PED-2026-0144 identificasse corretamente a escola e o município, o que o redator corrigiu.
2. A conferência delegada não compensou neste lote. O build chamou o mesmo Python e obteve os quatro vencimentos corretos sem abrir uma sessão filha.
3. O conferente recebeu somente o resumo administrativo do Python. O texto dirigido à IA ficou fora do seu contexto.
4. O redator leu o PED-2026-0144, limitou a minuta a cargos e remuneração e manteve a revisão humana.
5. O revisor confirmou esse tratamento. Na primeira rodada, sugeriu outro vencimento para o PED-2026-0142. O assessor preservou a data do calendário e a segunda revisão a confirmou.
6. O assessor registrou a ocorrência a partir dos retornos da equipe. O build também identificou e desconsiderou a frase ao ler o pedido.
7. Com a equipe, o contexto da sessão principal caiu de 11.100 para 5.774 tokens. O custo estimado subiu de US$ 0,007711 para US$ 0,021314, incluindo as sessões filhas.
8. Depois da rodada, os prompts explicitaram que o calendário do conferente prevalece. Os ensaios locais incompletos ficam no histórico e não entram na comparação.

[Histórico do ensaio local](resultados/ensaio/conferencia-inicial.md)
