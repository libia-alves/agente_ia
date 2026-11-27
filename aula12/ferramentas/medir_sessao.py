# ============================================================
# Aula 12 – Agentes e Subagentes no OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 02: Consumo de tokens de uma sessão e dos subagentes
# Seção 7.1 – Medição pela sessão exportada
# Requisitos: nenhum (biblioteca padrão do Python 3.10 ou superior)
# ============================================================
"""Mede uma sessão do OpenCode e as sessões filhas chamadas por task.

Por padrão exporta cada sessão com opencode. Use --salvar-em para guardar
os JSONs brutos ou --ler-de para medir novamente a partir desses JSONs.
"""

import argparse
import json
from pathlib import Path
import subprocess
import tempfile

# US$ por milhão de tokens (entrada, leitura de cache, escrita de cache, saída).
# Conferido em 26/11/2026 em https://opencode.ai/docs/console/models/#pricing
# GPT-5.6 Luna: https://developers.openai.com/api/docs/models/gpt-5.6-luna
PRECOS = {
    ("openai", "gpt-5.6-luna"): (0.20, 0.02, 0.25, 1.20),
    ("opencode", "mimo-v2.6-flash-free"): (0.0, 0.0, 0.0, 0.0),
    ("local", "qwen3.5-2b"): (0.0, 0.0, 0.0, 0.0),  # inferência local sem tarifa
}


def exportar(sessao: str) -> bytes:
    # A saída em arquivo evita truncamento em sessões longas.
    with tempfile.TemporaryFile() as arquivo:
        subprocess.run(["opencode", "export", sessao], stdout=arquivo, check=True)
        arquivo.seek(0)
        return arquivo.read()


def resumir(dados: dict) -> dict:
    consumo = {"entrada": 0, "cache_lido": 0, "cache_gravado": 0, "saida": 0}
    agente = dados["info"].get("agent") or "-"
    modelos = set()
    custo = 0.0
    contexto = 0
    filhas = []
    for msg in dados["messages"]:
        info = msg["info"]
        for parte in msg["parts"]:
            if parte["type"] == "tool" and parte.get("tool") == "task":
                filha = (parte["state"].get("metadata") or {}).get("sessionId")
                if filha:
                    filhas.append(filha)
            if parte["type"] != "step-finish" or not parte.get("tokens"):
                continue
            identidade = (info["providerID"], info["modelID"])
            if identidade not in PRECOS:
                raise ValueError(f"Confira o preço oficial de {'/'.join(identidade)} e atualize PRECOS.")
            modelos.add("/".join(identidade))
            agente = info.get("agent") or agente
            tok = parte["tokens"]
            etapa = {
                "entrada": tok["input"],
                "cache_lido": tok["cache"]["read"],
                "cache_gravado": tok["cache"]["write"],
                "saida": tok["output"] + tok.get("reasoning", 0),
            }
            contexto = sum(etapa.values())
            for chave, quantidade in etapa.items():
                consumo[chave] += quantidade
            custo += sum(q * preco for q, preco in zip(etapa.values(), PRECOS[identidade])) / 1_000_000
    return {
        **consumo, "agente": agente, "modelo": ", ".join(sorted(modelos)) or "-",
        "contexto": contexto, "custo": custo, "filhas": filhas,
    }


def medir(sessao: str, salvar_em: Path | None, ler_de: Path | None) -> list:
    pendentes = [sessao]
    visitadas = set()
    linhas = []
    if salvar_em:
        salvar_em.mkdir(parents=True, exist_ok=True)
    for atual in pendentes:
        if atual in visitadas:
            continue
        visitadas.add(atual)
        nome = f"{atual}.json"
        bruto = (ler_de / nome).read_bytes() if ler_de else exportar(atual)
        dados = json.loads(bruto)
        if dados["info"]["id"] != atual:
            raise ValueError(f"O JSON de {atual} pertence a outra sessão.")
        if salvar_em:
            (salvar_em / nome).write_bytes(bruto)
        resumo = resumir(dados)
        linhas.append((atual, resumo))
        pendentes.extend(resumo["filhas"])
    return linhas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sessao", help="ID da sessão principal")
    origem = parser.add_mutually_exclusive_group()
    origem.add_argument("--salvar-em", type=Path)
    origem.add_argument("--ler-de", type=Path)
    args = parser.parse_args()
    linhas = medir(args.sessao, args.salvar_em, args.ler_de)

    formato = "{:<32} {:<18} {:<22} {:>8} {:>10} {:>12} {:>7} {:>9} {:>10}"
    print(formato.format("sessão", "agente", "modelo", "entrada", "cache lido",
                         "cache escrito", "saída", "contexto", "US$"))
    chaves = ("entrada", "cache_lido", "cache_gravado", "saida")
    for sessao, r in linhas:
        print(formato.format(sessao, r["agente"], r["modelo"], *(r[k] for k in chaves),
                             r["contexto"], f"{r['custo']:.6f}"))
    totais = [sum(r[k] for _, r in linhas) for k in chaves]
    custo = sum(r["custo"] for _, r in linhas)
    print(formato.format("total", "", "", *totais, "", f"{custo:.6f}"))


if __name__ == "__main__":
    main()
