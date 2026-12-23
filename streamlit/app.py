import streamlit as st
from database import run_query
import queries
from utils import (
    AMBER,
    CORAL_RED,
    CYAN,
    EMERALD,
    ORANGE,
    apply_custom_theme,
    card_header,
    format_currency,
    format_int,
    kpi_card,
    plot_bar,
    plot_histogram,
    plot_line,
    plot_pie,
    render_main_header,
    render_section_title,
)

# Page setup
st.set_page_config(
    page_title="E-Commerce Performance Analytics",
    page_icon="🛒",
    layout="wide",
)

# Apply the midnight-blue look and feel
apply_custom_theme()

# ================= SIDEBAR =================
st.sidebar.markdown(
    """
    <div style="text-align: center; padding-top: 6px;">
        <h2 style="margin-bottom: 2px; color: #F8FAFC;">🛒 E-Commerce</h2>
        <div style="font-size: 1.05rem; font-weight: 600; color: #E2E8F0;">Performance Analytics</div>
        <div class="sidebar-glow-line"></div>
    </div>
    """,
    unsafe_allow_html=True,
)

section = st.sidebar.radio(
    "Navigate Dashboard:",
    [
        "📊  1. Business Overview",
        "💰  2. Sales Analysis",
        "👥  3. Customer Analysis",
        "🏪  4. Seller & Product Analysis",
        "🚚  5. Delivery Analysis",
        "⭐  6. Customer Experience",
    ],
)

st.sidebar.divider()

with st.sidebar.container(border=True):
    card_header("🧩", "Project Stack")
    st.markdown(
        "• Python & Pandas\n"
        "• MySQL + SQLAlchemy\n"
        "• SciPy Statistics\n"
        "• Plotly & Streamlit"
    )

# ================= TOP HEADER =================
render_main_header()

# ==========================================================
# SECTION 1: BUSINESS OVERVIEW
# ==========================================================
if section == "📊  1. Business Overview":
    render_section_title("📊", "Business Overview")

    kpi = run_query(queries.OVERVIEW_KPIS).iloc[0]
    sellers_count = run_query(queries.TOTAL_SELLERS).iloc[0]["total_sellers"]

    c1, c2, c3 = st.columns(3)
    with c1:
        kpi_card("Total Revenue (BRL)", format_currency(kpi["total_revenue"]))
    with c2:
        kpi_card("Total Orders", format_int(kpi["total_orders"]))
    with c3:
        kpi_card("Total Unique Customers", format_int(kpi["total_customers"]))

    c4, c5, c6 = st.columns(3)
    with c4:
        kpi_card("Total Sellers", format_int(sellers_count))
    with c5:
        kpi_card("Average Order Value", format_currency(kpi["avg_order_value"]))
    with c6:
        kpi_card("Average Review Score", f"{kpi['avg_review_score']} / 5.0 ⭐")

    st.write("")

    with st.container(border=True):
        card_header("📦", "Order Volume by Status")
        status_df = run_query(queries.ORDERS_BY_STATUS)
        st.plotly_chart(
            plot_bar(status_df, "order_status", "order_count", bar_color=CYAN, text_format=".3s"),
            width="stretch",
        )

    st.info(
        "**Key Business Insight:** Over 97% of all orders are successfully delivered, giving the platform a strong "
        "fulfillment baseline. Monitoring the small share of canceled and unavailable orders helps prevent revenue leakage."
    )

# ==========================================================
# SECTION 2: SALES ANALYSIS
# ==========================================================
elif section == "💰  2. Sales Analysis":
    render_section_title("💰", "Sales Analysis")

    # 1. Monthly Revenue Trend first (always shows full timeline)
    with st.container(border=True):
        card_header("📈", "Monthly Revenue Trend (Delivered Orders)")
        monthly_df = run_query(queries.MONTHLY_REVENUE)
        st.plotly_chart(plot_line(monthly_df, "order_month", "revenue", line_color=CYAN), width="stretch")

    # 2. Slider placed right above the charts & table it controls
    with st.container(border=True):
        top_n = st.slider("Select number of Top Categories, States & Products to view:", 5, 15, 10)

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            card_header("🏆", f"Top {top_n} Categories by Revenue")
            cat_df = run_query(queries.REVENUE_BY_CATEGORY).head(top_n)
            st.plotly_chart(
                plot_bar(cat_df, "revenue", "category", horizontal=True, bar_color=EMERALD, text_format=".2s"),
                width="stretch",
            )

    with col2:
        with st.container(border=True):
            card_header("🗺️", f"Top {top_n} States by Revenue")
            state_df = run_query(queries.SALES_BY_STATE).head(top_n)
            st.plotly_chart(
                plot_bar(state_df, "state", "revenue", bar_color=CYAN, text_format=".2s"),
                width="stretch",
            )

    with st.container(border=True):
        card_header("🛍️", f"Top {top_n} Selling Products")
        products_df = run_query(queries.TOP_SELLING_PRODUCTS).head(top_n).rename(columns={
            "product_id": "Product ID",
            "category": "Category",
            "units_sold": "Units Sold",
            "total_sales": "Total Sales (R$)",
        })
        st.dataframe(products_df, width="stretch", hide_index=True)

    st.info(
        "**Key Business Insight:** Revenue surged sharply during the November 2017 Black Friday season and stabilized "
        "at a higher baseline in 2018. One-Way ANOVA (p < 0.001) confirms customer spending differs significantly across categories."
    )

