"""Shared CSS and UI utilities for all Streamlit pages."""

PREMIUM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #1a1a2e 40%, #16213e 100%);
}
.stSidebar > div:first-child {
    background: linear-gradient(180deg, #0f0c29 0%, #1a1a2e 100%);
    border-right: 1px solid rgba(255,255,255,0.05);
}

/* Page header */
.page-header {
    padding: 1.5rem 0 1rem;
    animation: fadeIn 0.6s ease-out;
}
.page-title {
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(135deg, #00d2ff, #7b2ff7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.3rem;
}
.page-desc {
    font-size: 0.95rem;
    color: rgba(255,255,255,0.5);
    font-weight: 300;
}

/* Glass card */
.glass-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    margin: 1rem 0;
    transition: all 0.3s ease;
}
.glass-card:hover {
    border-color: rgba(255,255,255,0.12);
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
}

/* Metric mini cards */
.mini-metric {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.2rem;
    text-align: center;
    transition: all 0.3s ease;
}
.mini-metric:hover {
    transform: translateY(-2px);
    border-color: rgba(255,255,255,0.15);
}
.mini-metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #fff;
}
.mini-metric-label {
    font-size: 0.78rem;
    color: rgba(255,255,255,0.45);
    margin-top: 0.2rem;
}

/* Data table styling */
.data-table-header {
    font-size: 1.1rem;
    font-weight: 600;
    color: rgba(255,255,255,0.85);
    margin: 1.5rem 0 0.5rem;
}

/* Section divider */
.section-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent);
    margin: 2rem 0;
}

/* Status badges */
.badge-danger { background: rgba(239,68,68,0.15); color: #fca5a5; border: 1px solid rgba(239,68,68,0.3); }
.badge-warning { background: rgba(245,158,11,0.15); color: #fcd34d; border: 1px solid rgba(245,158,11,0.3); }
.badge-info { background: rgba(59,130,246,0.15); color: #93c5fd; border: 1px solid rgba(59,130,246,0.3); }
.badge-success { background: rgba(34,197,94,0.15); color: #86efac; border: 1px solid rgba(34,197,94,0.3); }
.badge {
    display: inline-block;
    padding: 0.25rem 0.7rem;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 500;
}

/* Text colors */
.stMarkdown, .stText, p, span, label { color: rgba(255,255,255,0.8) !important; }
h1, h2, h3 { color: #fff !important; }

/* Plotly dark theme fix */
.js-plotly-plot { border-radius: 12px; overflow: hidden; }

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(-10px); }
    to { opacity: 1; transform: translateY(0); }
}
</style>
"""


def page_header(title: str, description: str, icon: str = ""):
    """Render a styled page header."""
    return f"""
    <div class="page-header">
        <div class="page-title">{icon} {title}</div>
        <div class="page-desc">{description}</div>
    </div>
    """


def mini_metric_card(value: str, label: str, color: str = "#00d2ff"):
    """Render a mini metric card."""
    return f"""
    <div class="mini-metric">
        <div class="mini-metric-value" style="color: {color};">{value}</div>
        <div class="mini-metric-label">{label}</div>
    </div>
    """
