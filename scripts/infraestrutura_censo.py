"""Lista as colunas de infraestrutura do Censo Escolar e a cobertura delas no Rio.

Lê o dicionário de dados e a Tabela de Escola dos microdados do Censo, e grava
data/infraestrutura-censo-<ano>.txt com, para cada item, a % de escolas do Rio
em atividade que têm o item, separando públicas e privadas.

Uso (na raiz do projeto):
    py scripts/infraestrutura_censo.py
    py scripts/infraestrutura_censo.py --ano 2026

Precisa de: openpyxl. Os microdados devem estar em
data/raw/microdados_censo_escolar_<ano>/ (ver docs/dados.md).
"""

import argparse
import collections
import csv
import datetime
import re
import sys
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parent.parent
MUNICIPIO_RIO = "3304557"
EM_ATIVIDADE = "1"  # TP_SITUACAO_FUNCIONAMENTO
REDE = {"1": "pub", "2": "pub", "3": "pub", "4": "priv"}  # TP_DEPENDENCIA
VALOR_EXTREMO = "88888"  # marcado pelo INEP nas quantidades de profissionais

# O dicionário não separa as variáveis por assunto. A infraestrutura fica em dois
# trechos da Tabela de Escola: de PRIMEIRA_1 até antes de FIM_1, e de PRIMEIRA_2
# até ULTIMA_2. No meio está a organização do ensino (série, ciclos, módulos).
PRIMEIRA_1, FIM_1 = "IN_LOCAL_FUNC_PREDIO_ESCOLAR", "IN_SERIE_ANO"
PRIMEIRA_2, ULTIMA_2 = "IN_MATERIAL_PED_MULTIMIDIA", "IN_MATERIAL_PED_PROFISSIONAL"

# Grupos feitos por nós, pelo nome da coluna. A ordem importa: vale o primeiro que casar.
GRUPOS = [
    ("Local de funcionamento do prédio", r"LOCAL_FUNC|OCUPACAO|PREDIO_COMP"),
    ("Água, energia, esgoto e lixo", r"_AGUA_|ENERGIA|ESGOTO|LIXO"),
    ("Acessibilidade", r"ACESSIBILIDADE|_PNE|ACESSIVEIS"),
    ("Salas (quantidade e climatização)", r"^QT_SALAS"),
    ("Equipamentos, computadores e internet", r"EQUIP|COMP|DESKTOP|TABLET|INTERNET|REDE_LOCAL|BANDA"),
    ("Profissionais da escola (fora os professores)", r"PROF_"),
    ("Alimentação", r"^IN_ALIMENTACAO$"),
    ("Material pedagógico", r"MATERIAL_PED"),
    ("Dependências (espaços da escola)", r"."),
]


def grupo_da(coluna):
    for nome, padrao in GRUPOS:
        if re.search(padrao, coluna):
            return nome


def ler_dicionario(pasta, ano):
    """Devolve [(coluna, descrição)] das variáveis de infraestrutura coletadas no ano,
    e o conjunto das colunas em que o valor 9 quer dizer "Não informado"."""
    arquivo = next((pasta / "Anexos").glob("ANEXO I -*/*.xlsx"))
    aba = openpyxl.load_workbook(arquivo, read_only=True)["Tabela_de_Escola"]
    linhas = aba.iter_rows(values_only=True)

    # A linha 8 tem os anos da coleta com 2 dígitos ("07" ... "25").
    for numero, linha in enumerate(linhas, 1):
        if numero == 8:
            col_ano = [str(x).strip() if x is not None else "" for x in linha].index(str(ano)[-2:])
            break

    variaveis, nao_informado, dentro = [], set(), False
    for linha in linhas:
        nome = str(linha[1] or "").strip()
        if nome in (PRIMEIRA_1, PRIMEIRA_2):
            dentro = True
        elif nome == FIM_1:
            dentro = False
        coletada = str(linha[col_ano]).strip().lower() == "s"
        if dentro and nome and coletada:
            variaveis.append((nome, " ".join(str(linha[2]).split())))
            if "9 - Não informado" in " ".join(str(linha[5] or "").split()):
                nao_informado.add(nome)
        if nome == ULTIMA_2:
            break
    return variaveis, nao_informado


