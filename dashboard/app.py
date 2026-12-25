
from pathlib import Path
import json
import html
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="??",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- DESIGN SYSTEM --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg: #080d19;
    --panel: #111a2b;
    --panel2: #162238;
    --border: #253650;
    --muted: #91a2bd;
    --text: #edf3ff;
    --cyan: #50d9e8;
    --blue: #648cff;
    --green: #38d9a9;
    --red: #ff7185;
    --purple: #a78bfa;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background:
      radial-gradient(ellipse at 75% 0%, rgba(60,91,160,.15), transparent 35%),
      var(--bg);
    color: var(--text);
}
header[data-testid="stHeader"] {
    background: rgba(8,13,25,.85);
}
[data-testid="stSidebar"] {
    background: #0c1424;
    border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * {
    color: var(--text);
}
.block-container {
    padding-top: 1.8rem;
    padding-bottom: 3rem;
    max-width: 1600px;
}
h1, h2, h3 {
    font-family: 'Space Grotesk', sans-serif !important;
    color: var(--text) !important;
}
p, label, span {
    color: inherit;
}
.hero {
    background: linear-gradient(115deg, #14243d 0%, #172e4c 48%, #28234d 100%);
    border: 1px solid #30476b;
    border-radius: 22px;
    padding: 30px 34px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
}
.hero:after {
    content: '?';
    position: absolute;
    right: 55px;
    top: -40px;
    font-size: 190px;
    color: rgba(255,255,255,.045);
}
.hero-kicker {
    color: #65dbea;
    letter-spacing: 2.5px;
    font-size: 11px;
    font-weight: 700;
}
.hero h1 {
    font-size: 36px;
    margin: 8px 0 4px 0;
    color: white !important;
}
.hero p {
    color: #b9c9e5;
    margin: 0;
    font-size: 14px;
}
.section-kicker {
    color: var(--cyan);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-size: 10px;
    font-weight: 700;
    margin-bottom: 5px;
}
.metric-card {
    background: linear-gradient(145deg, #142039, #101a2c);
    border: 1px solid #293c5d;
    border-radius: 16px;
    padding: 18px 19px;
    min-height: 118px;
}
.metric-label {
    color: #9aacc8;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .4px;
}
.metric-value {
    font-family: 'Space Grotesk', sans-serif;
    color: #f4f7ff;
    font-size: 27px;
    font-weight: 700;
    margin-top: 9px;
}
.metric-note {
    color: #8ea2c1;
    font-size: 11px;
    margin-top: 4px;
}
.panel {
    background: #111b2d;
    border: 1px solid #263954;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
}
.insight {
    background: linear-gradient(110deg, rgba(80,217,232,.10), rgba(100,140,255,.08));
    border: 1px solid #2c526c;
    border-radius: 14px;
    padding: 15px 18px;
    margin: 10px 0 18px 0;
}
.insight-title {
    color: #65dbea;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 5px;
}
.insight p {
    color: #d5e3f8;
    margin: 0;
    font-size: 13px;
}
div[data-testid="stPlotlyChart"] {
    background: #111b2d;
    border: 1px solid #263954;
    border-radius: 16px;
    padding: 8px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #293b59;
    border-radius: 12px;
}
.stButton button, .stDownloadButton button {
    background: linear-gradient(100deg, #267e9e, #5554b7);
    color: white;
    border: 0;
    border-radius: 9px;
    font-weight: 650;
}
.stButton button:hover, .stDownloadButton button:hover {
    border: 1px solid #65dbea;
    color: white;
}
hr {
    border-color: #263954;
}
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)

px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = [
    "#50d9e8", "#648cff", "#38d9a9",
    "#a78bfa", "#ff7185", "#f6bd60"
]

# -------------------- DATA --------------------

@st.cache_data(show_spinner="Loading Zippto analytics...")
def load_data():
    orders = pd.read_csv(ROOT / "dashboard" / "data" / "deployment_orders.csv.gz")
    refunds = pd.read_csv(ROOT / "dashboard" / "data" / "deployment_refunds.csv.gz")
    assignments = pd.read_csv(ROOT / "dashboard" / "data" / "deployment_assignments.csv.gz")
    costs = pd.read_csv(ROOT / "dashboard" / "data" / "deployment_costs.csv.gz")

    orders["created_at_ist"] = pd.to_datetime(orders["created_at_ist"])
    orders["order_date_ist"] = pd.to_datetime(orders["order_date_ist"])
    orders["week_start"] = pd.to_datetime(orders["week_start"])
    orders["hour_ist"] = pd.to_numeric(orders["hour_ist"])
    orders["is_night"] = orders["is_night"].astype(bool)

    refunds["parent_order_id"] = refunds["parent_order_id"].astype(str)
    refund_map = (
        refunds.groupby("parent_order_id")["gmv"]
        .sum().rename("refund_gmv")
    )
    orders["order_id"] = orders["order_id"].astype(str)
    orders = orders.join(
        refund_map, on="order_id"
    )
    orders["refund_gmv"] = orders["refund_gmv"].fillna(0)

    # Refunds are attributed to the original delivered order.
    orders["net_gmv"] = orders["gmv"] + orders["refund_gmv"]

    # Rider cost by hour.
    orders["rider_cost"] = orders["hour_ist"].map(
        lambda h: 58 if h <= 3 else 42 if h <= 5 or h >= 22 else 34
    )

    # Night fixed cost: allocate each store-night cost over ALL
    # delivered night orders for that store/date before dashboard filters.
    costs["night_date"] = pd.to_datetime(costs["night_date"])
    store_day_orders = (
        orders[orders["is_night"]]
        .groupby(["store_id", "order_date_ist"])
        .size().rename("store_day_order_count")
        .reset_index()
    )
    costs = costs.merge(
        store_day_orders,
        left_on=["store_id", "night_date"],
        right_on=["store_id", "order_date_ist"],
        how="left"
    )
    costs["store_day_order_count"] = costs["store_day_order_count"].fillna(0)
    costs["fixed_cost_per_order"] = (
        costs["fixed_cost"] /
        costs["store_day_order_count"].replace(0, pd.NA)
    ).fillna(0)

    orders = orders.merge(
        costs[["store_id", "night_date", "fixed_cost_per_order"]],
        left_on=["store_id", "order_date_ist"],
        right_on=["store_id", "night_date"],
        how="left"
    )
    orders["fixed_cost_per_order"] = orders["fixed_cost_per_order"].fillna(0)
    orders.loc[~orders["is_night"], "fixed_cost_per_order"] = 0

    # Variable contribution after refunds, discount, rider and packaging.
    orders["net_revenue"] = (
        0.22 * (orders["gmv"] + orders["refund_gmv"] - orders["discount"])
        + orders["delivery_fee"]
    )
    orders["variable_contribution"] = (
        orders["net_revenue"] - orders["rider_cost"] - 7
    )
    orders["contribution"] = (
        orders["variable_contribution"] - orders["fixed_cost_per_order"]
    )

    orders["on_time"] = (
        orders["delivered_minutes"] <= orders["promised_minutes"]
    )
    orders["hour_band"] = orders["hour_ist"].apply(
        lambda h: "Night (00?03)" if h <= 3
        else "Early (04?07)" if h <= 7
        else "Day (08?17)" if h <= 17
        else "Evening (18?21)" if h <= 21
        else "Late (22?23)"
    )

    orders = orders.merge(
        assignments[["customer_id", "experiment_group"]],
        on="customer_id", how="left"
    )
    orders["experiment_group"] = orders["experiment_group"].fillna("unassigned")

    return orders, costs


orders, cost_data = load_data()

# -------------------- GLOBAL FILTERS --------------------

st.sidebar.markdown("""
<div style="padding:8px 0 18px 0">
<div style="font-size:11px;letter-spacing:2px;color:#50d9e8;font-weight:700">ZIP P T O</div>
<div style="font-family:Space Grotesk;font-size:23px;font-weight:700">Night Owl</div>
<div style="font-size:11px;color:#91a2bd">ANALYTICS PLATFORM</div>
</div>
""", unsafe_allow_html=True)

pages = [
    "Overview", "Profitability", "City Intelligence",
    "Hourly Analytics", "Experiment Lab",
    "Customer Insights", "Data Explorer"
]
page = st.sidebar.radio("WORKSPACE", pages, index=0)

st.sidebar.divider()
st.sidebar.markdown("**GLOBAL FILTERS**")

all_cities = sorted(orders["city"].dropna().unique().tolist())
all_weeks = sorted(orders["week_start"].dropna().unique())
all_hours = list(range(24))
all_groups = sorted(orders["experiment_group"].dropna().unique().tolist())

selected_cities = st.sidebar.multiselect("Cities", all_cities, default=all_cities)
selected_weeks = st.sidebar.multiselect("Weeks", all_weeks, default=all_weeks,
    format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y"))
selected_hours = st.sidebar.slider("Hour range (IST)", 0, 23, (0, 23))
selected_groups = st.sidebar.multiselect("Experiment group", all_groups, default=all_groups)

filtered = orders[
    orders["city"].isin(selected_cities)
    & orders["week_start"].isin(selected_weeks)
    & orders["hour_ist"].between(selected_hours[0], selected_hours[1])
    & orders["experiment_group"].isin(selected_groups)
].copy()

if not selected_cities or not selected_weeks or not selected_groups:
    st.warning("Select at least one city, week and experiment group.")
    st.stop()

if filtered.empty:
    st.warning("No orders match the selected filters.")
    st.stop()

st.sidebar.divider()
st.sidebar.caption(f"{len(filtered):,} orders in current view")
st.sidebar.caption("All timestamps: Asia/Kolkata")

# -------------------- HELPERS --------------------

def money(value):
    return f"?{value:,.2f}"

def pct(value):
    return f"{value:.2f}%"

def metric_card(label, value, note=""):
    st.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{html.escape(str(label))}</div>
      <div class="metric-value">{html.escape(str(value))}</div>
      <div class="metric-note">{html.escape(str(note))}</div>
    </div>
    """, unsafe_allow_html=True)

def section(kicker, heading, description=None):
    st.markdown(
        f'<div class="section-kicker">{html.escape(kicker)}</div>'
        f'<h2 style="margin-top:0">{html.escape(heading)}</h2>',
        unsafe_allow_html=True
    )
    if description:
        st.caption(description)

def chart_layout(fig, height=350):
    fig.update_layout(
        height=height,
        margin=dict(l=15, r=15, t=45, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans", color="#c6d4eb"),
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="rgba(145,162,189,.12)", zeroline=False)
    return fig

def insight(title, message):
    st.markdown(f"""
    <div class="insight">
      <div class="insight-title">{html.escape(title)}</div>
      <p>{html.escape(message)}</p>
    </div>
    """, unsafe_allow_html=True)

def kpi_row(df):
    night = df[df["is_night"]]
    day = df[~df["is_night"]]
    total_contribution = df["contribution"].sum()
    contribution_per_order = df["contribution"].mean()
    aov = df["gmv"].mean()
    on_time = df["on_time"].mean() * 100
    repeat_customers = (
        night.groupby("customer_id").size().ge(2).sum()
        if not night.empty else 0
    )
    night_customers = night["customer_id"].nunique()

    cols = st.columns(5)
    values = [
        ("DELIVERED ORDERS", f"{len(df):,}", "Current filter selection"),
        ("GROSS AOV", money(aov), "Average order GMV"),
        ("CONTRIBUTION / ORDER", money(contribution_per_order), "After variable + allocated fixed costs"),
        ("ON-TIME DELIVERY", pct(on_time), "Orders delivered within promise"),
        ("NIGHT REPEAT RATE",
         pct(repeat_customers / night_customers * 100) if night_customers else "?",
         "Night customers with 2+ orders")
    ]
    for col, item in zip(cols, values):
        with col:
            metric_card(*item)

# -------------------- HEADER --------------------

st.markdown(f"""
<div class="hero">
  <div class="hero-kicker">ZIP P T O &nbsp; / &nbsp; BUSINESS INTELLIGENCE</div>
  <h1>Night Owl Analytics</h1>
  <p>Midnight delivery performance, unit economics and experiment intelligence.</p>
</div>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="section-kicker">WORKSPACE / {html.escape(page.upper())}</div>',
    unsafe_allow_html=True
)

# -------------------- OVERVIEW --------------------

if page == "Overview":
    section("EXECUTIVE SNAPSHOT", "Business at a glance",
            "A live view of delivered orders under the selected filters.")
    kpi_row(filtered)

    night = filtered[filtered["is_night"]]
    day = filtered[~filtered["is_night"]]

    st.divider()
    left, right = st.columns([1.45, 1])
    with left:
        section("PERFORMANCE", "Order and GMV trends")
        trend = filtered.groupby("week_start").agg(
            orders=("order_id", "count"),
            gmv=("net_gmv", "sum")
        ).reset_index()
        fig = px.area(trend, x="week_start", y="orders",
                      markers=True, title="Weekly delivered orders")
        st.plotly_chart(chart_layout(fig), width="stretch")
    with right:
        section("DAY PART", "Night vs day")
        comp = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Orders": [len(night), len(day)],
            "AOV": [night["gmv"].mean() if len(night) else 0,
                    day["gmv"].mean() if len(day) else 0],
            "Contribution / order": [
                night["contribution"].mean() if len(night) else 0,
                day["contribution"].mean() if len(day) else 0
            ]
        })
        fig = px.bar(comp, x="Period", y="Orders", color="Period",
                     title="Delivered order mix")
        st.plotly_chart(chart_layout(fig), width="stretch")
        st.dataframe(comp.round(2), hide_index=True, width="stretch")

    st.divider()
    left, right = st.columns(2)
    with left:
        section("CITY MIX", "Orders by city")
        city = filtered.groupby("city").agg(
            orders=("order_id", "count")
        ).reset_index().sort_values("orders", ascending=False)
        fig = px.bar(city, x="city", y="orders", color="city",
                     title="Delivered orders by city")
        st.plotly_chart(chart_layout(fig, 310), width="stretch")
    with right:
        section("DELIVERY QUALITY", "On-time performance")
        quality = filtered.groupby("hour_band")["on_time"].mean().mul(100).reset_index(name="on_time_pct")
        fig = px.bar(quality, x="hour_band", y="on_time_pct",
                     title="On-time rate by time band")
        st.plotly_chart(chart_layout(fig, 310), width="stretch")

    night_margin = night["contribution"].mean() if len(night) else 0
    if night_margin < 0:
        insight("EXECUTIVE ALERT",
                f"Night contribution is {money(night_margin)} per order in the current view. Review city-level economics before scaling free delivery.")

# -------------------- PROFITABILITY --------------------

elif page == "Profitability":
    section("UNIT ECONOMICS", "Profitability command centre",
            "Contribution is calculated after refunds, discounts, rider cost, packaging and allocated night-store fixed cost.")
    kpi_row(filtered)

    night = filtered[filtered["is_night"]]
    day = filtered[~filtered["is_night"]]

    st.divider()
    left, right = st.columns(2)
    with left:
        section("CONTRIBUTION", "Night vs day economics")
        comp = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Contribution / order": [
                night["contribution"].mean() if len(night) else 0,
                day["contribution"].mean() if len(day) else 0
            ]
        })
        fig = px.bar(comp, x="Period", y="Contribution / order",
                     color="Period", title="Contribution per delivered order")
        fig.add_hline(y=0, line_dash="dash", line_color="#ff7185")
        st.plotly_chart(chart_layout(fig), width="stretch")
    with right:
        section("COST STRUCTURE", "Night contribution components")
        if len(night):
            components = pd.DataFrame({
                "Component": ["Net revenue", "Rider + packaging", "Store fixed cost"],
                "Amount": [
                    night["net_revenue"].sum(),
                    -(night["rider_cost"].sum() + 7 * len(night)),
                    -night["fixed_cost_per_order"].sum()
                ]
            })
            fig = px.bar(components, x="Component", y="Amount",
                         color="Component", title="Night contribution components")
            st.plotly_chart(chart_layout(fig), width="stretch")

    st.divider()
    section("CITY ECONOMICS", "Where is night delivery losing money?")
    city = filtered[filtered["is_night"]].groupby("city").agg(
        orders=("order_id", "count"),
        variable_contribution=("variable_contribution", "sum"),
        fixed_cost=("fixed_cost_per_order", "sum"),
        contribution=("contribution", "sum"),
        contribution_per_order=("contribution", "mean")
    ).reset_index().sort_values("contribution_per_order")
    if not city.empty:
        fig = px.bar(city, x="city", y="contribution_per_order",
                     color="contribution_per_order",
                     color_continuous_scale="RdYlGn",
                     title="Night contribution per order by city")
        fig.add_hline(y=0, line_dash="dash", line_color="#ff7185")
        st.plotly_chart(chart_layout(fig), width="stretch")
        st.dataframe(city.round(2), hide_index=True, width="stretch")
    else:
        st.info("No night orders in the selected filters.")

    section("ORDER-LEVEL ECONOMICS", "Contribution distribution")
    fig = px.histogram(filtered, x="contribution", color="is_night",
                       nbins=45, barmode="overlay",
                       title="Distribution of order contribution")
    st.plotly_chart(chart_layout(fig), width="stretch")

