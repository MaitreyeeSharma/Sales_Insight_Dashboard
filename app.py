"""Panel entry point: panel serve app.py --show"""
from io import BytesIO
from pathlib import Path

import panel as pn
import plotly.express as px

from sales_analytics.data import load_orders
from sales_analytics.metrics import aggregate, annual_comparison, filter_orders, monthly_trend, summarize

pn.extension("plotly", "tabulator", sizing_mode="stretch_width")
orders = load_orders(Path(__file__).parent / "Sales Data.xls")
years = pn.widgets.MultiChoice(name="Order year", options=sorted(orders["Order Date"].dt.year.unique().tolist()))
regions = pn.widgets.MultiChoice(name="Region", options=sorted(orders["Region"].unique().tolist()))
categories = pn.widgets.MultiChoice(name="Category", options=sorted(orders["Category"].unique().tolist()))
group = pn.widgets.Select(name="Breakdown", options=[x for x in ["Region", "Category", "State/Province", "Segment"] if x in orders])


def selected():
    return filter_orders(orders, years.value, regions.value, categories.value)


@pn.depends(years.param.value, regions.param.value, categories.param.value, group.param.value)
def dashboard(*_):
    data = selected()
    kpi = summarize(data)
    margin = "N/A" if kpi.margin_pct is None else f"{kpi.margin_pct:.1f}%"
    cards = pn.Row(*[
        pn.Card(pn.pane.Markdown(f"## {value}"), title=label, collapsible=False)
        for label, value in [("Revenue", f"{kpi.revenue:,.0f}"), ("Profit", f"{kpi.profit:,.0f}"),
                             ("Orders", f"{kpi.orders:,}"), ("Units", f"{kpi.quantity:,.0f}"), ("Margin", margin)]
    ])
    if data.empty:
        return pn.Column(cards, pn.pane.Alert("No orders match the filters.", alert_type="warning"))
    monthly = monthly_trend(data)
    breakdown = aggregate(data, group.value)
    annual = annual_comparison(data)
    trend = px.line(monthly, x="Month", y=["Revenue", "Profit"], markers=True, title="Monthly performance", template="plotly_white", color_discrete_sequence=["#176B87", "#E09F3E"], labels={"value": "Amount", "variable": "Measure"})
    bars = px.bar(breakdown, x=group.value, y=["Revenue", "Profit"], barmode="group", title=f"Performance by {group.value}", template="plotly_white", color_discrete_sequence=["#176B87", "#E09F3E"], labels={"value": "Amount", "variable": "Measure"})
    return pn.Column(cards, pn.pane.Plotly(trend, height=360), pn.pane.Plotly(bars, height=360),
                     pn.pane.Markdown("### Annual comparison"),
                     pn.widgets.Tabulator(annual.assign(Year=annual.Year.astype(str)).round(2), disabled=True, show_index=False),
                     pn.pane.Markdown("### Detailed breakdown"),
                     pn.widgets.Tabulator(breakdown.round(2), disabled=True, show_index=False))


def export_report():
    data = selected()
    buffer = BytesIO()
    import pandas as pd
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        monthly_trend(data).to_excel(writer, sheet_name="Monthly", index=False)
        aggregate(data, group.value).to_excel(writer, sheet_name="Breakdown", index=False)
        annual_comparison(data).to_excel(writer, sheet_name="Annual", index=False)
    buffer.seek(0)
    return buffer


template = pn.template.FastListTemplate(
    title="Sales Intelligence",
    sidebar=[pn.pane.Markdown("### Filters\nLeave selections empty to include all values."), years, regions,
             categories, group, pn.widgets.FileDownload(callback=export_report, filename="sales_report.xlsx", label="Export report")],
    main=[pn.pane.Markdown("Order-line analytics • amounts in source currency"), dashboard],
    accent_base_color="#176B87",
    header_background="#16394A",
)
template.servable()
