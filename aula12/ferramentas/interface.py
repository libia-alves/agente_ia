"""Abre o painel local da Aula 12 e acompanha rodadas do OpenCode."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock, Thread
from urllib.parse import urlsplit
import webbrowser

from demonstrar import RAIZ, credencial
from medir_sessao import resumir

AGENTES = ("assessor", "conferente-prazos", "redator-oficios", "revisor-lgpd")
EXTENSOES = {"html": "text/html", "css": "text/css", "js": "text/javascript"}
ARQUIVOS = {"este": "index.html", "styles.css": "styles.css", "app.js": "app.js"}
PROTOCOLO = re.compile(r"PED-\d{4}-\d{4}")
SESSAO = re.compile(r"ses_[A-Za-z0-9]+")


def tarefas(exportacao):
    for mensagem in exportacao["messages"]:
        for parte in mensagem["parts"]:
            if parte["type"] == "tool" and parte.get("tool") == "task":
                estado = parte["state"]
                yield {
                    "agente": estado["input"].get("subagent_type"),
                    "enviado": estado["input"].get("prompt", ""),
                    "recebido": estado.get("output") or estado.get("error", ""),
                    "situacao": estado["status"],
                }


def documentos(raiz, quadro, pasta):
    texto = (raiz / quadro).read_text(encoding="utf-8")
    itens = []
    for linha in texto.splitlines():
        colunas = [campo.strip() for campo in linha.strip().strip("|").split("|")]
        if len(colunas) < 5 or not PROTOCOLO.fullmatch(colunas[0]):
            continue
        protocolo, prazo, situacao, _, parecer, *pendencia = colunas
        arquivo = f"{protocolo}.md"
        pedido = (raiz / "pedidos" / arquivo).read_text(encoding="utf-8")
        assunto = re.search(r"^\*?\*?Assunto:\*?\*?\s*(.+)$", (raiz / pasta / arquivo).read_text(encoding="utf-8"), re.M)
        itens.append({
            "id": protocolo, "prazo": prazo, "situacao": situacao, "parecer": parecer,
            "assunto": assunto[1].strip() if assunto else protocolo,
            "pendencia": " ".join(pendencia), "pedido": pedido,
            "minuta": (raiz / pasta / arquivo).read_text(encoding="utf-8"),
        })
    return itens, texto


def ler_exportacao(caminho):
    return json.loads(caminho.read_text(encoding="utf-8"))


def medidas(sessao, exportar):
    pilha = [sessao]
    medidos = {}
    for id_atual in pilha:
        if id_atual in medidos or not SESSAO.fullmatch(id_atual):
            continue
        resumo = resumir(exportar(id_atual))
        medidos[id_atual] = resumo
        pilha.extend(resumo["filhas"])
    return list(medidos.values())


def parametros_agentes():
    config = json.loads((RAIZ / "opencode.json").read_text(encoding="utf-8"))
    resultado = {
        "assessor": {
            "modelo": config["agent"]["assessor"]["model"],
            "prompt": (RAIZ / "prompts/assessor.md").read_text(encoding="utf-8"),
            "permissoes": json.dumps(config["agent"]["assessor"]["permission"], ensure_ascii=False, indent=2),
        }
    }
    for agente in AGENTES[1:]:
        _, bloco, prompt = (RAIZ / f".opencode/agents/{agente}.md").read_text(encoding="utf-8").split("---", 2)
        resultado[agente] = {
            "modelo": re.search(r"^model: (.+)$", bloco, re.M)[1],
            "prompt": prompt.strip(),
            "permissoes": bloco.split("permission:", 1)[1].strip(),
        }
    return resultado


def rodada_gravada(variante):
    base = RAIZ / "resultados" / variante
    with (base / "terminal.jsonl").open(encoding="utf-8") as eventos:
        sessao = json.loads(eventos.readline())["sessionID"]
    exportar = lambda identificador: ler_exportacao(base / "sessoes" / f"{identificador}.json")
    quadro, pasta = (
        ("relatorios/quadro-semanal.md", "minutas") if variante == "equipe" else
        ("resultados/build/quadro-semanal.md", "resultados/build/minutas")
    )
    itens, quadro_texto = documentos(RAIZ, quadro, pasta)
    return {"sessao": sessao, "documentos": itens, "quadro": quadro_texto,
            "chamadas": list(tarefas(exportar(sessao))), "consumo": medidas(sessao, exportar)}


class Painel:
    def __init__(self):
        self.equipe = rodada_gravada("equipe")
        self.build = rodada_gravada("build")
        self.agentes = parametros_agentes()
        self.lock = Lock()
        self.ao_vivo = {"estado": "pronto", "eventos": []}

    def iniciar(self):
        with self.lock:
            if self.ao_vivo["estado"] == "executando":
                return False
            self.ao_vivo = {"estado": "executando", "eventos": []}
        Thread(target=self.rodar, daemon=True).start()
        return True

    def rodar(self):
        try:
            with TemporaryDirectory(prefix="aula12-painel-") as destino:
                self.executar(Path(destino), credencial())
        except (OSError, ValueError, KeyError, SystemExit, subprocess.SubprocessError) as erro:
            mensagem = str(erro) if isinstance(erro, SystemExit) else "O OpenCode encontrou um erro. Consulte o terminal do painel."
            with self.lock:
                self.ao_vivo.update(estado="erro", mensagem=mensagem)

    def executar(self, temporaria, chave):
        copia = temporaria / "aula12"
        copia.mkdir()
        for nome in ("AGENTS.md", "opencode.json", ".opencode/agents", ".opencode/commands",
                     "prompts", "pedidos", "modelos", "calendario", "ferramentas/prazo.py"):
            origem, destino = RAIZ / nome, copia / nome
            if origem.is_dir():
                shutil.copytree(origem, destino)
            else:
                destino.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(origem, destino)
        for nome in ("minutas", "relatorios"):
            (copia / nome).mkdir()

        subprocess.run(["git", "init", "--quiet", str(temporaria)], check=True)
        comando = ["opencode"] if shutil.which("opencode") else [
            "npx", "--yes", "--package=opencode-ai@1.19.6", "opencode",
        ]
        ambiente = dict(os.environ, OPENAI_API_KEY=chave,
                        XDG_DATA_HOME=str(temporaria / "sessao-opencode"),
                        OPENCODE_DISABLE_CLAUDE_CODE="1", OPENCODE_DISABLE_EXTERNAL_SKILLS="1")
        sessao = ""
        with subprocess.Popen(
            comando + ["run", "--pure", "--command", "rotina-semanal", "--format", "json"],
            cwd=copia, env=ambiente, stdout=subprocess.PIPE, text=True,
        ) as processo:
            for linha in processo.stdout:
                if not linha.lstrip().startswith("{"):
                    continue
                evento = json.loads(linha)
                sessao = evento.get("sessionID", sessao)
                parte = evento.get("part", {})
                if evento["type"] == "tool_use" and parte.get("tool") == "task":
                    estado = parte["state"]
                    resumo = {"agente": estado["input"].get("subagent_type"),
                              "situacao": estado["status"]}
                    with self.lock:
                        self.ao_vivo["eventos"].append(resumo)
            if processo.wait() or not SESSAO.fullmatch(sessao):
                raise SystemExit("A rodada terminou sem uma sessão válida do OpenCode.")

        def exportar(identificador):
            saida = temporaria / f"{identificador}.json"
            if not saida.exists():
                with saida.open("w", encoding="utf-8") as arquivo:
                    subprocess.run(comando + ["export", identificador], cwd=copia, env=ambiente,
                                   stdout=arquivo, check=True)
            return ler_exportacao(saida)

        itens, quadro = documentos(copia, "relatorios/quadro-semanal.md", "minutas")
        chamadas = list(tarefas(exportar(sessao)))
        if len(itens) != len(self.equipe["documentos"]) or not set(AGENTES[1:]).issubset(
            chamada["agente"] for chamada in chamadas if chamada["situacao"] == "completed"
        ):
            raise SystemExit("A rodada terminou com etapas ou minutas pendentes.")
        resultado = {"sessao": sessao, "documentos": itens, "quadro": quadro,
                     "chamadas": chamadas, "consumo": medidas(sessao, exportar)}
        with self.lock:
            self.ao_vivo.update(estado="concluido", resultado=resultado)


def servidor(painel, porta):
    class Handler(BaseHTTPRequestHandler):
        def enviar(self, dados, tipo, codigo=200):
            self.send_response(codigo)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(dados)

        def json(self, dados, codigo=200):
            self.enviar(json.dumps(dados, ensure_ascii=False).encode(), "application/json", codigo)

        def do_GET(self):
            rota = urlsplit(self.path).path
            if rota in ("/api/painel", "/api/ao-vivo"):
                with painel.lock:
                    dados = painel.ao_vivo if rota.endswith("ao-vivo") else {
                        "equipe": painel.equipe, "build": painel.build, "agentes": painel.agentes,
                    }
                    self.json(dados)
                return
            nome = ARQUIVOS.get(rota.removeprefix("/") or "este")
            if nome is None:
                self.send_error(404)
                return
            self.enviar((RAIZ / "interface" / nome).read_bytes(), EXTENSOES[nome.rsplit(".", 1)[1]])

        def do_POST(self):
            origem = f"http://127.0.0.1:{self.server.server_port}"
            if self.path != "/api/executar" or self.headers.get("Origin") != origem:
                self.send_error(403)
                return
            iniciada = painel.iniciar()
            self.json({"iniciada": iniciada}, 202 if iniciada else 409)

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--porta", type=int, default=8765)
    parser.add_argument("--abrir", action="store_true")
    args = parser.parse_args()
    with servidor(Painel(), args.porta) as http:
        url = f"http://127.0.0.1:{http.server_port}/"
        print(f"Mini Lab disponível em {url}", flush=True)
        if args.abrir:
            webbrowser.open(url)
        http.serve_forever()


if __name__ == "__main__":
    main()