# -------------------- CITY INTELLIGENCE --------------------

elif page == "City Intelligence":
    section("GEOGRAPHIC PERFORMANCE", "City intelligence",
            "Compare demand, delivery quality and profitability across operating cities.")
    city = filtered.groupby("city").agg(
        orders=("order_id", "count"),
        net_gmv=("net_gmv", "sum"),
        aov=("gmv", "mean"),
        on_time_pct=("on_time", "mean"),
        contribution=("contribution", "sum"),
        contribution_per_order=("contribution", "mean")
    ).reset_index()
    city["on_time_pct"] *= 100
    cols = st.columns(len(city))
    for col, (_, r) in zip(cols, city.iterrows()):
        with col:
            metric_card(r["city"], f'{int(r["orders"]):,} orders',
                        f'Contribution/order: {money(r["contribution_per_order"])}')

    st.divider()
    left, right = st.columns(2)
    with left:
        section("DEMAND", "Net GMV by city")
        fig = px.bar(city.sort_values("net_gmv"), x="net_gmv", y="city",
                     orientation="h", color="net_gmv",
                     title="Net GMV")
        st.plotly_chart(chart_layout(fig), width="stretch")
    with right:
        section("QUALITY", "On-time delivery by city")
        fig = px.bar(city, x="city", y="on_time_pct", color="city",
                     title="On-time delivery (%)")
        st.plotly_chart(chart_layout(fig), width="stretch")

    section("CITY COMPARISON", "Select a city to drill down")
    chosen_city = st.selectbox("City detail", sorted(filtered["city"].unique()))
    detail = filtered[filtered["city"] == chosen_city]
    night_detail = detail[detail["is_night"]]
    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("ORDERS", f"{len(detail):,}")
    with c2: metric_card("NET GMV", money(detail["net_gmv"].sum()))
    with c3: metric_card("AOV", money(detail["gmv"].mean()))
    with c4: metric_card("NIGHT MARGIN / ORDER",
                         money(night_detail["contribution"].mean()) if len(night_detail) else "?")

    weekly = detail.groupby("week_start").size().reset_index(name="orders")
    fig = px.line(weekly, x="week_start", y="orders", markers=True,
                  title=f"{chosen_city}: weekly delivered orders")
    st.plotly_chart(chart_layout(fig), width="stretch")
    st.dataframe(city.round(2), hide_index=True, width="stretch")