# ==========================================================
# SECTION 3: CUSTOMER ANALYSIS
# ==========================================================
elif section == "👥  3. Customer Analysis":
    render_section_title("👥", "Customer Analysis")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            card_header("🔁", "Repeat vs. New Customers")
            repeat_df = run_query(queries.REPEAT_VS_NEW)
            repeat_df["customer_type"] = repeat_df["is_repeat_customer"].map({
                0: "New / One-Time",
                1: "Repeat Customer",
            })
            repeat_colors = {"New / One-Time": CYAN, "Repeat Customer": EMERALD}
            st.plotly_chart(
                plot_pie(repeat_df, "customer_type", "customer_count", color_map=repeat_colors),
                width="stretch",
            )

    with col2:
        with st.container(border=True):
            card_header("📍", "Top 10 States by Customer Count")
            cust_state_df = run_query(queries.CUSTOMERS_BY_STATE).head(10)
            st.plotly_chart(
                plot_bar(cust_state_df, "state", "customer_count", bar_color=CYAN, text_format=".2s"),
                width="stretch",
            )

    with st.container(border=True):
        card_header("💳", "Customer Total Spending Distribution (<= R$ 2,000)")
        spend_df = run_query(queries.CUSTOMER_SPENDING)
        state_options = ["All States"] + sorted(spend_df["customer_state"].dropna().unique().tolist())
        selected_state = st.selectbox("Filter by State:", state_options)

        if selected_state != "All States":
            spend_df = spend_df[spend_df["customer_state"] == selected_state]

        st.plotly_chart(
            plot_histogram(spend_df, "customer_total_spending", nbins=40, bar_color=EMERALD),
            width="stretch",
        )

    with st.container(border=True):
        card_header("🌟", "Top 10 Customers by Spending (Above Platform Average)")
        top_cust_df = run_query(queries.TOP_CUSTOMERS).head(10).rename(columns={
            "customer_unique_id": "Customer Unique ID",
            "customer_state": "State",
            "customer_order_count": "Total Orders",
            "total_spending": "Total Spending (R$)",
            "avg_order_value": "Avg Order Value (R$)",
        })
        st.dataframe(top_cust_df, width="stretch", hide_index=True)

    st.warning(
        "**Key Business Insight:** Over 96% of customers purchase only once. Launching post-purchase loyalty points "
        "or repeat-buyer coupons represents the platform's biggest low-cost growth opportunity."
    )

# ==========================================================
# SECTION 4: SELLER & PRODUCT ANALYSIS
# ==========================================================
elif section == "🏪  4. Seller & Product Analysis":
    render_section_title("🏪", "Seller & Product Analysis")

    with st.container(border=True):
        top_n = st.slider("Select number of Top Sellers to view:", 5, 20, 10)

    sellers_df = run_query(queries.TOP_SELLERS).head(top_n)

    with st.container(border=True):
        card_header("🏅", f"Top {top_n} Sellers by Revenue (Colored by Avg Rating)")
        st.plotly_chart(
            plot_bar(sellers_df, "seller_id", "revenue", color_col="avg_rating", text_format=".2s"),
            width="stretch",
        )

    with st.container(border=True):
        card_header("📊", f"Top {top_n} Sellers Leaderboard")
        sellers_display = sellers_df.rename(columns={
            "seller_rank": "Rank",
            "seller_id": "Seller ID",
            "seller_order_count": "Orders",
            "seller_items_sold": "Items Sold",
            "revenue": "Total Revenue (R$)",
            "avg_rating": "Avg Rating",
        })
        st.dataframe(sellers_display, width="stretch", hide_index=True)

    with st.container(border=True):
        card_header("📦", "Top 15 Product Category Performance")
        cat_perf_df = run_query(queries.CATEGORY_PERFORMANCE).head(15).rename(columns={
            "category": "Category",
            "total_orders": "Total Orders",
            "items_sold": "Items Sold",
            "avg_price": "Avg Price (R$)",
            "total_sales": "Total Sales (R$)",
        })
        st.dataframe(cat_perf_df, width="stretch", hide_index=True)

    st.info(
        "**Key Business Insight:** Revenue is concentrated among high-performing sellers who maintain strong ratings "
        "(around 4.0+ stars). Supporting top sellers while auditing lower-rated high-volume partners protects platform trust."
    )

