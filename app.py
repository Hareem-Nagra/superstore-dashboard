import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html
from dash.dependencies import Input,Output
# Load dataset
df = pd.read_csv("train.csv")

# Convert date column
df["Order Date"] = pd.to_datetime(df["Order Date"],format="%d/%m/%Y")
regions=df["Region"].unique()
# Aggregate sales
sales_trend = df.groupby("Order Date")["Sales"].sum().reset_index()

# Create chart
fig_sales_trend = px.line(
    sales_trend,
    x="Order Date",
    y="Sales",
    title="Sales Over Time",template="simple_white",color_discrete_sequence=["mediumturquoise"]
)

#SALES BY CATEGORY
sales_category=df.groupby("Category")["Sales"].sum().reset_index()
fig_sales_category=px.bar(sales_category,x='Category',y='Sales',title='Sales by Category',template="simple_white",color="Category",color_discrete_sequence=["silver","turquoise","plum"])

# TOTAL SALES
total_sales=df['Sales'].sum()
#TOTAL UNIQUE ORDERS
total_orders=df["Order ID"].nunique()
#TOTAL CUSTOMERS
total_customers = df["Customer ID"].nunique()
#AVERAGE ORDER VALUE
avg_order_value = total_sales / total_orders
kpi_style={
    "width": "22%",
    "display": "inline-block",
    "border": "1px solid #ddd",
    "borderRadius": "8px",
    "padding": "15px",
    "marginRight": "10px",
    "backgroundColor": "#f9f9f9",
    "textAlign": "center"
}
# SALES BY SUBCATEGORY
sales_sub = df.groupby("Sub-Category")["Sales"].sum().reset_index()
sales_sub=sales_sub.sort_values(by="Sales",ascending=True)
fig_subc = px.bar(
    sales_sub,
    x="Sales",
    y="Sub-Category",
    orientation="h",
    title="Sales by Sub-Category",template="simple_white",color_discrete_sequence=["mediumturquoise"]
)
# SALES BY SEGMENT
sales_segment = df.groupby("Segment")["Sales"].sum().reset_index()

fig_segment = px.pie(
    sales_segment,
    names="Segment",
    values="Sales",
    title="Sales by Segment",color_discrete_sequence=["pink","yellowgreen","orange"]
)
# Create Dash app
app = Dash(__name__)
chart_style = {
    "width": "48%",
    "display": "inline-block",
    "verticalAlign": "top"
}
@app.callback(
    [
        Output("sales_trend_chart", "figure"),
        Output("sales_category_chart", "figure"),
        Output("sales_subcategory_chart", "figure"),
        Output("sales_segment_chart", "figure"),
        Output("kpi_total_sales", "children"),
        Output("kpi_total_orders", "children"),
        Output("kpi_total_customers", "children"),
        Output("kpi_avg_order", "children"),
    ],
    Input("region_dropdown", "value")
)
def update_dashboard(selected_region):

    # 🔹 Filter data
    filtered_df = df[df["Region"] == selected_region]
    if selected_region == "All":
        filtered_df = df
    else:
        filtered_df = df[df["Region"] == selected_region]




    # 🔹 KPI calculations
    total_sales = filtered_df["Sales"].sum()
    total_orders = filtered_df["Order ID"].nunique()
    total_customers = filtered_df["Customer ID"].nunique()
    avg_order_value = total_sales / total_orders if total_orders != 0 else 0

    # 🔹 Sales trend
    sales_trend = filtered_df.groupby("Order Date")["Sales"].sum().reset_index()
    fig1 = px.line(
        sales_trend,
        x="Order Date",
        y="Sales",
        title=f"Sales Over Time ({selected_region})",
        template="simple_white",
        color_discrete_sequence=["mediumturquoise"]
    )
    fig1.update_layout(height=350)

    # 🔹 Sales by category
    sales_category = filtered_df.groupby("Category")["Sales"].sum().reset_index()
    fig2 = px.bar(
        sales_category,
        x="Category",
        y="Sales",
        title="Sales by Category",
        template="simple_white",
        color="Category",
        color_discrete_sequence=["silver", "turquoise", "plum"]
    )
    fig2.update_layout(height=350)

    # 🔹 Sales by subcategory
    sales_sub = filtered_df.groupby("Sub-Category")["Sales"].sum().reset_index()
    sales_sub = sales_sub.sort_values(by="Sales", ascending=True)

    fig3 = px.bar(
        sales_sub,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        title="Sales by Sub-Category",
        template="simple_white",
        color_discrete_sequence=["mediumturquoise"]
    )
    fig3.update_layout(height=350)

    # 🔹 Sales by segment
    sales_segment = filtered_df.groupby("Segment")["Sales"].sum().reset_index()
    fig4 = px.pie(
        sales_segment,
        names="Segment",
        values="Sales",
        title="Sales by Segment",
        color_discrete_sequence=["pink", "yellowgreen", "orange"]
    )
    fig4.update_layout(height=350)

    # 🔹 Return everything
    return (
        fig1,
        fig2,
        fig3,
        fig4,
        f"${total_sales:,.0f}",
        f"{total_orders}",
        f"{total_customers}",
        f"${avg_order_value:,.2f}"
    )



app.layout = html.Div([
    html.H1("Sales Dashboard", style={"textAlign": "left"}),
dcc.Dropdown(
    id="region_dropdown",
    options=[{"label": "All Regions", "value": "All"}] +
            [{"label": r, "value": r} for r in regions],
    value="All",   # 👈 default
    clearable=False,
    style={"width": "300px", "marginBottom": "20px"}
),
html.Div([

    html.Div([
        html.H4("Total Sales"),
        html.H2(id="kpi_total_sales")
    ], style=kpi_style),
    html.Div([
        html.H4("Total Orders"),
        html.H2(id="kpi_total_orders")
    ], style=kpi_style),

    html.Div([
        html.H4("Total Customers"),
        html.H2(id="kpi_total_customers")
    ], style=kpi_style),
html.Div([
        html.H4("Avg Order Value"),
        html.H2(id="kpi_avg_order")
    ], style=kpi_style)]),
html.Div([
dcc.Graph(
        id="sales_trend_chart",
        figure=fig_sales_trend,style=chart_style
    ),
dcc.Graph(
        id="sales_category_chart",
        figure=fig_sales_category,style=chart_style
    )]),

html.Div([
dcc.Graph(
        id="sales_subcategory_chart",
        figure=fig_subc,style=chart_style
    ),
dcc.Graph(
        id="sales_segment_chart",
        figure=fig_segment,style=chart_style
    )])
    ])

fig_sales_trend.update_layout(height=350)
fig_sales_category.update_layout(height=350)
fig_subc.update_layout(height=350)
fig_segment.update_layout(height=350)

server = app.server

if __name__ == "__main__":
    app.run_server(host="0.0.0.0", port=8050)