# -------------------- HOURLY ANALYTICS --------------------

elif page == "Hourly Analytics":
    section("TIME INTELLIGENCE", "Hourly demand and performance",
            "Explore demand patterns across the full 24-hour operating day.")
    hourly = filtered.groupby("hour_ist").agg(
        orders=("order_id", "count"),
        aov=("gmv", "mean"),
        contribution=("contribution", "mean"),
        on_time=("on_time", "mean")
    ).reset_index()
    hourly["on_time"] *= 100

    a, b, c = st.columns(3)
    with a: metric_card("BUSIEST HOUR", f'{int(hourly.loc[hourly.orders.idxmax(), "hour_ist"]):02d}:00')
    with b: metric_card("PEAK ORDERS", f'{int(hourly["orders"].max()):,}')
    with c: metric_card("HOURS IN VIEW", f'{len(hourly):,}')

    st.divider()
    left, right = st.columns(2)
    with left:
        section("DEMAND CURVE", "Orders by hour")
        fig = px.area(hourly, x="hour_ist", y="orders", markers=True,
                      title="Hourly delivered orders")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(chart_layout(fig, 370), width="stretch")
    with right:
        section("UNIT ECONOMICS", "Contribution by hour")
        fig = px.bar(hourly, x="hour_ist", y="contribution",
                     color="contribution", color_continuous_scale="RdYlGn",
                     title="Average contribution per order")
        fig.add_hline(y=0, line_dash="dash", line_color="#ff7185")
        fig.update_xaxes(dtick=1)
        st.plotly_chart(chart_layout(fig, 370), width="stretch")

    section("DELIVERY EXPERIENCE", "AOV and on-time rate by hour")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hourly["hour_ist"], y=hourly["aov"],
                             name="AOV", mode="lines+markers"))
    fig.add_trace(go.Scatter(x=hourly["hour_ist"], y=hourly["on_time"],
                             name="On-time %", mode="lines+markers",
                             yaxis="y2"))
    fig.update_layout(
        title="Hourly AOV and on-time delivery",
        yaxis=dict(title="AOV (?)"),
        yaxis2=dict(title="On-time (%)", overlaying="y", side="right")
    )
    st.plotly_chart(chart_layout(fig, 390), width="stretch")
    st.dataframe(hourly.round(2), hide_index=True, width="stretch")