# ==========================================================
# SECTION 5: DELIVERY ANALYSIS
# ==========================================================
elif section == "🚚  5. Delivery Analysis":
    render_section_title("🚚", "Delivery Analysis")

    deliv_kpi = run_query(queries.DELIVERY_KPIS).iloc[0]

    c1, c2, c3 = st.columns(3)
    with c1:
        kpi_card("Average Delivery Time", f"{deliv_kpi['avg_delivery_days']} days")
    with c2:
        kpi_card("On-Time Order Rate", f"{deliv_kpi['ontime_rate_pct']}%")
    with c3:
        kpi_card("Delayed Order Rate", f"{deliv_kpi['delay_rate_pct']}%")

    st.write("")

    col1, col2 = st.columns(2)
    status_summary = run_query(queries.DELIVERY_STATUS_SUMMARY)
    delivery_colors = {"On-Time": EMERALD, "Delayed": CORAL_RED}

    with col1:
        with st.container(border=True):
            card_header("📦", "On-Time vs. Delayed Orders")
            st.plotly_chart(
                plot_pie(status_summary, "delivery_status", "total_orders", color_map=delivery_colors),
                width="stretch",
            )

    with col2:
        with st.container(border=True):
            card_header("⭐", "Delivery Status vs. Avg Review Score")
            st.plotly_chart(
                plot_bar(
                    status_summary,
                    "delivery_status",
                    "avg_review_score",
                    color_col="delivery_status",
                    color_map=delivery_colors,
                    text_format=".2f",
                ),
                width="stretch",
            )

    with st.container(border=True):
        card_header("🗺️", "Top 12 Slowest States by Avg Delivery Days")
        state_deliv = run_query(queries.DELIVERY_BY_STATE).head(12)
        st.plotly_chart(
            plot_bar(state_deliv, "state", "avg_delivery_days", bar_color=AMBER, text_format=".1f"),
            width="stretch",
        )

    st.warning(
        "**Key Business Insight:** Delayed deliveries cause average review scores to plunge from ~4.3 stars down to "
        "~2.6 stars (statistically proven via Welch's T-Test, p < 0.001). Improving logistics in slower states directly "
        "lifts customer satisfaction."
    )

# ==========================================================
# SECTION 6: CUSTOMER EXPERIENCE (Matches Your Screenshot)
# ==========================================================
elif section == "⭐  6. Customer Experience":
    render_section_title("⭐", "Customer Experience")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            card_header("📊", "Review Score Distribution (1–5 Stars)")
            rev_dist = run_query(queries.REVIEW_DISTRIBUTION)
            st.plotly_chart(
                plot_bar(rev_dist, "review_score", "review_count", bar_color=CYAN, text_format=".3s", height=430),
                width="stretch",
            )

    with col2:
        with st.container(border=True):
            st.markdown("**🏷️ View Categories by Rating:**")
            rating_view = st.radio(
                "View Categories by Rating",
                ["Lowest Rated (Bottom 10)", "Highest Rated (Top 10)"],
                horizontal=True,
                label_visibility="collapsed",
            )

        with st.container(border=True):
            cat_reviews = run_query(queries.REVIEWS_BY_CATEGORY)
            if rating_view == "Lowest Rated (Bottom 10)":
                shown_cats = cat_reviews.head(10)
                title_text = "Bottom 10 Categories by Avg Rating (100+ Reviews)"
                bar_col = CORAL_RED
            else:
                shown_cats = cat_reviews.tail(10).sort_values(by="avg_rating", ascending=False)
                title_text = "Top 10 Categories by Avg Rating (100+ Reviews)"
                bar_col = EMERALD

            card_header("📚", title_text)
            st.plotly_chart(
                plot_bar(
                    shown_cats,
                    "avg_rating",
                    "category",
                    horizontal=True,
                    bar_color=bar_col,
                    text_format=".2f",
                    height=315,
                ),
                width="stretch",
            )

    with st.container(border=True):
        card_header("🚨", "How Delivery Delay Severity Reduces Review Score")
        delay_df = run_query(queries.RATING_BY_DELAY_BUCKET)
        bucket_order = ["On-Time / Early", "1-5 Days Late", "6-15 Days Late", "15+ Days Late"]
        delay_df["delay_group"] = delay_df["delay_group"].astype("category")
        delay_df["delay_group"] = delay_df["delay_group"].cat.set_categories(bucket_order, ordered=True)
        delay_df = delay_df.sort_values("delay_group")

        delay_colors = {
            "On-Time / Early": EMERALD,
            "1-5 Days Late": AMBER,
            "6-15 Days Late": ORANGE,
            "15+ Days Late": CORAL_RED,
        }
        st.plotly_chart(
            plot_bar(
                delay_df,
                "delay_group",
                "avg_rating",
                color_col="delay_group",
                color_map=delay_colors,
                text_format=".2f",
                height=320,
            ),
            width="stretch",
        )

    st.success(
        "**Key Business Insight:** Customer ratings stay high (~4.3 stars) for on-time orders, then drop below 2 stars "
        "once an order is over a week late. Proactive delay notifications can prevent most 1-star reviews."
    )
