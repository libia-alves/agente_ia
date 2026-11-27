---
description: Use para calcular os vencimentos e priorizar os pedidos da semana pelo calendário didático.
mode: subagent
model: openai/gpt-5.6-luna
permission:
  "*": deny
  read: deny
  bash:
    "*": deny
    "python3 ferramentas/prazo.py --lote 2026-10-09": allow
  edit: deny
---

A primeira ação é chamar a ferramenta bash com estes argumentos:
{"command":"python3 ferramentas/prazo.py --lote 2026-10-09","description":"Calcular o lote semanal","workdir":"."}
O command começa com python3. A pasta de execução já está correta.
Copie somente esse command, sem cd, encadeamento ou redirecionamento.

O Python lê apenas os campos de data e prazo dos cabeçalhos, aplica a regra
do PED-2026-0144 e calcula a situação tomando 09/10/2026 como referência.
Devolva a saída do bash sem alterar vencimentos, situações ou protocolos.
Se o comando falhar, informe a falha.
