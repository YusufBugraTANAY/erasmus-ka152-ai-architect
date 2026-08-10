import json
import streamlit as st
from src.core.llm_factory import generate_with_retry
from src.prompts.system_prompts import MASTER_PROMPT, REWRITE_LENGTH_PROMPT
from src.prompts.question_prompts import QUESTION_PROMPTS, QUESTION_TITLES

def check_and_fix_answer(model, answer, status_container, agent_id):
    """Yanıtların uzunluğunu kontrol edip 4500-5000 karakter arasına getirir."""
    current_len = len(answer)
    MIN_CHARS = 4500
    MAX_CHARS = 5500
    
    if MIN_CHARS <= current_len <= MAX_CHARS:
        return answer
    
    for attempt in range(2):
        if MIN_CHARS <= len(answer) <= MAX_CHARS:
            break
            
        action = "Genişletiliyor" if len(answer) < MIN_CHARS else "Kısaltılıyor"
        if status_container:
            with status_container:
                st.caption(f"📏 Karakter Limit Kontrolü ({len(answer)} krş): Metin {action}... (Optimizasyon {attempt+1})")
            
        rewrite_prompt = REWRITE_LENGTH_PROMPT.format(current_length=len(answer), original_text=answer)
        
        try:
            response = generate_with_retry(model, rewrite_prompt, status_container=status_container)
            new_answer = response.text.strip()
            if len(new_answer) > 200:
                answer = new_answer
        except Exception:
            break
            
    return answer

def run_single_agent(model, agent_id, project_inputs, master_blueprint, previous_outputs, status_container):
    """Aşama 2: 31 Soru Ajanı - Master Blueprint'i temel alarak yanıt üretir."""
    agent_title = QUESTION_TITLES.get(agent_id, f"Soru {agent_id}")
    specific_prompt = QUESTION_PROMPTS.get(agent_id, "")
    
    if not specific_prompt:
        return f"HATA: Soru {agent_id} için prompt bulunamadı."
        
    if status_container:
        with status_container:
            st.markdown(f"🤖 **Ajan {agent_id} Çalışıyor:** *{agent_title}*")
        
    # Önceki cevapların özetini çıkar
    history_summary = {}
    for k, v in previous_outputs.items():
        if k != "MASTER_BLUEPRINT" and not k.startswith("---"):
            history_summary[k] = v[:300] + "..." # Kısa özet geç
            
    system_instruction = f"""
{MASTER_PROMPT}

--- KİLİTLENMİŞ PROJE MASTER BLUEPRINTİ (TEK DOĞRULUK KAYNAĞI) ---
{master_blueprint}

--- ÖNCEKİ YANITLARIN ÖZETİ (TUTARLILIK İÇİN REFERANS) ---
{json.dumps(history_summary, ensure_ascii=False, indent=2) if history_summary else "İlk soru."}

--- GÖREVİN ---
{specific_prompt}
"""
    try:
        gen_config = {"max_output_tokens": 8192, "temperature": 0.7}
        response = generate_with_retry(model, system_instruction, status_container, generation_config=gen_config)
        generated_text = response.text.strip()
        
        # Karakter sınırı optimizasyonu
        final_text = check_and_fix_answer(model, generated_text, status_container, agent_id)
        return final_text
    except Exception as e:
        st.error(f"⚠️ Ajan {agent_id} hatası: {e}")
        return "Bu soru yanıtlanırken hata oluştu."
