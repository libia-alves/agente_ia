---
description: Executa a conferência, a redação e a revisão semanal com a equipe da Assessoria.
agent: assessor
subtask: false
---

Coordene a rotina semanal da Assessoria com referência em 09/10/2026.
Comece chamando task com subagent_type "conferente-prazos". Peça a ele
que execute exatamente: python3 ferramentas/prazo.py --lote 2026-10-09.
Use a saída desse comando como fonte dos vencimentos. Processe
os quatro arquivos listados abaixo. Depois use "redator-oficios" e
"revisor-lgpd" em chamadas task distintas, conforme seu prompt.

!`ls -1 pedidos/PED-*.md`
