# Aula 13 — Ambiente local de protocolo com OpenCode e MCP

O material desta pasta retoma o servidor de protocolo do exercício de MCP. Os arquivos originais ainda mencionam a Aula 11 no cabeçalho. Aqui, o `opencode.json` usa um ambiente virtual Linux dentro da pasta e conecta dois MCPs locais. O servidor `protocolo` disponibiliza consultas, prazos, pendências e estatísticas de dados fictícios. O MCP `documentos` permite consultar os ofícios de exemplo.

## Reproduzir o ambiente

1. Instale Python 3.12, Node.js com `npx` e OpenCode. Na raiz do repositório, execute:

   ```bash
   cd aula13
   python3.12 -m venv .venv
   .venv/bin/python -m pip install -r requirements.txt
   .venv/bin/python exemplo01.py
   ```

2. Confira as ferramentas, os recursos e os prompts exibidos. O teste consulta `PROT-2026-0381` e demonstra o erro esperado para um número inexistente. Ele usa stdio e roda localmente, sem modelo.
3. Configure o OpenCode com sua credencial privada e escolha um modelo ao qual a conta tenha acesso. O arquivo `opencode.json` usa `openai/gpt-5.6-luna`.
4. Em `aula13`, execute `opencode mcp list` e confira se `protocolo` e `documentos` estão conectados. Execute `opencode` e teste pedidos como “consulte o protocolo PROT-2026-0381” ou “liste as pendências dos próximos cinco dias”.
5. Revise a origem dos dados e o destino das minutas. Use os arquivos fictícios de `dados/` e `documentos/`, preservando as regras de [AGENTS.md](AGENTS.md).

O servidor também oferece Streamable HTTP. Rode `.venv/bin/python servidor_protocolo.py --http` para servir em `127.0.0.1:8765`. A configuração de exemplo do cliente para esse transporte está na [Aula 11](../aula11/opencode.http.json).

O exercício local separado de automação de fornecedores está no [Mini LAB de cadastro com n8n](../minilab_n8n/README.md).
