# Aula 12 — Veja o Mini Lab funcionando

**Comece pelo [quadro semanal gerado pelo OpenCode](relatorios/quadro-semanal.md).** O assessor chamou o conferente de prazos, o redator de ofícios e o revisor. A rotina produziu quatro minutas para leitura humana.

| Pedido | Vencimento | Situação em 09/10/2026 |
|---|---|---|
| [0141 — Transporte escolar](minutas/PED-2026-0141.md) | 13/10/2026 | Urgente |
| [0143 — Readaptação funcional](minutas/PED-2026-0143.md) | 19/10/2026 | No prazo |
| [0144 — Cargos e remunerações](minutas/PED-2026-0144.md) | 26/10/2026 | No prazo |
| [0142 — Reformas escolares](minutas/PED-2026-0142.md) | 03/11/2026 | No prazo |

## Ver no terminal

Na pasta `agente_ia`, rode o comando abaixo. Ele mostra o que aconteceu na execução gravada, sem chamar a API.

```bash
python3 aula12/ferramentas/demonstrar.py --ver
```

Para rodar de novo ao vivo, omita `--ver`. O script mostra cada etapa à medida que ela termina e atualiza o quadro e as minutas. Ele usa o GPT-5.6 Luna na API da OpenAI. A chave pode estar na variável `OPENAI_API_KEY`, em `aula12/.env` ou no arquivo já usado na Aula 08. Se o OpenCode estiver fora do PATH, o script usa a versão 1.19.6 via `npx`. [Preço oficial do modelo](https://developers.openai.com/api/docs/models/gpt-5.6-luna)

```bash
python3 aula12/ferramentas/demonstrar.py
```

## Entrega da aula

- [Relatório com permissões, análise e comparação de consumo](RELATORIO.md)
- [O que foi enviado e devolvido em cada delegação](resultados/equipe/delegacoes.md)
- [Quadro semanal gerado pelo build, sem subagentes](resultados/build/quadro-semanal.md)
- [Terminal da equipe](resultados/equipe/terminal.jsonl) e [terminal do build](resultados/build/terminal.jsonl)

Os comandos do OpenCode ficam em `.opencode/commands/`. Execute-os dentro de `aula12/`. O OpenCode 1.19.6 usa caminhos relativos à raiz Git para conferir permissões de arquivo.

```bash
opencode agent list
opencode run --pure --command rotina-semanal
opencode run --pure --command rotina-semanal-build
```

Para conferir os números armazenados no relatório, use o ID da sessão principal que aparece no relatório ou na primeira linha do terminal JSONL.

```bash
python3 ferramentas/medir_sessao.py ID_EQUIPE --ler-de resultados/equipe/sessoes
python3 ferramentas/medir_sessao.py ID_BUILD --ler-de resultados/build/sessoes
```
