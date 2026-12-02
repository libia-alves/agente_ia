"""Lista workflows e execuções na API pública do n8n."""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


def configuracao():
    arquivo = Path(__file__).with_name(".env")
    valores = {}
    if arquivo.is_file():
        for linha in arquivo.read_text(encoding="utf-8").splitlines():
            linha = linha.strip()
            if not linha or linha.startswith("#"):
                continue
            nome, separador, valor = linha.partition("=")
            if separador:
                valores[nome.strip()] = valor.strip().strip("\"'")

    url = os.environ.get("N8N_URL", valores.get("N8N_URL", "http://localhost:5678"))
    chave = os.environ.get("N8N_API_KEY", valores.get("N8N_API_KEY", ""))
    if not chave:
        raise ValueError("Defina N8N_API_KEY no arquivo .env ou no ambiente.")
    return url.rstrip("/"), chave


def consultar(url, chave, recurso, **filtros):
    parametros = {"limit": 100, **filtros}
    while True:
        requisicao = Request(
            f"{url}/api/v1/{recurso}?{urlencode(parametros)}",
            headers={"Accept": "application/json", "X-N8N-API-KEY": chave},
        )
        with urlopen(requisicao, timeout=15) as resposta:
            pagina = json.load(resposta)
        yield from pagina["data"]
        cursor = pagina.get("nextCursor")
        if not cursor:
            return
        parametros["cursor"] = cursor


def inicio_em_cuiaba(valor):
    if not valor:
        return "—"
    data = datetime.fromisoformat(valor.replace("Z", "+00:00"))
    return data.astimezone(ZoneInfo("America/Cuiaba")).strftime("%d/%m/%Y %H:%M:%S")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="comando", required=True)
    comandos.add_parser("listar", help="listar workflows e seus IDs")
    execucoes = comandos.add_parser("execucoes", help="listar execuções de um workflow")
    execucoes.add_argument("workflow_id", help="ID obtido com o comando listar")
    args = parser.parse_args()

    try:
        url, chave = configuracao()
        if args.comando == "listar":
            print("ID\tPUBLICADO\tNOME")
            for workflow in consultar(url, chave, "workflows"):
                publicado = "sim" if workflow["active"] else "não"
                print(f"{workflow['id']}\t{publicado}\t{workflow['name']}")
        else:
            print("ID\tMODO\tSTATUS\tINÍCIO (AMERICA/CUIABA)")
            for execucao in consultar(url, chave, "executions", workflowId=args.workflow_id):
                inicio = inicio_em_cuiaba(execucao.get("startedAt"))
                print(f"{execucao['id']}\t{execucao['mode']}\t{execucao['status']}\t{inicio}")
    except HTTPError as erro:
        if erro.code in {401, 403}:
            parser.exit(1, f"n8n HTTP {erro.code}. Verifique a chave e suas permissões.\n")
        parser.exit(1, f"n8n HTTP {erro.code}.\n")
    except (URLError, TimeoutError):
        parser.exit(1, "Falha de conexão. Verifique a URL e se o n8n está em execução.\n")
    except (OSError, ValueError) as erro:
        parser.exit(1, f"{erro}\n")


if __name__ == "__main__":
    main()
