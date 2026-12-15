import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path


def parse_mes(data_str: str) -> str:
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(data_str.strip(), fmt).strftime("%Y-%m")
        except ValueError:
            continue
    raise ValueError(f"Formato de data não reconhecido: {data_str}")


def carregar_dados(caminho: Path) -> list[dict]:
    with caminho.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def agregar_por(linhas: list[dict], chave_fn) -> dict:
    grupos = defaultdict(lambda: {"transacoes": 0, "quantidade": 0, "receita": 0.0, "custo": 0.0, "lucro": 0.0})
    for r in linhas:
        chave = chave_fn(r)
        qtd = int(r["quantity"])
        preco = float(r["unit_price"])
        custo_unit = float(r["cost"])
        receita = qtd * preco
        custo_total = qtd * custo_unit
        lucro = receita - custo_total

        g = grupos[chave]
        g["transacoes"] += 1
        g["quantidade"] += qtd
        g["receita"] += receita
        g["custo"] += custo_total
        g["lucro"] += lucro
    return dict(grupos)


def main() -> None:
    caminho = Path(__file__).parent / "vendas.csv"
    linhas = carregar_dados(caminho)

    por_produto = agregar_por(linhas, lambda r: r["product"])
    por_mes = agregar_por(linhas, lambda r: parse_mes(r["date"]))
    por_categoria = agregar_por(linhas, lambda r: r["category"])
    por_localizacao = agregar_por(linhas, lambda r: r["location"])

    print("1. PRODUTO QUE GERA MAIS LUCRO (ordenado por lucro descrescente):")
    for prod, v in sorted(por_produto.items(), key=lambda x: x[1]["lucro"], reverse=True):
        margem = (v["lucro"] / v["receita"] * 100) if v["receita"] else 0
        print(
            f"   - {prod:<15} | Lucro: {v['lucro']:>10,.0f} | Receita: {v['receita']:>10,.0f} "
            f"| Qtd: {v['quantidade']:>3} | Transações: {v['transacoes']:>2} | Margem: {margem:.1f}%"
        )

    print("\n2. VOLUME DE VENDAS POR MÊS (ordenado cronologicamente):")
    meses_ord = sorted(por_mes.items())
    for mes, v in meses_ord:
        print(
            f"   - {mes} | Receita: {v['receita']:>10,.0f} | Lucro: {v['lucro']:>10,.0f} "
            f"| Qtd: {v['quantidade']:>3} | Transações: {v['transacoes']:>2}"
        )
    melhor_mes_rec = max(meses_ord, key=lambda x: x[1]["receita"])
    melhor_mes_qtd = max(meses_ord, key=lambda x: x[1]["quantidade"])
    print(f"   => Maior receita: {melhor_mes_rec[0]} ({melhor_mes_rec[1]['receita']:,.0f})")
    print(f"   => Maior quantidade vendida: {melhor_mes_qtd[0]} ({melhor_mes_qtd[1]['quantidade']} unidades)")

    print("\n3. DESEMPENHO POR CATEGORIA (ordenado por receita crescente):")
    for cat, v in sorted(por_categoria.items(), key=lambda x: x[1]["receita"]):
        margem = (v["lucro"] / v["receita"] * 100) if v["receita"] else 0
        print(
            f"   - {cat:<20} | Receita: {v['receita']:>10,.0f} | Lucro: {v['lucro']:>10,.0f} "
            f"| Qtd: {v['quantidade']:>3} | Transações: {v['transacoes']:>2} | Margem: {margem:.1f}%"
        )

    print("\n4. VOLUME DE VENDAS POR LOCALIZAÇÃO (ordenado por receita decrescente):")
    for loc, v in sorted(por_localizacao.items(), key=lambda x: x[1]["receita"], reverse=True):
        print(
            f"   - {loc:<10} | Receita: {v['receita']:>10,.0f} | Lucro: {v['lucro']:>10,.0f} "
            f"| Qtd: {v['quantidade']:>3} | Transações: {v['transacoes']:>2}"
        )

    print("\n5. EVOLUÇÃO DAS VENDAS (1.º vs 2.º semestre do período):")
    receita_total = sum(v["receita"] for v in por_mes.values())
    lucro_total = sum(v["lucro"] for v in por_mes.values())
    primeiro_mes, ultimo_mes = meses_ord[0], meses_ord[-1]
    var_pct = ((ultimo_mes[1]["receita"] - primeiro_mes[1]["receita"]) / primeiro_mes[1]["receita"]) * 100
    print(f"   - Receita total: {receita_total:,.0f} | Lucro total: {lucro_total:,.0f}")
    print(
        f"   - De {primeiro_mes[0]} ({primeiro_mes[1]['receita']:,.0f}) para {ultimo_mes[0]} "
        f"({ultimo_mes[1]['receita']:,.0f}): {var_pct:+.1f}%"
    )


if __name__ == "__main__":
    main()
