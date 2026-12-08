"""
Gera o dashboard como um projeto do Power BI (.pbip): modelo semântico em TMDL
e relatório em PBIR, prontos para abrir no Power BI Desktop.

O projeto aponta para os CSVs de data/processed/powerbi/ desta máquina (parâmetro
PastaDados); por isso a pasta gerada (dashboard/pbip/) não é versionada.

Uso (depois de scripts/exportar_powerbi.py):
    python scripts/gerar_pbip.py
"""

from __future__ import annotations

import json
import shutil
import subprocess
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed" / "powerbi"
OUT = ROOT / "dashboard" / "pbip"
NAME = "AnaliseLogistica"
THEME = ROOT / "dashboard" / "tema_olist.json"
BASE_THEME = "CY26SU10"

NS = uuid.UUID("5f0c6f3e-7f43-4c43-9a59-2f1f3f0b9a11")


def tag(*parts: str) -> str:
    """lineageTag determinístico (o mesmo a cada geração)."""
    return str(uuid.uuid5(NS, "/".join(parts)))


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\r\n")


def write_json(path: Path, obj: dict) -> None:
    write(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


# ---------------------------------------------------------------------------
# Modelo semântico (TMDL)
# ---------------------------------------------------------------------------
# (nome, tipo M, tipo TMDL, summarizeBy)
TABLES = {
    "fato_pedidos": [
        ("order_id", "type text", "string", "none"),
        ("order_status", "type text", "string", "none"),
        ("uf_cliente", "type text", "string", "none"),
        ("data_compra", "type date", "dateTime", "none"),
        ("entregue", "Int64.Type", "int64", "none"),
        ("mesmo_estado", "Int64.Type", "int64", "none"),
        ("qtd_itens", "Int64.Type", "int64", "sum"),
        ("qtd_vendedores", "Int64.Type", "int64", "none"),
        ("valor_produtos", "type number", "double", "sum"),
        ("valor_frete", "type number", "double", "sum"),
        ("review_score", "Int64.Type", "int64", "none"),
        ("prazo_prometido_dias", "Int64.Type", "int64", "none"),
        ("dias_vs_prometido", "Int64.Type", "int64", "none"),
        ("atrasado", "Int64.Type", "int64", "none"),
        ("dias_aprovacao", "type number", "double", "none"),
        ("dias_postagem", "type number", "double", "none"),
        ("dias_transporte", "type number", "double", "none"),
        ("dias_total", "type number", "double", "none"),
        ("postagem_fora_prazo", "Int64.Type", "int64", "none"),
        ("faixa_atraso", "type text", "string", "none"),
    ],
    "fato_pedido_vendedor": [
        ("order_id", "type text", "string", "none"),
        ("seller_id", "type text", "string", "none"),
        ("uf_cliente", "type text", "string", "none"),
        ("data_compra", "type date", "dateTime", "none"),
        ("entregue", "Int64.Type", "int64", "none"),
        ("atrasado", "Int64.Type", "int64", "none"),
        ("review_score", "Int64.Type", "int64", "none"),
        ("qtd_itens", "Int64.Type", "int64", "sum"),
        ("valor_produtos", "type number", "double", "sum"),
        ("valor_frete", "type number", "double", "sum"),
        ("postagem_fora_prazo", "Int64.Type", "int64", "none"),
    ],
    "dim_estado": [
        ("uf", "type text", "string", "none"),
        ("estado", "type text", "string", "none"),
        ("regiao", "type text", "string", "none"),
    ],
    "dim_vendedor": [
        ("seller_id", "type text", "string", "none"),
        ("vendedor", "type text", "string", "none"),
        ("cidade", "type text", "string", "none"),
        ("uf", "type text", "string", "none"),
    ],
}

# Coluna derivada no Power Query: rótulo da situação de entrega
EXTRA_COLUMNS = {
    "fato_pedidos": [("situacao", "string",
                      'Table.AddColumn(Tipos, "situacao", each if [entregue] <> 1 then null '
                      'else if [atrasado] = 1 then "Atrasado" else "No prazo", type text)')],
}

MEASURES = {
    "fato_pedidos": [
        ("Pedidos Entregues", "CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0"),
        ("Pedidos Atrasados", "CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[atrasado] = 1))", "#,0"),
        ("Taxa de Atraso", "DIVIDE([Pedidos Atrasados], [Pedidos Entregues])", "0.0%"),
        ("Prazo Medio (dias)",
         "CALCULATE(AVERAGE(fato_pedidos[dias_total]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0.0"),
        ("Prazo Prometido Medio (dias)",
         "CALCULATE(AVERAGE(fato_pedidos[prazo_prometido_dias]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0.0"),
        ("Frete Medio (R$)",
         "CALCULATE(AVERAGE(fato_pedidos[valor_frete]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0.00"),
        ("Frete % do Valor",
         "CALCULATE(DIVIDE(SUM(fato_pedidos[valor_frete]), SUM(fato_pedidos[valor_produtos])), "
         "KEEPFILTERS(fato_pedidos[entregue] = 1))", "0.0%"),
        ("Nota Media",
         "CALCULATE(AVERAGE(fato_pedidos[review_score]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "0.00"),
        ("Nota Media No Prazo", "CALCULATE([Nota Media], KEEPFILTERS(fato_pedidos[atrasado] = 0))", "0.00"),
        ("Nota Media Atrasado", "CALCULATE([Nota Media], KEEPFILTERS(fato_pedidos[atrasado] = 1))", "0.00"),
        ("Pedidos Avaliados",
         "CALCULATE(COUNTROWS(fato_pedidos), KEEPFILTERS(fato_pedidos[entregue] = 1), "
         "KEEPFILTERS(NOT ISBLANK(fato_pedidos[review_score])))", "#,0"),
        ("% Notas 1-2",
         "DIVIDE(CALCULATE([Pedidos Avaliados], KEEPFILTERS(fato_pedidos[review_score] <= 2)), [Pedidos Avaliados])",
         "0.0%"),
        ("Dias Postagem",
         "CALCULATE(AVERAGE(fato_pedidos[dias_postagem]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0.0"),
        ("Dias Transporte",
         "CALCULATE(AVERAGE(fato_pedidos[dias_transporte]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "#,0.0"),
        ("% Postagem Fora do Prazo",
         "CALCULATE(AVERAGE(fato_pedidos[postagem_fora_prazo]), KEEPFILTERS(fato_pedidos[entregue] = 1))", "0.0%"),
    ],
    "fato_pedido_vendedor": [
        ("Vendedor Pedidos",
         "CALCULATE(COUNTROWS(fato_pedido_vendedor), KEEPFILTERS(fato_pedido_vendedor[entregue] = 1))", "#,0"),
        ("Vendedor Taxa de Atraso",
         "DIVIDE(COALESCE(CALCULATE(COUNTROWS(fato_pedido_vendedor), "
         "KEEPFILTERS(fato_pedido_vendedor[atrasado] = 1)), 0), [Vendedor Pedidos])", "0.0%"),
        ("Vendedor % Postagem Fora do Prazo",
         "CALCULATE(AVERAGE(fato_pedido_vendedor[postagem_fora_prazo]), KEEPFILTERS(fato_pedido_vendedor[entregue] = 1))",
         "0.0%"),
        # Versões com volume mínimo de 50 pedidos: a tabela de ranking só mostra esses vendedores
        ("Pedidos (50+)", "IF([Vendedor Pedidos] >= 50, [Vendedor Pedidos])", "#,0"),
        ("Taxa de Atraso (50+)", "IF([Vendedor Pedidos] >= 50, [Vendedor Taxa de Atraso])", "0.0%"),
        ("% Postagem Fora do Prazo (50+)",
         "IF([Vendedor Pedidos] >= 50, [Vendedor % Postagem Fora do Prazo])", "0.0%"),
    ],
}

RELATIONSHIPS = [
    ("fato_pedidos.uf_cliente", "dim_estado.uf"),
    ("fato_pedido_vendedor.uf_cliente", "dim_estado.uf"),
    ("fato_pedidos.data_compra", "dCalendario.Data"),
    ("fato_pedido_vendedor.data_compra", "dCalendario.Data"),
    ("fato_pedido_vendedor.seller_id", "dim_vendedor.seller_id"),
]


def q(name: str) -> str:
    """Nome entre aspas simples quando necessário no TMDL."""
    return name if name.replace("_", "").isalnum() and name.isascii() else "'" + name.replace("'", "''") + "'"


def table_tmdl(table: str, cols: list[tuple[str, str, str, str]]) -> str:
    lines = [f"table {table}", f"\tlineageTag: {tag(table)}", ""]
    for name, _m, dtype, summ in cols:
        lines += [f"\tcolumn {q(name)}", f"\t\tdataType: {dtype}"]
        if dtype == "dateTime":
            lines.append("\t\tformatString: dd/mm/yyyy")
        lines += [f"\t\tlineageTag: {tag(table, name)}", f"\t\tsummarizeBy: {summ}",
                  f"\t\tsourceColumn: {name}", ""]
    for name, dtype, _expr in EXTRA_COLUMNS.get(table, []):
        lines += [f"\tcolumn {q(name)}", f"\t\tdataType: {dtype}",
                  f"\t\tlineageTag: {tag(table, name)}", "\t\tsummarizeBy: none",
                  f"\t\tsourceColumn: {name}", ""]
    for name, expr, fmt in MEASURES.get(table, []):
        lines += [f"\tmeasure {q(name)} = {expr}", f"\t\tformatString: {fmt}",
                  f"\t\tlineageTag: {tag(table, 'measure', name)}", ""]

    types = ", ".join(f'{{"{n}", {m}}}' for n, m, _d, _s in cols)
    last = "Tipos"
    steps = [
        f'Fonte = Csv.Document(File.Contents(PastaDados & "{table}.csv"), '
        '[Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv])',
        "Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true])",
        'Vazios = Table.ReplaceValue(Cabecalhos, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalhos))',
        f'Tipos = Table.TransformColumnTypes(Vazios, {{{types}}}, "pt-BR")',
    ]
    for i, (_n, _d, expr) in enumerate(EXTRA_COLUMNS.get(table, [])):
        steps.append(f"Extra{i} = {expr.replace('Tipos', last)}")
        last = f"Extra{i}"
    lines += [f"\tpartition {table} = m", "\t\tmode: import", "\t\tsource =", "\t\t\t\tlet"]
    lines += [f"\t\t\t\t    {s}," for s in steps[:-1]] + [f"\t\t\t\t    {steps[-1]}"]
    lines += ["\t\t\t\tin", f"\t\t\t\t    {last}", ""]
    return "\n".join(lines)


def calendar_tmdl() -> str:
    cols = [("Data", "dateTime", "none"), ("Ano", "int64", "none"), ("MesNum", "int64", "none"),
            ("Mes", "string", "none"), ("AnoMes", "string", "none")]
    lines = ["table dCalendario", "\tdataCategory: Time", f"\tlineageTag: {tag('dCalendario')}", ""]
    for name, dtype, summ in cols:
        lines += [f"\tcolumn {name}", f"\t\tdataType: {dtype}"]
        if name == "Data":
            lines += ["\t\tisKey", "\t\tformatString: dd/mm/yyyy"]
        if name == "Mes":
            lines.append("\t\tsortByColumn: AnoMes")
        lines += ["\t\tisNameInferred", f"\t\tlineageTag: {tag('dCalendario', name)}",
                  f"\t\tsummarizeBy: {summ}", f"\t\tsourceColumn: [{name}]", ""]
    dax = ('SELECTCOLUMNS(CALENDAR(DATE(2017, 1, 1), DATE(2018, 8, 31)), "Data", [Date], '
           '"Ano", YEAR([Date]), "MesNum", MONTH([Date]), "Mes", FORMAT([Date], "mmm/yy"), '
           '"AnoMes", FORMAT([Date], "yyyy-mm"))')
    lines += ["\tpartition dCalendario = calculated", "\t\tmode: import", f"\t\tsource = {dax}", ""]
    return "\n".join(lines)


def build_semantic_model() -> None:
    sm = OUT / f"{NAME}.SemanticModel"
    write_json(sm / "definition.pbism", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {},
    })
    d = sm / "definition"
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    tables = list(TABLES) + ["dCalendario"]
    write(d / "model.tmdl", "\n".join([
        "model Model",
        "\tculture: pt-BR",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: pt-BR",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        *[f"ref table {t}" for t in tables],
        "",
    ]))
    pasta = str(DATA_DIR) + "\\"
    write(d / "expressions.tmdl",
          f'expression PastaDados = "{pasta}" meta [IsParameterQuery=true, Type="Text", '
          f'IsParameterQueryRequired=true]\n\tlineageTag: {tag("PastaDados")}\n')
    for t, cols in TABLES.items():
        write(d / "tables" / f"{t}.tmdl", table_tmdl(t, cols))
    write(d / "tables" / "dCalendario.tmdl", calendar_tmdl())
    rel = []
    for frm, to in RELATIONSHIPS:
        rel += [f"relationship {tag('rel', frm, to)}", f"\tfromColumn: {frm}", f"\ttoColumn: {to}", ""]
    write(d / "relationships.tmdl", "\n".join(rel))


# ---------------------------------------------------------------------------
# Relatório (PBIR)
# ---------------------------------------------------------------------------
SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"


def col(entity: str, prop: str) -> dict:
    return {"field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}


def mea(entity: str, prop: str) -> dict:
    return {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
            "queryRef": f"{entity}.{prop}", "nativeQueryRef": prop}


def literal(value: str | bool | int) -> dict:
    if isinstance(value, bool):
        v = "true" if value else "false"
    elif isinstance(value, int):
        v = f"{value}D"
    else:
        v = f"'{value}'"
    return {"expr": {"Literal": {"Value": v}}}


def visual(name: str, vtype: str, pos: tuple[int, int, int, int], roles: dict,
           title: str | None = None, objects: dict | None = None, z: int = 0,
           sort: dict | None = None) -> dict:
    x, y, w, h = pos
    query: dict = {"queryState": {r: {"projections": p} for r, p in roles.items()}}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": sort["field"], "direction": "Descending"}],
                                   "isDefaultSort": False}
    v: dict = {"visualType": vtype, "query": query}
    vco: dict = {}
    if title:
        vco["title"] = [{"properties": {"show": literal(True), "text": literal(title)}}]
    if objects:
        v["objects"] = objects
    if vco:
        v["visualContainerObjects"] = vco
    return {"$schema": f"{SCHEMA}/visualContainer/2.15.0/schema.json", "name": name,
            "position": {"x": x, "y": y, "z": z, "width": w, "height": h, "tabOrder": z},
            "visual": v}


def slicers(prefix: str) -> list[dict]:
    no_header = {"header": [{"properties": {"show": literal(False)}}]}
    dropdown = {"data": [{"properties": {"mode": literal("Dropdown")}}], **no_header}
    return [
        visual(f"{prefix}sliceData", "slicer", (20, 12, 420, 70),
               {"Values": [col("dCalendario", "Data")]}, "Período da compra", no_header, z=1),
        visual(f"{prefix}sliceRegiao", "slicer", (460, 12, 260, 70),
               {"Values": [col("dim_estado", "regiao")]}, "Região", dropdown, z=2),
        visual(f"{prefix}sliceUF", "slicer", (740, 12, 260, 70),
               {"Values": [col("dim_estado", "uf")]}, "Estado (UF)", dropdown, z=3),
    ]


def cards(prefix: str, measures: list[tuple[str, str]], y: int = 96) -> list[dict]:
    n = len(measures)
    gap, total = 16, 1240
    w = (total - gap * (n - 1)) // n
    return [visual(f"{prefix}card{i}", "card", (20 + i * (w + gap), y, w, 110),
                   {"Values": [mea(t, m)]}, objects=CARD_FMT, z=10 + i) for i, (t, m) in enumerate(measures)]


F, V = "fato_pedidos", "fato_pedido_vendedor"
CARD_FMT = {"labels": [{"properties": {"labelDisplayUnits": literal(1)}}]}   # 96.203, não "96 Mil"
LABELS = {"labels": [{"properties": {"show": literal(True)}}]}
NO_TOTAL = {"total": [{"properties": {"totals": literal(False)}}]}

PAGES = [
    ("visaoGeral", "Visão geral",
     slicers("p1") + cards("p1", [(F, "Pedidos Entregues"), (F, "Taxa de Atraso"), (F, "Prazo Medio (dias)"),
                                 (F, "Frete Medio (R$)"), (F, "Frete % do Valor"), (F, "Nota Media")]) + [
         visual("p1linhaMes", "lineChart", (20, 222, 720, 480),
                {"Category": [col("dCalendario", "Mes")], "Y": [mea(F, "Taxa de Atraso")]},
                "Taxa de atraso por mês da compra", z=20),
         visual("p1barraUF", "clusteredBarChart", (756, 222, 504, 480),
                {"Category": [col("dim_estado", "uf")], "Y": [mea(F, "Taxa de Atraso")]},
                "Taxa de atraso por estado", LABELS, z=21, sort=mea(F, "Taxa de Atraso")),
     ]),
    ("atrasoSatisfacao", "Atraso x satisfação",
     slicers("p2") + cards("p2", [(F, "Nota Media No Prazo"), (F, "Nota Media Atrasado"),
                                 (F, "% Notas 1-2"), (F, "Taxa de Atraso")]) + [
         visual("p2colFaixa", "clusteredColumnChart", (20, 222, 620, 480),
                {"Category": [col(F, "faixa_atraso")], "Y": [mea(F, "Nota Media")]},
                "Nota média por faixa de atraso", LABELS, z=20),
         visual("p2distNotas", "hundredPercentStackedColumnChart", (656, 222, 604, 480),
                {"Category": [col(F, "faixa_atraso")], "Series": [col(F, "review_score")],
                 "Y": [mea(F, "Pedidos Avaliados")]},
                "Distribuição das notas por faixa de atraso", z=21),
     ]),
    ("etapasVendedores", "Etapas, frete e vendedores",
     slicers("p3") + [
         visual("p3etapas", "clusteredBarChart", (20, 96, 600, 290),
                {"Category": [col(F, "situacao")], "Y": [mea(F, "Dias Postagem"), mea(F, "Dias Transporte")]},
                "Dias médios por etapa: no prazo x atrasado", LABELS, z=20),
         visual("p3frete", "clusteredBarChart", (20, 402, 600, 300),
                {"Category": [col("dim_estado", "regiao")], "Y": [mea(F, "Frete % do Valor")]},
                "Frete como % do valor dos produtos", LABELS, z=21, sort=mea(F, "Frete % do Valor")),
         visual("p3vendedores", "tableEx", (636, 96, 624, 606),
                {"Values": [col("dim_vendedor", "vendedor"), col("dim_vendedor", "uf"),
                            mea(V, "Pedidos (50+)"), mea(V, "Taxa de Atraso (50+)"),
                            mea(V, "% Postagem Fora do Prazo (50+)")]},
                "Vendedores com 50+ pedidos", NO_TOTAL, z=22,
                sort=mea(V, "Taxa de Atraso (50+)")),
     ]),
]


def build_report() -> None:
    rp = OUT / f"{NAME}.Report"
    write_json(rp / "definition.pbir", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
    })
    d = rp / "definition"
    write_json(d / "version.json", {"$schema": f"{SCHEMA}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})

    # Temas: base do próprio Power BI + tema do projeto
    loc = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "(Get-AppxPackage -Name Microsoft.MicrosoftPowerBIDesktop).InstallLocation"],
                         capture_output=True, text=True).stdout.strip()
    base_src = Path(loc) / "bin" / "WebView2Resources" / "minerva" / "sharedresources" / "BaseThemes" / f"{BASE_THEME}.json"
    base_dst = rp / "StaticResources" / "SharedResources" / "BaseThemes" / f"{BASE_THEME}.json"
    base_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(base_src, base_dst)
    theme_dst = rp / "StaticResources" / "RegisteredResources" / THEME.name
    theme_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(THEME, theme_dst)

    version = {"visual": "2.1.0", "report": "3.0.0", "page": "2.3.0"}
    write_json(d / "report.json", {
        "$schema": f"{SCHEMA}/report/3.4.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": BASE_THEME, "reportVersionAtImport": version, "type": "SharedResources"},
            "customTheme": {"name": THEME.name, "reportVersionAtImport": version, "type": "RegisteredResources"},
        },
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": BASE_THEME, "path": f"BaseThemes/{BASE_THEME}.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": THEME.name, "path": THEME.name, "type": "CustomTheme"}]},
        ],
    })

    write_json(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/pagesMetadata/1.1.0/schema.json",
        "pageOrder": [p[0] for p in PAGES],
        "activePageName": PAGES[0][0],
    })
    for page_name, display, visuals in PAGES:
        pdir = d / "pages" / page_name
        write_json(pdir / "page.json", {
            "$schema": f"{SCHEMA}/page/2.1.0/schema.json",
            "name": page_name, "displayName": display, "displayOption": "FitToPage",
            "height": 720, "width": 1280,
        })
        for v in visuals:
            write_json(pdir / "visuals" / v["name"] / "visual.json", v)


def main() -> None:
    if not (DATA_DIR / "fato_pedidos.csv").exists():
        raise SystemExit("Rode antes: python scripts/exportar_powerbi.py")
    build_semantic_model()
    build_report()
    write_json(OUT / f"{NAME}.pbip", {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })
    print(f"Projeto gerado: dashboard/pbip/{NAME}.pbip")


if __name__ == "__main__":
    main()
