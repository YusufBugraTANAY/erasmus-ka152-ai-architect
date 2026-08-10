import streamlit as st

def inject_custom_css():
    """Özelleştirilmiş High-End Glassmorphism CSS injection."""
    css = """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
        
        .main {
            background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
            color: #f8fafc;
        }
        
        .glass-card {
            background: rgba(255, 255, 255, 0.04);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 24px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        }
        
        .glass-card-header {
            background: linear-gradient(90deg, #4f46e5 0%, #7c3aed 50%, #ec4899 100%);
            border-radius: 12px;
            padding: 16px 24px;
            color: white;
            font-weight: 700;
            font-size: 1.2rem;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 4px 20px rgba(124, 58, 237, 0.4);
        }
        
        .hero-header {
            text-align: center;
            padding: 35px 20px;
            background: radial-gradient(circle at center, rgba(99, 102, 241, 0.15) 0%, transparent 70%);
            border-radius: 24px;
            margin-bottom: 25px;
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        
        .hero-title {
            font-size: 2.6rem;
            font-weight: 800;
            background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 50%, #f472b6 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 10px;
        }
        
        .hero-subtitle {
            font-size: 1.05rem;
            color: #94a3b8;
            max-width: 800px;
            margin: 0 auto;
        }
        
        .metric-badge {
            display: inline-flex;
            align-items: center;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            background: rgba(99, 102, 241, 0.2);
            color: #818cf8;
            border: 1px solid rgba(99, 102, 241, 0.3);
        }
        
        section[data-testid="stSidebar"] {
            background-color: #090d16;
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        
        .stTextInput > div > div > input, .stTextArea > div > div > textarea {
            background-color: rgba(15, 23, 42, 0.8) !important;
            color: #e2e8f0 !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 10px !important;
        }
        .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
            border-color: #818cf8 !important;
            box-shadow: 0 0 10px rgba(129, 140, 248, 0.3) !important;
        }
        
        /* Responsive & Responsive Tabs Styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background: rgba(255, 255, 255, 0.03);
            padding: 6px;
            border-radius: 14px;
            border: 1px solid rgba(255, 255, 255, 0.08);
            overflow-x: auto !important;
            flex-wrap: nowrap !important;
        }

        .stTabs [data-baseweb="tab"] {
            height: 46px;
            border-radius: 10px;
            color: #94a3b8;
            font-weight: 600;
            padding: 0 12px !important;
            font-size: 0.88rem !important;
            white-space: nowrap !important;
            border: none;
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%) !important;
            color: white !important;
            box-shadow: 0 4px 15px rgba(79, 70, 229, 0.4);
        }

        .stButton > button {
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            border-radius: 12px;
            padding: 12px 28px;
            font-weight: 700;
            border: none;
            box-shadow: 0 4px 20px rgba(79, 70, 229, 0.4);
            transition: all 0.3s ease;
        }
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 25px rgba(124, 58, 237, 0.6);
        }
    </style>
    """
    if hasattr(st, "html"):
        st.html(css)
    else:
        st.markdown(css, unsafe_allow_html=True)

def render_hero_header():
    """Hero başlığını ekrana basar."""
    st.markdown("""
<div class="hero-header">
    <div class="hero-title">🇪🇺 Erasmus+ KA-152 Proje Mimarı</div>
    <div class="hero-subtitle">
        31 Uzman Yapay Zeka Ajanı ve Master Blueprint Mimarisi ile kesintisiz, tutarlı ve profesyonel AB Gençlik Değişimi başvuru taslağı oluşturun.
    </div>
</div>
""", unsafe_allow_html=True)
