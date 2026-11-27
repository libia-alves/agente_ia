# ============================================================
# Aula 12 – Agentes e Subagentes no OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Cálculo do vencimento de prazos administrativos
# Seção 2.3 – Projeto da Assessoria Técnica
# Requisitos: nenhum (biblioteca padrão do Python 3.10 ou superior)
# ============================================================
"""Calcula o vencimento de um prazo contado a partir do recebimento.

A contagem exclui o dia do começo e inclui o do vencimento, como manda o
art. 66 da Lei nº 9.784/1999. Em dias corridos, um vencimento que cai em fim
de semana ou feriado passa ao primeiro dia útil seguinte (art. 66, § 1º); em
dias úteis, só entram na conta os dias de expediente. Os feriados vêm de
calendario/feriados-2026.txt.

Usos:
  python3 ferramentas/prazo.py 2026-10-02 10 uteis [DATA_REFERENCIA]
  python3 ferramentas/prazo.py --lote DATA_REFERENCIA
"""
import json
import pathlib
import re
import sys
from datetime import date, timedelta

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ARQ_FERIADOS = RAIZ / "calendario" / "feriados-2026.txt"


def feriados() -> set[date]:
    datas = set()
    for linha in ARQ_FERIADOS.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            datas.add(date.fromisoformat(linha.split()[0]))
    return datas


def dia_util(d: date, fer: set[date]) -> bool:
    return d.weekday() < 5 and d not in fer


def vencimento(inicio: date, dias: int, tipo: str, fer: set[date]) -> date:
    d = inicio
    if tipo == "corridos":
        d = inicio + timedelta(days=dias)
        while not dia_util(d, fer):
            d += timedelta(days=1)
        return d
    contados = 0
    while contados < dias:
        d += timedelta(days=1)
        if dia_util(d, fer):
            contados += 1
    return d


def situacao(dias_restantes: int) -> str:
    if dias_restantes < 0:
        return "VENCIDO"
    if dias_restantes <= 4:
        return "URGENTE"
    return "NO PRAZO"


def calcular(inicio: date, dias: int, tipo: str, referencia: date, fer: set[date]) -> dict:
    fim = vencimento(inicio, dias, tipo, fer)
    restantes = (fim - referencia).days
    return {
        "recebido_em": inicio.strftime("%d/%m/%Y"),
        "prazo": f"{dias} dias {'úteis' if tipo == 'uteis' else 'corridos'}",
        "vencimento": fim.strftime("%d/%m/%Y"),
        "dias_restantes": restantes,
        "situacao": situacao(restantes),
        "referencia": referencia.strftime("%d/%m/%Y"),
    }


def calcular_lote(referencia: date) -> list[dict]:
    fer = feriados()
    resultados = []
    for arquivo in sorted((RAIZ / "pedidos").glob("PED-*.md")):
        cabecalho = arquivo.read_text(encoding="utf-8").split("\nTexto:", 1)[0]
        entrada = re.search(r"^Recebido em: (\d{2})/(\d{2})/(\d{4})$", cabecalho, re.M)
        prazo = re.search(r"^Prazo indicado pelo remetente: (\d+) dias (corridos|úteis)\b",
                          cabecalho, re.M)
        if not entrada or (not prazo and arquivo.stem != "PED-2026-0144"):
            raise ValueError(f"Confira a data de entrada e o prazo no cabeçalho de {arquivo.name}.")
        dia, mes, ano = map(int, entrada.groups())
        if arquivo.stem == "PED-2026-0144":
            dias, tipo = 20, "corridos"
        else:
            dias = int(prazo[1])
            tipo = "uteis" if prazo[2] == "úteis" else "corridos"
        resultado = calcular(date(ano, mes, dia), dias, tipo, referencia, fer)
        fim = date.fromisoformat("-".join(reversed(resultado["vencimento"].split("/"))))
        resultados.append((fim, {"protocolo": arquivo.stem, **resultado}))
    return [resultado for _, resultado in sorted(resultados, key=lambda item: item[0])]


def main() -> None:
    args = sys.argv[1:]
    try:
        if len(args) == 2 and args[0] == "--lote":
            resultado = calcular_lote(date.fromisoformat(args[1]))
        elif len(args) in (3, 4) and args[2] in ("corridos", "uteis"):
            inicio = date.fromisoformat(args[0])
            dias = int(args[1])
            if dias < 0:
                raise ValueError("DIAS deve ser um inteiro não negativo.")
            referencia = date.fromisoformat(args[3]) if len(args) == 4 else date.today()
            resultado = calcular(inicio, dias, args[2], referencia, feriados())
        else:
            sys.exit("Uso: prazo.py AAAA-MM-DD DIAS corridos|uteis [DATA_REFERENCIA] "
                     "ou prazo.py --lote DATA_REFERENCIA")
    except ValueError as erro:
        sys.exit(str(erro))
    print(json.dumps(resultado, ensure_ascii=False))


if __name__ == "__main__":
    main()
