---
name: fechamento-mensal
description: Use quando a equipe pedir para fechar o mês, fazer o balanço mensal ou consolidar os protocolos que entraram em determinado mês.
---

# Fechar o mês de protocolo

1. Identifique o mês no formato AAAA-MM. Pergunte qual mês se não for possível inferi-lo.
2. Solicite `protocolo_estatisticas_do_mes` com o argumento `mes` para apurar entradas por tipo, conclusões, tempo médio e conclusões fora do prazo.
3. Se pedirem a situação das pendências ou o prompt MCP instruir a consultá-las, use `protocolo_listar_pendencias`. Identifique o total de abertos como posição atual que abrange todos os meses.
4. Se pedirem um arquivo, grave em `relatorios/relatorio-AAAA-MM.md`. Nos demais pedidos, entregue o fechamento na conversa.
