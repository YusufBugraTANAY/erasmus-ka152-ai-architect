import sys
import os
# Ensure current working directory / module root is in sys.path (Fixes ModuleNotFoundError on Colab / Linux)
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import streamlit as st
from src.ui.styles import inject_custom_css, render_hero_header
from src.ui.views import render_sidebar, render_main_tabs

# --- SESSION STATE INITIALIZATION ---
default_values = {
    "p_type": "KA152 Gençlik Değişimi",
    "p_name": "",
    "p_place": "Marmaris, Türkiye",
    "p_date": "1-10 Ekim 2026",
    "p_countries": "Türkiye, Almanya, İtalya, Yunanistan, Romanya",
    "p_topic": "İklim değişikliği ile mücadele, yeşil dönüşüm, döngüsel ekonomi ve gençlik iklim elçiliği.",
    "p_outputs": "1 Adet Eko-Rehber Dijital E-Kitapçık, 5 Adet Sosyal Medya Kampanya Videosu, Yerel İleri Dönüşüm Sergisi.",
    "p_participants": "18-25 yaş arası toplam 30 genç (Her ülkeden 5 genç + 1 grup lideri). Gençlerin en az %40'ı dezavantajlı gruptandır.",
    "p_challenges": ["Economic barriers", "Geographical barriers", "Social barriers"],
    "p_applicant": "Listeden Seçiniz",
    "p_host": "Listeden Seçiniz",
    "p_other_partners": [],
    "master_blueprint": "",
    "draft_outputs": {},
    "generation_in_progress": False
}

for key, default in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = default

def main():
    # Inject Custom High-End Styling
    inject_custom_css()
    
    # Render Sidebar Configuration
    api_provider, api_key, model_type, safe_mode, custom_base_url = render_sidebar()
    
    # Render Hero Header
    render_hero_header()
    
    # Render Wizard Tabs
    render_main_tabs(api_provider, api_key, model_type, safe_mode, custom_base_url)

if __name__ == "__main__":
    main()