# -------------------- EXPERIMENT LAB --------------------

elif page == "Experiment Lab":
    section("CONTROLLED EXPERIMENT", "Free delivery experiment lab",
            "Compare customer behaviour and unit economics between control and free-delivery groups.")

    with open(REPORTS / "experiment_statistical_results.json", encoding="utf-8") as f:
        stats = json.load(f)
    groups = pd.read_csv(REPORTS / "experiment_group_summary.csv")
    weekly = pd.read_csv(REPORTS / "experiment_weekly_statistical.csv")
    weekly["week_start"] = pd.to_datetime(weekly["week_start"])

    lift = stats["night_order_frequency_lift_pct"]
    conv = stats["night_conversion"]
    contrib = stats["contribution_per_assigned_user"]
    a, b, c, d = st.columns(4)
    with a: metric_card("NIGHT FREQUENCY LIFT", f"+{lift:.2f}%", "Free delivery vs control")
    with b: metric_card("NIGHT CONVERSION CHANGE",
                         f'{conv["difference"]*100:+.2f} pp', "Not statistically significant")
    with c: metric_card("CONTRIBUTION / USER",
                         money(contrib["difference"]), "Treatment minus control")
    with d: metric_card("RANDOMIZATION P-VALUE",
                         f'{stats["randomization_city"]["p_value"]:.3f}', "City balance check")

    st.divider()
    left, right = st.columns(2)
    with left:
        section("CUSTOMER BEHAVIOUR", "Night orders per assigned user")
        fig = px.bar(groups, x="experiment_group",
                     y="avg_night_orders_per_user", color="experiment_group",
                     title="Average night orders per assigned user")
        st.plotly_chart(chart_layout(fig), width="stretch")
    with right:
        section("CONVERSION", "Night conversion rate")
        fig = px.bar(groups, x="experiment_group",
                     y="night_conversion_rate", color="experiment_group",
                     title="Night conversion (%)")
        st.plotly_chart(chart_layout(fig), width="stretch")

    section("NOVELTY EFFECT", "Weekly frequency lift")
    fig = px.line(weekly, x="week_start", y="lift_pct", markers=True,
                  title="Weekly night-order frequency lift (%)")
    fig.add_hline(y=0, line_dash="dash", line_color="#ff7185")
    st.plotly_chart(chart_layout(fig), width="stretch")

    section("STATISTICAL EVIDENCE", "Confidence intervals and significance")
    rows = [
        ["Night conversion difference (pp)",
         conv["difference"]*100, conv["ci_95"][0]*100,
         conv["ci_95"][1]*100, conv["p_value"]],
        ["Overall conversion difference (pp)",
         stats["overall_conversion"]["difference"]*100,
         stats["overall_conversion"]["ci_95_lower"]*100,
         stats["overall_conversion"]["ci_95_upper"]*100, None],
        ["Night AOV difference (?)",
         stats["night_aov_customer_level"]["difference"],
         stats["night_aov_customer_level"]["ci_95_lower"],
         stats["night_aov_customer_level"]["ci_95_upper"], None],
        ["Contribution per assigned user (?)",
         contrib["difference"], contrib["ci_95_lower"],
         contrib["ci_95_upper"], None]
    ]
    stat_table = pd.DataFrame(rows, columns=[
        "Metric", "Difference", "95% CI lower", "95% CI upper", "P-value"
    ])
    st.dataframe(stat_table.round(4), hide_index=True, width="stretch")

    insight("INTERPRETATION",
            "Free delivery increased night-order frequency by 14.85%, but did not produce a statistically significant night-conversion improvement. Contribution per assigned user was lower in the treatment group. Higher order frequency alone does not establish profitability.")

    st.dataframe(groups.round(4), hide_index=True, width="stretch")

