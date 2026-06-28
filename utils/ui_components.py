"""Shared CSS and UI utilities for all Streamlit pages."""

PREMIUM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}
.stApp {
    background-color: #000000 !important;
}
.stSidebar > div:first-child {
    background-color: #111111 !important;
    border-right: 1px solid rgba(255,255,255,0.05);
}

/* Page header */
.page-header {
    padding: 1.5rem 0 1rem;
    animation: fadeIn 0.6s ease-out;
}
.page-title {
    font-size: 2.2rem;
    font-weight: 700;
    color: rgba(255, 255, 255, 0.95);
    margin-bottom: 0.3rem;
    letter-spacing: -0.5px;
}
.page-desc {
    font-size: 0.95rem;
    color: rgba(255,255,255,0.5);
    font-weight: 300;
}

/* Glass card */
.glass-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 1.5rem;
    margin: 1rem 0;
    transition: all 0.3s ease;
}
.glass-card:hover {
    border-color: rgba(255,255,255,0.12);
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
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

/* Text colors & alignment */
.stMarkdown, .stText, p, span, label { color: rgba(255,255,255,0.8) !important; }
p, .stMarkdown p { text-align: justify !important; line-height: 1.6; }
h1, h2, h3 { color: #fff !important; text-align: left !important; }

/* Plotly dark theme fix */
.js-plotly-plot { border-radius: 12px; overflow: hidden; }

@keyframes fadeIn {
    from { opacity: 0; transform: translateY(-10px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Metric Card */
.metric-card-container {
    padding: 1.5rem; 
    text-align: left;
}
.metric-title {
    font-size: 0.95rem; 
    font-weight: 500; 
    color: rgba(255,255,255,0.6); 
    margin-bottom: 0.5rem;
}
.metric-value {
    font-size: 2.2rem; 
    font-weight: 700; 
    color: #fff; 
    letter-spacing: -1px; 
    margin-bottom: 0.2rem;
}
.metric-subtitle {
    font-size: 0.85rem; 
    color: rgba(255,255,255,0.4);
}

/* Responsive Web Design (Mobile/Tablet) */
@media screen and (max-width: 768px) {
    .page-title {
        font-size: 1.6rem;
    }
    .page-desc {
        font-size: 0.85rem;
    }
    .glass-card {
        padding: 1rem;
        margin: 0.8rem 0;
    }
    .metric-card-container {
        padding: 1rem;
    }
    .metric-title {
        font-size: 0.85rem;
    }
    .metric-value {
        font-size: 1.8rem;
    }
}
</style>
"""

def page_header(title: str, description: str):
    """Render a styled page header."""
    return f"""
    <div class="page-header">
        <div class="page-title">{title}</div>
        <div class="page-desc">{description}</div>
    </div>
    """

def apple_metric_card(title: str, value: str, subtitle: str = ""):
    return f"""
    <div class="glass-card metric-card-container">
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-subtitle">{subtitle}</div>
    </div>
    """


