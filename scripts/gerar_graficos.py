"""
Gera os gráficos do README a partir dos resultados das consultas SQL
(reports/tabelas/*.csv) e salva em reports/figuras/.

Uso (depois de scripts/rodar_consultas.py):
    python scripts/gerar_graficos.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "reports" / "tabelas"
FIG = ROOT / "reports" / "figuras"

# Paleta: uma cor por papel, sempre na mesma ordem
AZUL = "#257de0"      # série principal / "no prazo"
LARANJA = "#f47230"   # segunda série / "atrasado"
CINZA = "#9c9c9c"     # linhas de referência
TEXTO = "#191919"
TEXTO_2 = "#666666"

plt.rcParams.update({
    "figure.dpi": 110,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.edgecolor": "#cccccc",
    "axes.labelcolor": TEXTO_2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#ececec",
    "grid.linewidth": 0.8,
    "xtick.color": TEXTO_2,
    "ytick.color": TEXTO_2,
    "text.color": TEXTO,
    "legend.frameon": False,
})


def br(valor: float, casas: int) -> str:
    """Formata número no padrão brasileiro (vírgula decimal)."""
    return f"{valor:.{casas}f}".replace(".", ",")


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(TAB / f"{name}.csv")


def subtitle(ax, text: str) -> None:
    ax.text(0, 1.02, text, transform=ax.transAxes, color=TEXTO_2, fontsize=9.5, va="bottom")


def save(fig, name: str) -> None:
    fig.tight_layout()
    fig.savefig(FIG / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"reports/figuras/{name}.png")


def atraso_por_mes() -> None:
    df = read("01_taxa_atraso__por_mes")
    geral = read("01_taxa_atraso__geral")["taxa_atraso_pct"].iat[0]
    x = pd.to_datetime(df["ano_mes"])

    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.plot(x, df["taxa_atraso_pct"], color=AZUL, linewidth=2, marker="o", markersize=4)
    ax.axhline(geral, color=CINZA, linewidth=1, linestyle="--")
    ax.text(x.iloc[0], geral + 0.4, f"média do período: {br(geral, 1)}%", color=TEXTO_2, fontsize=9)
    for mes in ["2017-11", "2018-03"]:
        row = df[df["ano_mes"] == mes].iloc[0]
        ax.annotate(f"{br(row['taxa_atraso_pct'], 1)}%", (pd.to_datetime(mes), row["taxa_atraso_pct"]),
                    xytext=(0, 8), textcoords="offset points", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("% de pedidos entregues com atraso")
    ax.set_ylim(0, df["taxa_atraso_pct"].max() * 1.2)
    ax.grid(axis="x", visible=False)
    ax.set_title("Taxa de atraso por mês da compra", pad=22)
    subtitle(ax, "Picos em nov/2017 (Black Friday) e fev–mar/2018")
    save(fig, "01_atraso_por_mes")


def atraso_por_estado() -> None:
    df = read("01_taxa_atraso__por_estado").sort_values("taxa_atraso_pct")
    geral = read("01_taxa_atraso__geral")["taxa_atraso_pct"].iat[0]

    fig, ax = plt.subplots(figsize=(8, 7.5))
    bars = ax.barh(df["uf"], df["taxa_atraso_pct"], color=AZUL, height=0.7)
    ax.axvline(geral, color=CINZA, linewidth=1, linestyle="--")
    ax.text(geral + 0.2, -0.9, f"média {br(geral, 1)}%", color=TEXTO_2, fontsize=9)
    for bar, (_, row) in zip(bars, df.iterrows()):
        ax.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height() / 2,
                f"{br(row['taxa_atraso_pct'], 1)}%  (n={row['pedidos_entregues']:,})".replace(",", ".").replace(".", ",", 1),
                va="center", fontsize=8, color=TEXTO_2)
    ax.set_xlabel("% de pedidos entregues com atraso")
    ax.set_xlim(0, df["taxa_atraso_pct"].max() * 1.35)
    ax.grid(axis="y", visible=False)
    ax.set_title("Taxa de atraso por estado do cliente", pad=22)
    subtitle(ax, "Nordeste concentra as maiores taxas; n = pedidos entregues")
    save(fig, "02_atraso_por_estado")


def etapas() -> None:
    df = read("02_tempo_etapas__etapas_no_prazo_vs_atrasado").set_index("situacao")
    etapas_cols = {"aprovacao_dias": "Aprovação", "postagem_dias": "Postagem\n(vendedor)",
                   "transporte_dias": "Transporte\n(transportadora)"}

    fig, ax = plt.subplots(figsize=(9, 4))
    y = range(len(etapas_cols))
    h = 0.36
    for i, (situacao, cor, rotulo) in enumerate([("no prazo", AZUL, "Pedidos no prazo"),
                                                ("atrasado", LARANJA, "Pedidos atrasados")]):
        vals = [df.loc[situacao, c] for c in etapas_cols]
        pos = [p + (i - 0.5) * (h + 0.04) for p in y]
        ax.barh(pos, vals, height=h, color=cor, label=rotulo)
        for p, v in zip(pos, vals):
            ax.text(v + 0.3, p, f"{br(v, 1)} d", va="center", fontsize=9)
    ax.set_yticks(list(y), list(etapas_cols.values()))
    ax.invert_yaxis()
    ax.set_xlabel("dias (média)")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, df[list(etapas_cols)].to_numpy().max() * 1.12)
    ax.legend(loc="upper right")
    ax.set_title("Onde os pedidos atrasados perdem tempo", pad=22)
    subtitle(ax, "O transporte responde por ~87% dos dias a mais dos pedidos atrasados")
    save(fig, "03_tempo_por_etapa")


def nota_por_faixa() -> None:
    df = read("04_atraso_vs_nota__por_faixa_de_atraso")
    df["faixa"] = df["faixa_atraso"].str.slice(3)

    fig, ax = plt.subplots(figsize=(9, 4.2))
    cores = [AZUL] + [LARANJA] * (len(df) - 1)
    bars = ax.bar(df["faixa"], df["nota_media"], color=cores, width=0.6)
    for bar, (_, row) in zip(bars, df.iterrows()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.08,
                f"{br(row['nota_media'], 2)}", ha="center", fontweight="bold")
        ax.text(bar.get_x() + bar.get_width() / 2, 0.15,
                f"{row['pct_notas_1_2']:.0f}% notas 1–2", ha="center", fontsize=8.5, color="white")
    ax.set_ylim(0, 5)
    ax.set_ylabel("nota média (1 a 5)")
    ax.set_xlabel("atraso em relação à data prometida")
    ax.grid(axis="x", visible=False)
    ax.set_title("Quanto maior o atraso, pior a avaliação", pad=22)
    subtitle(ax, "Nota média cai de 4,29 (no prazo) para menos de 2 com 8+ dias de atraso")
    save(fig, "04_nota_por_faixa_de_atraso")


def frete_por_regiao() -> None:
    df = read("03_frete__por_regiao").sort_values("frete_pct_produtos")

    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    bars = ax.barh(df["regiao"], df["frete_pct_produtos"], color=AZUL, height=0.6)
    for bar, (_, row) in zip(bars, df.iterrows()):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{br(row['frete_pct_produtos'], 1)}%  ·  R$ {br(row['frete_medio'], 2)} por pedido",
                va="center", fontsize=9)
    ax.set_xlim(0, df["frete_pct_produtos"].max() * 1.6)
    ax.set_xlabel("frete como % do valor dos produtos")
    ax.grid(axis="y", visible=False)
    ax.set_title("Peso do frete por região do cliente", pad=22)
    subtitle(ax, "No Norte e no Nordeste o frete pesa ~50% mais que no Sudeste")
    save(fig, "05_frete_por_regiao")


def prazo_prometido() -> None:
    df = read("06_prazo_prometido__distribuicao")
    df["faixa"] = df["faixa"].str.slice(3)

    fig, ax = plt.subplots(figsize=(9, 3.8))
    cores = [AZUL] * (len(df) - 1) + [LARANJA]
    bars = ax.bar(df["faixa"], df["pct"], color=cores, width=0.6)
    for bar, v in zip(bars, df["pct"]):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.8, f"{br(v, 1)}%", ha="center", fontweight="bold")
    ax.set_ylim(0, df["pct"].max() * 1.2)
    ax.set_ylabel("% dos pedidos entregues")
    ax.grid(axis="x", visible=False)
    ax.set_title("Quando o pedido chega, em relação à data prometida", pad=22)
    subtitle(ax, "74% chegam 8 ou mais dias antes do prometido: a promessa é muito folgada")
    save(fig, "06_prazo_prometido")


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    atraso_por_mes()
    atraso_por_estado()
    etapas()
    nota_por_faixa()
    frete_por_regiao()
    prazo_prometido()


if __name__ == "__main__":
    main()
