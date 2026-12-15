import csv
import json
from datetime import datetime
from pathlib import Path


def carregar_vendas(caminho_csv: Path) -> list[dict]:
    with caminho_csv.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    dados = []
    for r in rows:
        dt = None
        for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y"):
            try:
                dt = datetime.strptime(r["date"].strip(), fmt)
                break
            except ValueError:
                continue
        if dt is None:
            raise ValueError(f"Formato de data inválido: {r['date']}")

        qty = int(r["quantity"])
        price = float(r["unit_price"])
        cost = float(r["cost"])
        rev = qty * price
        profit = rev - (qty * cost)
        dados.append(
            {
                "id": r["transaction_id"],
                "date": dt.strftime("%Y-%m-%d"),
                "month": dt.strftime("%Y-%m"),
                "customer": r["customer"],
                "product": r["product"],
                "category": r["category"],
                "quantity": qty,
                "unit_price": price,
                "cost": cost,
                "revenue": rev,
                "profit": profit,
                "location": r["location"],
                "payment_method": r["payment_method"],
            }
        )
    return dados


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Smartbiz Analytics — Dashboard de Vendas</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
  <style>
    :root {
      --bg: #f4f6f9;
      --card: #ffffff;
      --text: #1e293b;
      --muted: #64748b;
      --primary: #2563eb;
      --accent: #10b981;
      --border: #e2e8f0;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 24px;
    }
    .container { max-width: 1200px; margin: 0 auto; }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      margin-bottom: 24px;
    }
    h1 { font-size: 1.5rem; font-weight: 700; }
    .subtitle { color: var(--muted); font-size: 0.9rem; margin-top: 4px; }
    .filters { display: flex; gap: 12px; flex-wrap: wrap; }
    select {
      padding: 8px 12px;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--card);
      color: var(--text);
      font-size: 0.9rem;
    }
    .kpis {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 16px;
      margin-bottom: 24px;
    }
    .kpi {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .kpi-label { font-size: 0.85rem; color: var(--muted); margin-bottom: 6px; }
    .kpi-value { font-size: 1.5rem; font-weight: 700; }
    .grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
      gap: 20px;
      margin-bottom: 24px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }
    .card h2 { font-size: 1rem; margin-bottom: 14px; font-weight: 600; }
    table { width: 100%; border-collapse: collapse; font-size: 0.9rem; }
    th, td { padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); }
    th { color: var(--muted); font-weight: 600; font-size: 0.8rem; text-transform: uppercase; }
    td.num, th.num { text-align: right; }
    @media (max-width: 600px) {
      .grid { grid-template-columns: 1fr; }
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>Smartbiz Analytics — Dashboard de Vendas</h1>
        <p class="subtitle">Visão geral de receita, lucro, categorias e localizações (2026)</p>
      </div>
      <div class="filters">
        <select id="filterLocation">
          <option value="Todas">Todas as localizações</option>
        </select>
        <select id="filterCategory">
          <option value="Todas">Todas as categorias</option>
        </select>
      </div>
    </header>

    <section class="kpis">
      <div class="kpi"><div class="kpi-label">Receita Total</div><div class="kpi-value" id="kpiRevenue">-</div></div>
      <div class="kpi"><div class="kpi-label">Lucro Total</div><div class="kpi-value" id="kpiProfit">-</div></div>
      <div class="kpi"><div class="kpi-label">Margem Média</div><div class="kpi-value" id="kpiMargin">-</div></div>
      <div class="kpi"><div class="kpi-label">Unidades Vendidas</div><div class="kpi-value" id="kpiQty">-</div></div>
    </section>

    <section class="grid">
      <div class="card">
        <h2>Evolução Mensal (Receita vs Lucro)</h2>
        <canvas id="chartMonthly"></canvas>
      </div>
      <div class="card">
        <h2>Lucro por Produto</h2>
        <canvas id="chartProduct"></canvas>
      </div>
      <div class="card">
        <h2>Receita por Categoria</h2>
        <canvas id="chartCategory"></canvas>
      </div>
      <div class="card">
        <h2>Vendas por Localização</h2>
        <canvas id="chartLocation"></canvas>
      </div>
    </section>

    <section class="card">
      <h2>Resumo por Produto</h2>
      <table>
        <thead>
          <tr>
            <th>Produto</th>
            <th>Categoria</th>
            <th class="num">Qtd</th>
            <th class="num">Receita</th>
            <th class="num">Lucro</th>
            <th class="num">Margem</th>
          </tr>
        </thead>
        <tbody id="productTable"></tbody>
      </table>
    </section>
  </div>

  <script>
    const RAW_DATA = __DATA_JSON__;

    const fmtNum = (n) => new Intl.NumberFormat('pt-PT', { maximumFractionDigits: 0 }).format(n);
    const locSelect = document.getElementById('filterLocation');
    const catSelect = document.getElementById('filterCategory');

    [...new Set(RAW_DATA.map(d => d.location))].sort().forEach(loc => {
      const opt = document.createElement('option');
      opt.value = loc; opt.textContent = loc;
      locSelect.appendChild(opt);
    });
    [...new Set(RAW_DATA.map(d => d.category))].sort().forEach(cat => {
      const opt = document.createElement('option');
      opt.value = cat; opt.textContent = cat;
      catSelect.appendChild(opt);
    });

    let charts = {};

    function groupBy(arr, key) {
      return arr.reduce((acc, item) => {
        const k = item[key];
        if (!acc[k]) acc[k] = { revenue: 0, profit: 0, quantity: 0, category: item.category };
        acc[k].revenue += item.revenue;
        acc[k].profit += item.profit;
        acc[k].quantity += item.quantity;
        return acc;
      }, {});
    }

    function renderChart(id, type, labels, datasets, extraOpts = {}) {
      if (charts[id]) charts[id].destroy();
      charts[id] = new Chart(document.getElementById(id), {
        type,
        data: { labels, datasets },
        options: {
          responsive: true,
          plugins: { legend: { display: datasets.length > 1 } },
          ...extraOpts
        }
      });
    }

    function updateDashboard() {
      const loc = locSelect.value;
      const cat = catSelect.value;
      const data = RAW_DATA.filter(d =>
        (loc === 'Todas' || d.location === loc) &&
        (cat === 'Todas' || d.category === cat)
      );

      const totalRev = data.reduce((s, d) => s + d.revenue, 0);
      const totalProfit = data.reduce((s, d) => s + d.profit, 0);
      const totalQty = data.reduce((s, d) => s + d.quantity, 0);
      const margin = totalRev ? (totalProfit / totalRev * 100) : 0;

      document.getElementById('kpiRevenue').textContent = fmtNum(totalRev);
      document.getElementById('kpiProfit').textContent = fmtNum(totalProfit);
      document.getElementById('kpiMargin').textContent = margin.toFixed(1) + '%';
      document.getElementById('kpiQty').textContent = fmtNum(totalQty);

      const byMonth = groupBy(data, 'month');
      const months = Object.keys(byMonth).sort();
      renderChart('chartMonthly', 'line', months, [
        { label: 'Receita', data: months.map(m => byMonth[m].revenue), borderColor: '#2563eb', backgroundColor: 'rgba(37,99,235,0.1)', tension: 0.3 },
        { label: 'Lucro', data: months.map(m => byMonth[m].profit), borderColor: '#10b981', backgroundColor: 'rgba(16,185,129,0.1)', tension: 0.3 }
      ]);

      const byProd = groupBy(data, 'product');
      const prods = Object.keys(byProd).sort((a, b) => byProd[b].profit - byProd[a].profit);
      renderChart('chartProduct', 'bar', prods, [
        { label: 'Lucro', data: prods.map(p => byProd[p].profit), backgroundColor: '#10b981' }
      ], { indexAxis: 'y' });

      const byCat = groupBy(data, 'category');
      const cats = Object.keys(byCat).sort((a, b) => byCat[b].revenue - byCat[a].revenue);
      renderChart('chartCategory', 'bar', cats, [
        { label: 'Receita', data: cats.map(c => byCat[c].revenue), backgroundColor: '#3b82f6' }
      ]);

      const byLoc = groupBy(data, 'location');
      const locs = Object.keys(byLoc).sort((a, b) => byLoc[b].revenue - byLoc[a].revenue);
      renderChart('chartLocation', 'bar', locs, [
        { label: 'Receita', data: locs.map(l => byLoc[l].revenue), backgroundColor: '#6366f1' },
        { label: 'Lucro', data: locs.map(l => byLoc[l].profit), backgroundColor: '#10b981' }
      ]);

      const tbody = document.getElementById('productTable');
      tbody.innerHTML = prods.map(p => {
        const item = byProd[p];
        const m = item.revenue ? (item.profit / item.revenue * 100).toFixed(1) : '0.0';
        return `<tr>
          <td>${p}</td>
          <td>${item.category}</td>
          <td class="num">${fmtNum(item.quantity)}</td>
          <td class="num">${fmtNum(item.revenue)}</td>
          <td class="num">${fmtNum(item.profit)}</td>
          <td class="num">${m}%</td>
        </tr>`;
      }).join('');
    }

    locSelect.addEventListener('change', updateDashboard);
    catSelect.addEventListener('change', updateDashboard);
    updateDashboard();
  </script>
</body>
</html>
"""


def main() -> None:
    base = Path(__file__).parent
    dados = carregar_vendas(base / "vendas.csv")
    html = HTML_TEMPLATE.replace("__DATA_JSON__", json.dumps(dados, ensure_ascii=False))
    out = base / "dashboard.html"
    out.write_text(html, encoding="utf-8")
    print(f"Dashboard gerado com {len(dados)} registos em {out}")


if __name__ == "__main__":
    main()
