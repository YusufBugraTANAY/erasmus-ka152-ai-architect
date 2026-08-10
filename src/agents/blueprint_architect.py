import streamlit as st
from src.core.llm_factory import generate_with_retry
from src.prompts.system_prompts import BLUEPRINT_ARCHITECT_PROMPT

def run_blueprint_architect(model, project_inputs, status_container):
    """Aşama 1: Projenin Master Blueprint'ini (Ana Hikaye Mimarisi) oluşturur."""
    if status_container:
        with status_container:
            st.info("🧠 **Master Blueprint Architect Devrede:** Projenin sarsılmaz ana faaliyet planı ve hikaye mimarisi kilitleniyor...")
    
    prompt = f"""
{BLUEPRINT_ARCHITECT_PROMPT}

--- KULLANICI PROJE GİRDİLERİ ---
PROJE ADI: {project_inputs.get('PROJE ADI')}
PROJE TÜRÜ: {project_inputs.get('PROJE TÜRÜ')}
YER VE TARİH: {project_inputs.get('YER')}, {project_inputs.get('TARİH')}
KATILIMCI ÜLKELER: {project_inputs.get('ÜLKELER')}
KONU VE DETAYLAR: {project_inputs.get('KONU')}
SOMUT ÇIKTILAR: {project_inputs.get('ÇIKTILAR')}
KATILIMCILAR VE ENGELER: {project_inputs.get('KATILIMCILAR')} | Zorluklar: {project_inputs.get('KATILIMCI_ZORLUKLARI')}
PARTNERLER VE GÖREVLERİ:
{project_inputs.get('PARTNERLER')}
"""
    try:
        gen_config = {"max_output_tokens": 4000, "temperature": 0.6}
        response = generate_with_retry(model, prompt, status_container, generation_config=gen_config)
        return response.text.strip()
    except Exception as e:
        st.error(f"Master Blueprint oluşturulamadı: {e}")
        return "Master Blueprint oluşturulamadı."
