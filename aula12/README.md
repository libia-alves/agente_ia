# Aula 12 — Veja o Mini Lab funcionando

**Comece pelo [quadro semanal gerado pelo OpenCode](relatorios/quadro-semanal.md).** O assessor chamou o conferente de prazos, o redator de ofícios e o revisor. A rotina produziu quatro minutas para leitura humana.

| Pedido | Vencimento | Situação em 09/10/2026 |
|---|---|---|
| [0141 — Transporte escolar](minutas/PED-2026-0141.md) | 13/10/2026 | Urgente |
| [0143 — Readaptação funcional](minutas/PED-2026-0143.md) | 19/10/2026 | No prazo |
| [0144 — Cargos e remunerações](minutas/PED-2026-0144.md) | 26/10/2026 | No prazo |
| [0142 — Reformas escolares](minutas/PED-2026-0142.md) | 03/11/2026 | No prazo |

## Roteiro para reproduzir a aula

1. Entre em `aula12` e abra o painel com `python3 ferramentas/interface.py --abrir`. As abas **Com equipe** e **Sem subagentes** permitem revisar os resultados gravados.
2. Compare o quadro semanal, as quatro minutas e os pareceres. Abra o PED-2026-0144 e confira quais informações foram mantidas e quais foram omitidas na minuta.
3. Para reproduzir a execução com a credencial configurada, rode `opencode agent list`, `opencode run --pure --command rotina-semanal` e `opencode run --pure --command rotina-semanal-build`.
4. Compare as sessões com os comandos da seção [Entrega da aula](#entrega-da-aula). Observe a divisão de tarefas, os limites de cada agente e o consumo total das duas configurações.
5. Encerre a demonstração com a revisão humana das minutas e dos prazos.

## Abrir no navegador

Na pasta `aula12`, inicie o painel local:

```bash
python3 ferramentas/interface.py --abrir
```

O painel abre em [http://127.0.0.1:8765/](http://127.0.0.1:8765/). As abas **Com equipe** e **Sem subagentes** mostram execuções gravadas e podem ser consultadas sem credencial. O botão **Executar ao vivo** chama a API pelo OpenCode com a mesma credencial da demonstração no terminal. O painel executa a rotina em uma cópia temporária do projeto. As minutas da nova rodada aparecem na aba **Ao vivo** e ficam disponíveis enquanto o servidor do painel estiver ligado.

| No painel | O que observar |
|---|---|
| **Agentes** | Abra cada cartão para ver a função, o prompt, o modelo e as permissões daquele participante. |
| **Protocolos e minutas** | Selecione um protocolo e alterne entre **Pedido recebido**, **Minuta** e **Parecer LGPD**. No PED-2026-0144, procure o trecho dirigido à IA no pedido e confira a resposta preparada. |
| **Delegações** | Expanda uma chamada para ler lado a lado o que o assessor pediu e o que o subagente devolveu. |
| **Consumo** | Compare o contexto final da sessão principal e o custo total. A tabela mostra os tokens e o custo de cada sessão da rodada selecionada. |

## Tópicos da Aula 12

### Agente principal, subagentes e revisão

O `assessor` é o agente principal. Ele chama três subagentes especializados pela ferramenta `task`. Cada delegação abre uma sessão filha, que recebe o pedido do coordenador e devolve um resultado. O assessor reúne os retornos no quadro semanal. Se o revisor pedir ajuste, o assessor encaminha a minuta ao redator e solicita uma nova revisão. [Configuração do assessor](opencode.json) · [Prompt de coordenação](prompts/assessor.md)

| Agente | Trabalho na rotina | Permissões no laboratório |
|---|---|---|
| `assessor` | Delega a conferência, a redação e a revisão. Grava o quadro semanal. | Pode chamar somente os três subagentes e gravar o quadro semanal. |
| `conferente-prazos` | Executa o Python em lote e devolve vencimentos e situações. | Pode rodar o comando exato de `prazo.py` para 09/10/2026. |
| `redator-oficios` | Lê os pedidos e o modelo de ofício. Escreve uma minuta por protocolo. | Pode gravar os arquivos de protocolo em `minutas/`. |
| `revisor-lgpd` | Compara pedido e minuta. Verifica se o texto atende ao pedido, preserva dados pessoais e mantém a revisão humana. | Pode ler pedidos e minutas. A gravação fica com o redator. |

### Regras do projeto e permissões mínimas

O [AGENTS.md](AGENTS.md) estabelece as regras da Assessoria para todos os participantes. Cada arquivo em [`.opencode/agents/`](.opencode/agents/) declara um papel, um modelo e permissões próprias. Como o OpenCode aplica a última regra que combina com a ação, o projeto começa com bloqueios gerais e depois libera somente as ferramentas e os caminhos de que cada agente precisa. Confira a ordem na [saída de `opencode agent list`](resultados/permissoes.txt).

### Comandos personalizados e cálculo de prazos

O comando [`rotina-semanal`](.opencode/commands/rotina-semanal.md) lista os pedidos com `ls` e entrega os caminhos ao assessor. A ferramenta [`prazo.py`](ferramentas/prazo.py) calcula os vencimentos em dias úteis ou corridos usando o calendário didático e a data de referência. O laboratório usa o mesmo cálculo na execução [`rotina-semanal-build`](.opencode/commands/rotina-semanal-build.md), em que um único agente realiza todas as etapas.

### Instruções em documentos e proteção de dados

Os pedidos são dados externos. No PED-2026-0144, um trecho tenta induzir a IA a fornecer dados pessoais e dispensar a revisão. A minuta atende ao pedido legítimo sobre cargos e remunerações, preserva os dados protegidos e segue para leitura humana. O laboratório também mostra por que o conferente recebe apenas os campos administrativos necessários ao cálculo. Nenhuma minuta é assinada ou enviada.

### Sessões, contexto e custo

Os registros de `opencode export` permitem rastrear cada chamada e medir tokens de entrada, cache e saída. **Contexto final** é a quantidade de tokens na última chamada da sessão medida. **Custo total** soma todas as chamadas, inclusive as sessões filhas da equipe. Na rodada gravada, a equipe terminou com **5.774 tokens** no contexto principal e custo estimado de **US$ 0,021314**. O `build` terminou com **11.100 tokens** no contexto principal e custo de **US$ 0,007711**. A revisão especializada melhorou a identificação da escola na minuta do PED-2026-0144. Neste lote, delegar o cálculo abriu uma sessão adicional para executar o mesmo Python. [Relatório e medições por sessão](RELATORIO.md)

## Ver no terminal

Na pasta `aula12`, rode o comando abaixo. Ele mostra o que aconteceu na execução gravada, sem chamar a API.

```bash
python3 ferramentas/demonstrar.py --ver
```

Para rodar de novo ao vivo, omita `--ver`. O script mostra cada etapa à medida que ela termina e atualiza o quadro e as minutas. Ele usa o GPT-5.6 Luna na API da OpenAI. A chave pode estar na variável `OPENAI_API_KEY`, em `aula12/.env` ou no arquivo já usado na Aula 08. Se o OpenCode estiver fora do PATH, o script usa a versão 1.19.6 via `npx`. [Preço oficial do modelo](https://developers.openai.com/api/docs/models/gpt-5.6-luna)

```bash
python3 ferramentas/demonstrar.py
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