def contar_no_rio(pasta, ano, colunas, nao_informado):
    """Conta, por rede, quantas escolas do Rio em atividade responderam e quantas têm cada item."""
    total, tem, responderam = collections.Counter(), collections.Counter(), collections.Counter()
    tabela = pasta / "dados" / f"Tabela_Escola_{ano}_V2.csv"
    with open(tabela, encoding="latin1", newline="") as f:
        leitor = csv.DictReader(f, delimiter=";")
        faltando = [c for c in colunas if c not in leitor.fieldnames]
        if faltando:
            sys.exit(f"Colunas do dicionário que não estão no CSV: {faltando}")
        for escola in leitor:
            if escola["CO_MUNICIPIO"] != MUNICIPIO_RIO or escola["TP_SITUACAO_FUNCIONAMENTO"] != EM_ATIVIDADE:
                continue
            rede = REDE[escola["TP_DEPENDENCIA"]]
            total[rede] += 1
            for c in colunas:
                valor = escola[c].strip()
                if valor in ("", VALOR_EXTREMO) or (valor == "9" and c in nao_informado):
                    continue
                responderam[(c, rede)] += 1
                if float(valor) > 0:
                    tem[(c, rede)] += 1
    return total, tem, responderam


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ano", type=int, default=2025, help="edição do Censo (padrão: 2025)")
    ano = parser.parse_args().ano

    pasta = RAIZ / "data" / "raw" / f"microdados_censo_escolar_{ano}"
    variaveis, nao_informado = ler_dicionario(pasta, ano)
    colunas = [c for c, _ in variaveis]
    total, tem, responderam = contar_no_rio(pasta, ano, colunas, nao_informado)

    def pct(c, rede):
        n = responderam[(c, rede)]
        return 100 * tem[(c, rede)] / n if n else None

    def fmt(x):
        return "  — " if x is None else f"{x:3.0f}%"

    saida = []
    w = saida.append
    w(f"INFRAESTRUTURA NO CENSO ESCOLAR {ano} (Tabela de Escola)")
    w(f"Gerado por scripts/infraestrutura_censo.py em {datetime.date.today()}, "
      f"a partir do dicionário de dados e de Tabela_Escola_{ano}_V2.csv.")
    w("")
    w(f"Escolas do Rio em atividade: {total['pub']} públicas (federal + estadual + municipal) "
      f"e {total['priv']} privadas.")
    w("Colunas: % de escolas que TÊM o item (para quantidades QT_: % com 1 ou mais), entre as que responderam.")
    w("Marcas:  [básico] 95% ou mais nas duas redes  ·  [raro] menos de 5% nas duas redes  ·  "
      "[diferencia] diferença de 30 pontos ou mais entre as redes")
    w(f"Só entram variáveis coletadas em {ano}. \"{VALOR_EXTREMO}\" (valor extremo marcado pelo INEP), "
      "células vazias e \"9\" nas colunas em que 9 = não informado foram desconsiderados.")
    w("")

    por_grupo, marcas = collections.Counter(), collections.Counter()
    for grupo, _ in GRUPOS:
        itens = [(c, d) for c, d in variaveis if grupo_da(c) == grupo]
        if not itens:
            continue
        w("=" * 100)
        w(f"{grupo.upper()}  ({len(itens)} itens)")
        w("=" * 100)
        w(f"{'Pública':>8} {'Privada':>8}  {'':14} Coluna  →  descrição")
        for c, d in itens:
            por_grupo[grupo] += 1
            if c.startswith("TP_"):
                w(f"{'código':>8} {'código':>8}  {'':14} {c}  →  {d}  (valores são códigos: ver o dicionário)")
                marcas["tp"] += 1
                continue
            a, b = pct(c, "pub"), pct(c, "priv")
            marca = ""
            if a is not None and b is not None:
                if a >= 95 and b >= 95:
                    marca = "[básico]"
                elif a < 5 and b < 5:
                    marca = "[raro]"
                elif abs(a - b) >= 30:
                    marca = "[diferencia]"
            marcas[marca] += 1
            w(f"{fmt(a):>8} {fmt(b):>8}  {marca:14} {c}  →  {d}")
        w("")

    pares = sum(1 for c in colunas if c.startswith("QT_") and "IN_" + c[3:] in colunas)
    w("=" * 100)
    w("RESUMO")
    w(f"Total: {sum(por_grupo.values())} itens em {len(por_grupo)} grupos.")
    for grupo, n in por_grupo.items():
        w(f"  {n:4d}  {grupo}")
    w(f"Destes, {pares} são pares IN_ (tem?) + QT_ (quantos?) do mesmo item, e {marcas['tp']} são códigos (TP_).")
    w(f"Marcados: {marcas['[básico]']} básicos · {marcas['[raro]']} raros · "
      f"{marcas['[diferencia]']} que diferenciam as redes · {marcas['']} sem marca")
    w("Atenção: os itens [raro] incluem as opções \"não tem\" (ex.: IN_AGUA_INEXISTENTE). Raro, ali, é bom sinal.")
    w("")
    w("Fora desta lista (não são infraestrutura): identificação e localização da escola, vínculos e convênios com o poder público,")
    w("mantenedora das privadas, regulamentação, organização do ensino (série/ciclo/módulos) e etapas oferecidas.")

    destino = RAIZ / "data" / f"infraestrutura-censo-{ano}.txt"
    destino.write_text("\n".join(saida) + "\n", encoding="utf-8")
    print(f"Gravado: {destino.relative_to(RAIZ)} ({sum(por_grupo.values())} itens)")


if __name__ == "__main__":
    main()