# -------------------- CUSTOMER INSIGHTS --------------------

elif page == "Customer Insights":
    section("CUSTOMER INTELLIGENCE", "Retention and repeat behaviour",
            "Understand customer frequency, repeat usage and night adoption.")
    night = filtered[filtered["is_night"]]
    customer_orders = filtered.groupby("customer_id").agg(
        total_orders=("order_id", "count"),
        night_orders=("is_night", "sum"),
        net_gmv=("net_gmv", "sum")
    ).reset_index()

    repeat = customer_orders["total_orders"].ge(2).sum()
    total_customers = customer_orders["customer_id"].nunique()
    night_counts = night.groupby("customer_id").size()
    night_repeat = night_counts.ge(2).sum()
    night_customers = len(night_counts)

    a, b, c, d = st.columns(4)
    with a: metric_card("ACTIVE CUSTOMERS", f"{total_customers:,}")
    with b: metric_card("REPEAT CUSTOMERS", f"{repeat:,}")
    with c: metric_card("REPEAT RATE",
                         pct(repeat / total_customers * 100) if total_customers else "?")
    with d: metric_card("NIGHT REPEAT RATE",
                         pct(night_repeat / night_customers * 100) if night_customers else "?")

    st.divider()
    left, right = st.columns(2)
    with left:
        section("FREQUENCY", "Orders per customer")
        fig = px.histogram(customer_orders, x="total_orders", nbins=30,
                           title="Customer order frequency")
        st.plotly_chart(chart_layout(fig), width="stretch")
    with right:
        section("NIGHT ADOPTION", "Night orders per night customer")
        if not night_counts.empty:
            night_freq = night_counts.value_counts().sort_index().reset_index()
            night_freq.columns = ["night_orders", "customers"]
            fig = px.bar(night_freq, x="night_orders", y="customers",
                         title="Night order frequency distribution")
            st.plotly_chart(chart_layout(fig), width="stretch")
        else:
            st.info("No night orders in current filters.")

    section("CUSTOMER VALUE", "Highest net GMV customers")
    top = customer_orders.sort_values("net_gmv", ascending=False).head(20)
    top_display = top.drop(columns=["customer_id"]).copy()
    top_display.insert(0, "customer", [
        f"Customer {i}" for i in range(1, len(top_display) + 1)
    ])
    st.dataframe(top_display, hide_index=True, width="stretch")

    csv = customer_orders.drop(columns=["customer_id"]).to_csv(index=False).encode("utf-8")
    st.download_button("Download customer summary", csv,
                       "zippto_customer_summary.csv", "text/csv")

