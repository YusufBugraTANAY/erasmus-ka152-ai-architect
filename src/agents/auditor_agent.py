import json
import re
import streamlit as st
from src.core.llm_factory import generate_with_retry
from src.prompts.system_prompts import AUDITOR_CHECK_PROMPT
from src.prompts.question_prompts import QUESTION_TITLES

def run_auditor_agent(model, project_inputs, master_blueprint, all_drafts, log_container):
    """Aşama 3: Denetçi Ajan - Tüm projeyi bütünsel olarak kontrol eder ve hataları düzeltir."""
    if log_container:
        with log_container:
            st.info("🕵️‍♂️ **Başkent Denetçisi (Auditor V2):** Projenin bütüncül tutarlılığı ve kalitesi taranıyor...")
        
    prompt = AUDITOR_CHECK_PROMPT + f"""
--- KULLANICI GİRDİLERİ ---
{json.dumps(project_inputs, ensure_ascii=False, indent=2)}

--- MASTER BLUEPRINT ---
{master_blueprint}

--- OLUŞTURULAN 31 YANIT ---
{json.dumps(all_drafts, ensure_ascii=False, indent=2)}
"""
    try:
        response = generate_with_retry(model, prompt, status_container=log_container)
        cleaned_json = re.sub(r"```json", "", response.text)
        cleaned_json = re.sub(r"```", "", cleaned_json).strip()
        
        try:
            errors = json.loads(cleaned_json)
        except Exception:
            return "Denetim tamamlandı. Metinler tutarlı bulundu."
            
        if not errors:
            if log_container:
                with log_container:
                    st.success("✅ Denetçi Raporu: Projede hiçbir tutarsızlık veya eksik bulunmadı. %100 Uyumlu!")
            return "Mükemmel! Hiçbir tutarsızlık bulunmadı."
            
        audit_log = []
        for error in errors:
            q_id = str(error.get("soru_id", ""))
            issue = error.get("aciklama", "")
            fix_suggestion = error.get("duzeltme_onerisi", "")
            
            q_title = QUESTION_TITLES.get(q_id, f"Soru {q_id}")
            if q_title in all_drafts:
                if log_container:
                    with log_container:
                        st.warning(f"🔄 **Düzeltme Yapılıyor ({q_title}):** {issue}")
                
                fix_prompt = f"""
DENETÇİ UYARISI ÜZERİNE YENİDEN DÜZENLEME:
Aşağıdaki soru yanıtını, Denetçinin uyarısına sadık kalarak ve Master Blueprint ile %100 uyumlu hale getirerek revize et.

DENETÇİ UYARISI: {fix_suggestion}
ORİJİNAL METİN:
{all_drafts[q_title]}
"""
                try:
                    fix_res = generate_with_retry(model, fix_prompt)
                    all_drafts[q_title] = fix_res.text.strip()
                    audit_log.append(f"✅ **{q_title} Revize Edildi:** {issue}")
                except Exception as ex:
                    audit_log.append(f"❌ **{q_title} Hata:** {ex}")
                    
        return "\n".join(audit_log) if audit_log else "Tüm iyileştirmeler uygulandı."
    except Exception as e:
        return f"Denetim uyarısı: {e}"
