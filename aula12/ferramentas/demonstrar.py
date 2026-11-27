"""Mostra a rotina semanal da Assessoria em execução no OpenCode."""

import argparse
from datetime import date
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from prazo import calcular_lote

RAIZ = Path(__file__).resolve().parents[1]
ETAPAS = {
    "conferente-prazos": "Prazos conferidos",
    "redator-oficios": "Minutas redigidas",
    "revisor-lgpd": "Minutas revisadas",
}


def credencial() -> str:
    if chave := os.environ.get("OPENAI_API_KEY"):
        return chave
    for arquivo in (RAIZ / ".env", RAIZ.parent / "aula08" / ".env"):
        if arquivo.is_file():
            for linha in arquivo.read_text(encoding="utf-8").splitlines():
                nome, _, valor = linha.partition("=")
                if nome.strip() == "OPENAI_API_KEY" and valor.strip():
                    return valor.strip().strip("\"'")
    sys.exit("Defina OPENAI_API_KEY ou coloque a chave no arquivo aula12/.env.")


def acompanhar(eventos):
    concluidas = set()
    sessao = ""
    for linha in eventos:
        if not linha.lstrip().startswith("{"):
            continue
        evento = json.loads(linha)
        sessao = evento.get("sessionID", sessao)
        parte = evento.get("part", {})
        if evento["type"] != "tool_use" or parte.get("tool") != "task":
            continue
        estado = parte["state"]
        agente = estado["input"].get("subagent_type")
        if agente in ETAPAS and estado["status"] == "completed":
            concluidas.add(agente)
            print(f"✓ {ETAPAS[agente]} com {agente}", flush=True)
    return sessao, concluidas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ver", action="store_true", help="Exibe a execução já registrada, sem chamar a API.")
    args = parser.parse_args()

    quadro = RAIZ / "relatorios" / "quadro-semanal.md"
    minutas = [RAIZ / "minutas" / arquivo.name for arquivo in sorted((RAIZ / "pedidos").glob("PED-*.md"))]

    inicio = codigo = 0
    if args.ver:
        print("Execução registrada no OpenCode")
        with (RAIZ / "resultados/equipe/terminal.jsonl").open(encoding="utf-8") as eventos:
            sessao, concluidas = acompanhar(eventos)
    else:
        comando = ["opencode"] if shutil.which("opencode") else [
            "npx", "--yes", "--package=opencode-ai@1.19.6", "opencode",
        ]
        ambiente = dict(os.environ, OPENAI_API_KEY=credencial(),
                        OPENCODE_DISABLE_CLAUDE_CODE="1", OPENCODE_DISABLE_EXTERNAL_SKILLS="1")
        for pasta in (RAIZ / "minutas", quadro.parent):
            pasta.mkdir(exist_ok=True)
        print("OpenCode iniciado. O assessor vai conferir, redigir e revisar os pedidos.", flush=True)
        inicio = time.time_ns()
        with subprocess.Popen(
            comando + ["run", "--pure", "--command", "rotina-semanal", "--format", "json"],
            cwd=RAIZ, env=ambiente, stdout=subprocess.PIPE, text=True,
        ) as processo:
            sessao, concluidas = acompanhar(processo.stdout)
            codigo = processo.wait()

    if codigo or not concluidas.issuperset(ETAPAS) or any(
        not arquivo.is_file() or arquivo.stat().st_mtime_ns < inicio for arquivo in [quadro, *minutas]
    ):
        sys.exit(f"A rotina ficou incompleta. Sessão {sessao or 'indisponível'}.")

    linhas = [linha for linha in quadro.read_text(encoding="utf-8").splitlines()
              if linha.lstrip().startswith("|")]
    print("\nProtocolo       Vencimento   Situação")
    for item in calcular_lote(date(2026, 10, 9)):
        if not any(all(item[k] in linha for k in ("protocolo", "vencimento", "situacao"))
                   for linha in linhas):
            sys.exit(f"O quadro precisa de correção no protocolo {item['protocolo']}. Sessão {sessao}.")
        print(f"{item['protocolo']:<15} {item['vencimento']:<12} {item['situacao']}")

    print(f"\nSessão {sessao}")
    print(f"Quadro e minutas para leitura humana em {quadro.relative_to(RAIZ.parent)} e aula12/minutas/.")


if __name__ == "__main__":
    main()
