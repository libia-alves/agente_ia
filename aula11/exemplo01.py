# ============================================================
# Aula 11 – Skills e MCP no OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Teste programático do servidor MCP, sem agente e sem modelo
# Seção 5.4 – Teste do servidor
# Requisitos: pip install "mcp[cli]"
# ============================================================
"""Conecta-se ao servidor_protocolo.py como um host faria: inicia o
servidor como subprocesso, conversa com ele por stdio, lista as três
primitivas e chama as ferramentas. Nenhum modelo de linguagem participa,
e por isso o teste é gratuito e repetível."""

import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVIDOR = StdioServerParameters(
    command=sys.executable,                      # o mesmo Python deste ambiente
    args=[str(Path(__file__).with_name("servidor_protocolo.py"))],
)


def texto(resultado) -> str:
    return "\n".join(c.text for c in resultado.content if c.type == "text")


async def main() -> None:
    async with Client(SERVIDOR) as cliente:
        print("== Ferramentas (tools/list)")
        for f in (await cliente.list_tools()).tools:
            parametros = ", ".join(f.input_schema.get("properties", {}))
            print(f"  {f.name}({parametros})")
            print(f"      {' '.join(f.description.split())[:72]}...")

        print("\n== Recursos (resources/list)")
        for r in (await cliente.list_resources()).resources:
            print(f"  {r.uri}  ->  {r.description}")

        print("\n== Prompts (prompts/list)")
        for p in (await cliente.list_prompts()).prompts:
            print(f"  {p.name}({', '.join(a.name for a in p.arguments or [])})")

        print("\n== tools/call consultar_protocolo")
        consulta = await cliente.call_tool("consultar_protocolo", {"numero": "PROT-2026-0381"})
        assert not consulta.is_error and "05/10/2026" in texto(consulta)
        print(texto(consulta))

        print("\n== tools/call calcular_prazo")
        calculo = await cliente.call_tool(
            "calcular_prazo", {"tipo": "acesso_informacao", "data_entrada": "2026-10-08"}
        )
        assert not calculo.is_error and "29/10/2026" in texto(calculo)
        print(texto(calculo))

        print("\n== tools/call listar_pendencias")
        print(texto(await cliente.call_tool("listar_pendencias", {"dias": 5})))

        print("\n== tools/call com número inexistente")
        erro = await cliente.call_tool("consultar_protocolo", {"numero": "PROT-2026-9999"})
        assert erro.is_error and "não encontrado" in texto(erro)
        print(f"  is_error={erro.is_error}  ->  {texto(erro)}")

        suspenso = await cliente.call_tool("consultar_protocolo", {"numero": "PROT-2026-0415"})
        assert not suspenso.is_error and "prazo       : suspenso" in texto(suspenso)

        mes = await cliente.call_tool("estatisticas_do_mes", {"mes": "2026-09"})
        assert not mes.is_error and "entradas: 10" in texto(mes)


if __name__ == "__main__":
    asyncio.run(main())
