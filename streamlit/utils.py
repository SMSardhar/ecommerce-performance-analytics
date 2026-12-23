import plotly.express as px
import streamlit as st

# Dashboard Color Palette (Matches Reference Screenshot)
CYAN = "#00D4FF"
EMERALD = "#10B981"
AMBER = "#F59E0B"
ORANGE = "#F97316"
CORAL_RED = "#F43F5E"


def apply_custom_theme():
    """Apply the midnight-blue card look, pill buttons, and glowing borders."""
    st.markdown(
        """
        <style>
        /* 1. Midnight blue background with subtle top-right blue glow */
        .stApp {
            background: radial-gradient(circle at 88% 8%, #0F3566 0%, #07152B 38%, #040C1B 100%);
        }

        /* 2. Sidebar background and right border */
        [data-testid="stSidebar"] {
            background-color: #071326;
            border-right: 1px solid rgba(56, 189, 248, 0.20);
        }

        /* 3. Glowing rounded navy cards for every st.container(border=True) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(180deg, rgba(16, 33, 64, 0.90) 0%, rgba(9, 21, 44, 0.92) 100%);
            border: 1px solid rgba(56, 189, 248, 0.30) !important;
            border-radius: 12px !important;
            padding: 14px 16px !important;
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
        }

        /* 4. Sidebar navigation list with glowing pill on the active page */
        [data-testid="stSidebar"] div[role="radiogroup"] > label {
            padding: 8px 12px;
            margin-bottom: 4px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 8px;
            transition: all 0.2s ease;
        }
        [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
            background-color: rgba(0, 200, 255, 0.08);
        }
        [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
            background: linear-gradient(90deg, rgba(0, 200, 255, 0.22), rgba(14, 165, 233, 0.10));
            border: 1px solid #00C8FF !important;
            box-shadow: 0 0 12px rgba(0, 200, 255, 0.25);
        }

        /* 5. Main page horizontal radio buttons styled as pill toggles */
        .main div[role="radiogroup"] {
            gap: 10px;
        }
        .main div[role="radiogroup"] > label {
            background-color: rgba(11, 24, 48, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.28);
            border-radius: 10px;
            padding: 7px 14px;
        }
        .main div[role="radiogroup"] > label:has(input:checked) {
            background: rgba(0, 200, 255, 0.16);
            border: 1px solid #00C8FF;
            box-shadow: 0 0 10px rgba(0, 200, 255, 0.25);
        }

        /* 6. Glowing blue underline below sidebar title */
        .sidebar-glow-line {
            height: 2px;
            background: linear-gradient(90deg, transparent 0%, #00C8FF 50%, transparent 100%);
            margin: 8px 0 18px 0;
        }

        /* 7. Main header divider with bright cyan accent bar on the left */
        .header-divider {
            display: flex;
            align-items: center;
            margin: 12px 0 22px 0;
        }
        .header-divider-accent {
            width: 55px;
            height: 4px;
            background-color: #00C8FF;
            border-radius: 3px;
            box-shadow: 0 0 8px #00C8FF;
        }
        .header-divider-line {
            flex: 1;
            height: 1px;
            background-color: rgba(148, 163, 184, 0.22);
        }

        /* 8. Section heading with rounded icon badge */
        .section-heading {
            display: flex;
            align-items: center;
            gap: 12px;
            margin-bottom: 18px;
        }
        .section-icon-box {
            width: 42px;
            height: 42px;
            border-radius: 10px;
            background-color: rgba(15, 32, 62, 0.95);
            border: 1px solid rgba(56, 189, 248, 0.30);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
        }
        .section-title-text {
            font-size: 1.75rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 0;
        }

        /* 9. Card header strip inside chart containers */
        .card-title {
            font-size: 1.05rem;
            font-weight: 600;
            color: #F8FAFC;
            padding-bottom: 10px;
            margin-bottom: 10px;
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        }

        /* 10. Clean KPI metric font sizing */
        [data-testid="stMetricValue"] {
            font-size: 1.7rem !important;
            font-weight: 700 !important;
            color: #F8FAFC !important;
        }
        [data-testid="stMetricLabel"] {
            color: #94A3B8 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_main_header():
    """Render the top dashboard banner and cyan accent divider."""
    st.markdown(
        """
        <h1 style="margin-bottom: 4px; color: #F8FAFC;">🛒 E-Commerce Performance Analytics Dashboard</h1>
        <p style="color: #94A3B8; font-size: 0.95rem; margin-bottom: 0;">
            Live MySQL-powered analytics covering sales, customers, sellers, logistics, and customer satisfaction.
        </p>
        <div class="header-divider">
            <div class="header-divider-accent"></div>
            <div class="header-divider-line"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(icon, title):
    """Render a section heading with a rounded icon badge (like the Customer Experience mockup)."""
    st.markdown(
        f"""
        <div class="section-heading">
            <div class="section-icon-box">{icon}</div>
            <div class="section-title-text">{title}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def card_header(icon, title):
    """Render a crisp title bar at the top of a chart card."""
    st.markdown(f"<div class='card-title'>{icon} &nbsp;{title}</div>", unsafe_allow_html=True)


def kpi_card(label, value):
    """Display a KPI metric inside a glowing bordered navy card."""
    with st.container(border=True):
        st.metric(label=label, value=value)


def format_currency(amount):
    """Format a number as Brazilian Real (R$)."""
    return f"R$ {amount:,.2f}"


def format_int(number):
    """Format a whole number with commas."""
    return f"{int(number):,}"


def style_chart(fig, height=360):
    """Apply clean dark-navy chart styling with dashed gridlines matching the mockup."""
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E2E8F0", size=12),
        margin=dict(l=15, r=25, t=20, b=15),
        showlegend=False,
    )
    fig.update_xaxes(
        showgrid=False,
        showline=True,
        linecolor="rgba(148, 163, 184, 0.45)",
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(148, 163, 184, 0.16)",
        griddash="dot",
        showline=True,
        linecolor="rgba(148, 163, 184, 0.45)",
        zeroline=False,
    )
    return fig


def plot_bar(
    df,
    x_col,
    y_col,
    horizontal=False,
    color_col=None,
    color_map=None,
    bar_color=CYAN,
    text_format=".3s",
    height=360,
):
    """Create a glowing dark-theme Plotly bar chart."""
    orientation = "h" if horizontal else "v"

    if color_col and color_map:
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            orientation=orientation,
            color=color_col,
            color_discrete_map=color_map,
            text_auto=text_format,
        )
    elif color_col:
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            orientation=orientation,
            color=color_col,
            color_continuous_scale="Tealgrn",
            text_auto=text_format,
        )
    else:
        fig = px.bar(
            df,
            x=x_col,
            y=y_col,
            orientation=orientation,
            color_discrete_sequence=[bar_color],
            text_auto=text_format,
        )

    fig.update_traces(textposition="outside", cliponaxis=False)

    if horizontal:
        fig.update_yaxes(autorange="reversed", showgrid=False)
        fig.update_xaxes(showgrid=True, gridcolor="rgba(148, 163, 184, 0.16)", griddash="dot")

    return style_chart(fig, height=height)


def plot_line(df, x_col, y_col, line_color=CYAN, height=340):
    """Create a dark-theme Plotly line chart with soft cyan area glow."""
    fig = px.area(df, x=x_col, y=y_col, markers=True)
    fig.update_traces(
        line=dict(width=3, color=line_color),
        fillcolor="rgba(0, 212, 255, 0.16)",
        marker=dict(size=7, color=line_color),
    )
    return style_chart(fig, height=height)


def plot_pie(df, names_col, values_col, color_map=None, height=360):
    """Create a clean dark-theme Plotly donut chart."""
    if color_map:
        fig = px.pie(
            df,
            names=names_col,
            values=values_col,
            color=names_col,
            color_discrete_map=color_map,
            hole=0.48,
        )
    else:
        fig = px.pie(
            df,
            names=names_col,
            values=values_col,
            color_discrete_sequence=[CYAN, EMERALD, AMBER, CORAL_RED],
            hole=0.48,
        )
    fig = style_chart(fig, height=height)
    fig.update_layout(showlegend=True, legend=dict(bgcolor="rgba(0,0,0,0)"))
    return fig


def plot_histogram(df, x_col, nbins=40, bar_color=CYAN, height=340):
    """Create a dark-theme Plotly histogram."""
    fig = px.histogram(
        df,
        x=x_col,
        nbins=nbins,
        color_discrete_sequence=[bar_color],
    )
    return style_chart(fig, height=height)
