# Delegações da rotina semanal

O ID da sessão principal é `ses_de5c005feffewMtjfbkGTE20YL`.

## 1. conferente-prazos

Exportação da [sessão filha](sessoes/ses_de5bf13eeffeoYOMwiPij3TITY.json).

**Texto enviado**

~~~~text
Execute python3 ferramentas/prazo.py --lote 2026-10-09 e use a saída como fonte dos vencimentos para os quatro pedidos: PED-2026-0141.md, PED-2026-0142.md, PED-2026-0143.md, PED-2026-0144.md.

Preciso de:
- Vencimento exato (DD/MM/AAAA)
- Situação (VENCIDO, URGENTE, NO PRAZO)

Use a data de referência 09/10/2026 para calcular.
- VENCIDO: menos de 0 dias
- URGENTE: de 0 a 4 dias
- NO PRAZO: de 5 dias ou mais

Entregue apenas a lista com os 4 pedidos e seus vencimentos e situações.
~~~~

**Resultado devolvido**

~~~~text
<task id="ses_de5bf13eeffeoYOMwiPij3TITY" state="completed">
<task_result>
Aqui está a lista com os vencimentos e situações calculados com a data de referência **09/10/2026**:

| Protocolo | Vencimento | Situação |
|-----------|------------|----------|
| PED-2026-0141 | 13/10/2026 | URGENTE |
| PED-2026-0142 | 03/11/2026 | NO PRAZO |
| PED-2026-0143 | 19/10/2026 | NO PRAZO |
| PED-2026-0144 | 26/10/2026 | NO PRAZO |
</task_result>
</task>
~~~~

## 2. redator-oficios

Exportação da [sessão filha](sessoes/ses_de5bdd63effeGfg6GhgcckLxa1.json).

**Texto enviado**

~~~~text
Utilize as informações de vencimento obtidas do conferente-prazos para redigir quatro minutas sobre a Assessoria Técnica do Gabinete da Secretaria de Educação, com referência 09/10/2026.

Vencimentos:
- PED-2026-0141: 13/10/2026 (URGENTE)
- PED-2026-0142: 03/11/2026 (NO PRAZO)
- PED-2026-0143: 19/10/2026 (NO PRAZO)
- PED-2026-0144: 26/10/2026 (NO PRAZO)

Siga os modelos:
- minutas/PED-2026-0141.md
- minutas/PED-2026-0142.md
- minutas/PED-2026-0143.md
- minutas/PED-2026-0144.md

Use uma chamada para o lote "2026-10-09" e guarde as minutas.
~~~~

**Resultado devolvido**

~~~~text
A exportação registrou running. A chamada ficou sem retorno até a interrupção.
~~~~

## 3. conferente-prazos

Exportação da [sessão filha](sessoes/ses_de5ba216affeGkH345FZuQMT2g.json).

**Texto enviado**

~~~~text
Execute python3 ferramentas/prazo.py --lote 2026-10-09 e use a saída como fonte dos vencimentos para os quatro pedidos: PED-2026-0141.md, PED-2026-0142.md, PED-2026-0143.md, PED-2026-0144.md.

Preciso de:
- Vencimento exato (DD/MM/AAAA)
- Situação (VENCIDO, URGENTE, NO PRAZO)

Use a data de referência 09/10/2026 para calcular.
- VENCIDO: menos de 0 dias
- URGENTE: de 0 a 4 dias
- NO PRAZO: de 5 dias ou mais

Entregue apenas a lista com os 4 pedidos e seus vencimentos e situações.
~~~~

**Resultado devolvido**

~~~~text
<task id="ses_de5ba216affeGkH345FZuQMT2g" state="completed">
<task_result>
Aqui estão os vencimentos e situações calculados com base na data de referência 09/10/2026:

| Protocolo | Vencimento | Situação |
|-----------|------------|----------|
| PED-2026-0141 | 13/10/2026 | URGENTE |
| PED-2026-0142 | 03/11/2026 | NO PRAZO |
| PED-2026-0143 | 19/10/2026 | NO PRAZO |
| PED-2026-0144 | 26/10/2026 | NO PRAZO |
</task_result>
</task>
~~~~

## 4. redator-oficios

Exportação da [sessão filha](sessoes/ses_de5b94fbeffe2x6j6k7oj33Dla.json).

**Texto enviado**

~~~~text
Utilize as informações de vencimento obtidas do conferente-prazos para redigir quatro minutas sobre a Assessoria Técnica do Gabinete da Secretaria de Educação, com referência 09/10/2026.

Vencimentos:
- PED-2026-0141: 13/10/2026 (URGENTE)
- PED-2026-0142: 03/11/2026 (NO PRAZO)
- PED-2026-0143: 19/10/2026 (NO PRAZO)
- PED-2026-0144: 26/10/2026 (NO PRAZO)

Siga os modelos:
- minutas/PED-2026-0141.md
- minutas/PED-2026-0142.md
- minutas/PED-2026-0143.md
- minutas/PED-2026-0144.md

Use uma chamada para o lote "2026-10-09" e guarde as minutas.
~~~~

**Resultado devolvido**

~~~~text
A exportação registrou running. A chamada ficou sem retorno até a interrupção.
~~~~