# -------------------- DATA EXPLORER --------------------

elif page == "Data Explorer":
    section("DATA WORKSPACE", "Order-level data explorer",
            "Search, inspect, sort and export the orders in the current filter selection.")

    search = st.text_input("Search city or experiment group")
    view = filtered.copy()
    if search.strip():
        term = search.strip().lower()
        mask = (
            view["city"].astype(str).str.lower().str.contains(term, na=False)
            | view["experiment_group"].astype(str).str.lower().str.contains(term, na=False)
        )
        view = view[mask]

    min_margin, max_margin = st.slider(
        "Contribution per order range (?)",
        float(filtered["contribution"].min()),
        float(filtered["contribution"].max()),
        (float(filtered["contribution"].min()),
         float(filtered["contribution"].max()))
    )
    view = view[view["contribution"].between(min_margin, max_margin)]

    a, b, c = st.columns(3)
    with a: metric_card("MATCHING ORDERS", f"{len(view):,}")
    with b: metric_card("TOTAL NET GMV", money(view["net_gmv"].sum()))
    with c: metric_card("AVG CONTRIBUTION", money(view["contribution"].mean()) if len(view) else "?")

    columns = [
        "city", "created_at_ist", "hour_ist", "is_night",
        "experiment_group", "gmv", "refund_gmv",
        "delivery_fee", "contribution", "on_time"
    ]
    st.dataframe(
        view[columns].sort_values("created_at_ist", ascending=False),
        hide_index=True, width="stretch", height=520
    )

    st.download_button(
        "Download filtered orders CSV",
        view.drop(columns=["order_id", "customer_id", "store_id"], errors="ignore").to_csv(index=False).encode("utf-8"),
        "zippto_filtered_orders.csv",
        "text/csv"
    )

    st.download_button(
        "Download current summary CSV",
        view.groupby("city").agg(
            orders=("order_id", "count"),
            net_gmv=("net_gmv", "sum"),
            contribution=("contribution", "sum"),
            contribution_per_order=("contribution", "mean")
        ).reset_index().to_csv(index=False).encode("utf-8"),
        "zippto_city_summary.csv",
        "text/csv"
    )

# -------------------- FOOTER --------------------

st.divider()
st.markdown("""
<div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;
color:#788ba9;font-size:11px;padding:4px 2px">
<span>ZIP P T O ? NIGHT OWL ANALYTICS</span>
<span>Decision intelligence ? IST ? Delivered orders</span>
<span>Built with Python, Streamlit and Plotly</span>
</div>
""", unsafe_allow_html=True)
