import json
import time
import urllib.request
import streamlit as st

from src.data.partners_repository import PARTNERS, PARTNER_NAMES, get_partner_details
from src.services.excel_parser import parse_excel_tab_line
from src.services.docx_exporter import generate_docx_report
from src.agents.blueprint_architect import run_blueprint_architect
from src.agents.specialist_agent import run_single_agent
from src.agents.auditor_agent import run_auditor_agent
from src.core.llm_factory import setup_llm
from src.prompts.question_prompts import QUESTION_PROMPTS, QUESTION_TITLES, EXECUTION_ORDER

def fetch_local_ollama_models(host="http://localhost:11434"):
    """Yerel Ollama sunucusundan yüklü olan (tamamlanmış) modellerin listesini çeker."""
    try:
        url = f"{host}/api/tags"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=2) as response:
            data = json.loads(response.read().decode('utf-8'))
            models = [m['name'] for m in data.get('models', [])]
            return models
    except Exception:
        return []

def render_sidebar():
    """Yan panel ayarlarını ve sadece YÜKLÜ yerel modellerin seçimini oluşturur."""
    st.sidebar.markdown("### 🏠 Yerel AI & Model Ayarları")
    api_provider = st.sidebar.radio(
        "AI Sağlayıcısı", 
        ["Ollama (Yerel LLM) 🏠", "DeepSeek 🧠", "Google Gemini", "Anthropic Claude 👑", "OpenAI (ChatGPT)"],
        index=0
    )

    custom_base_url = None
    
    if api_provider == "Ollama (Yerel LLM) 🏠":
        st.sidebar.success("🚀 **Yerel Engine:** Ollama LLM Mimarisi")
        ollama_url = st.sidebar.text_input("Ollama Base URL", value="http://localhost:11434/v1")
        custom_base_url = ollama_url
        api_key = "ollama"
        
        local_models = fetch_local_ollama_models()
        if local_models:
            st.sidebar.info(f"⚡ Yüklü {len(local_models)} adet yerel model tespit edildi.")
            model_type = st.sidebar.selectbox("Aktif Yerel Model", local_models, index=0)
        else:
            st.sidebar.warning("⚠️ Ollama'da şu an hazır model bulunamadı veya indirme devam ediyor.")
            model_type = st.sidebar.text_input("Model Adı", value="qwen2.5:14b", help="Ollama'daki model etiketi")
            
    elif api_provider == "DeepSeek 🧠":
        api_key = st.sidebar.text_input(
            "DeepSeek API Key", 
            value="sk-323a9c86af5c42519fa6d26b7bce5c12",
            type="password"
        )
        model_options = ["deepseek-chat", "deepseek-reasoner"]
        model_type = st.sidebar.selectbox("Model Sürümü", model_options, index=0)
        
    elif api_provider == "Google Gemini":
        api_key = st.sidebar.text_input("Gemini API Key", type="password")
        model_options = ["gemini-2.0-flash-exp", "gemini-1.5-pro", "gemini-1.5-flash"]
        model_type = st.sidebar.selectbox("Model Sürümü", model_options, index=0)
        
    elif api_provider == "Anthropic Claude 👑":
        api_key = st.sidebar.text_input("Claude API Key", type="password")
        model_options = ["claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-5-haiku-20241022"]
        model_type = st.sidebar.selectbox("Model Sürümü", model_options, index=0)
        
    else:
        api_key = st.sidebar.text_input("OpenAI API Key", type="password")
        model_options = ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"]
        model_type = st.sidebar.selectbox("Model Sürümü", model_options, index=0)

    safe_mode = st.sidebar.checkbox("🐢 Bekleme Modu (Gecikme Ekle)", value=False, help="Adımlar arasında bekleme süresi ekler.")

    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Sistem Mimarisi")
    st.sidebar.markdown("""
<div class="metric-badge" style="background:rgba(16,185,129,0.2); color:#10b981;">🏠 Yerel Ollama Engine</div><br>
<div class="metric-badge" style="margin-top:6px;">🤖 31 Uzman Ajan</div><br>
<div class="metric-badge" style="margin-top:6px; background:rgba(236,72,153,0.2); color:#f472b6;">🧠 Master Architect V2.0</div>
""", unsafe_allow_html=True)

    return api_provider, api_key, model_type, safe_mode, custom_base_url

def render_main_tabs(api_provider, api_key, model_type, safe_mode, custom_base_url=None):
    """5 Adımlı ana sihirbaz arayüzünü çizer."""
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 1. Detaylar", 
        "📊 2. Excel Aktarım", 
        "🤝 3. Partnerler", 
        "🚀 4. AI Orkestrası",
        "📄 5. İndir & Önizle"
    ])

    # --- TAB 1: PROJE DETAYLARI ---
    with tab1:
        st.markdown('<div class="glass-card"><div class="glass-card-header">📌 Proje Temel Verileri</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.session_state.p_name = st.text_input("Proje Adı", st.session_state.p_name, placeholder="Örn: Green Generation & Digital Eco-Liders")
            st.session_state.p_type = st.text_input("Proje Türü", st.session_state.p_type)
            st.session_state.p_place = st.text_input("Proje Yeri (Şehir, Ülke)", st.session_state.p_place)
            st.session_state.p_date = st.text_input("Proje Tarihi ve Süresi", st.session_state.p_date)
            st.session_state.p_countries = st.text_input("Katılımcı Ülkeler", st.session_state.p_countries)
            
        with col2:
            st.session_state.p_topic = st.text_area("Proje Konusu ve İhtiyaçlar Özeti", st.session_state.p_topic, height=120)
            st.session_state.p_outputs = st.text_area("Somut Çıktılar ve Hedefler", st.session_state.p_outputs, height=110)

        st.markdown("---")
        col3, col4 = st.columns(2)
        with col3:
            st.session_state.p_participants = st.text_area("Katılımcı Yapısı ve Sayılar", st.session_state.p_participants, height=110)
            
            challenges_options = [
                "Barriers linked to discrimination",
                "Barriers linked to education and training systems",
                "Cultural differences",
                "Disabilities",
                "Economic barriers",
                "Geographical barriers",
                "Health problems",
                "Social barriers"
            ]
            st.session_state.p_challenges = st.multiselect("Katılımcı Engelleri / Zorlukları", challenges_options, default=st.session_state.p_challenges)
            
        with col4:
            st.markdown("**Partner Kuruluş Seçimleri**")
            st.session_state.p_applicant = st.selectbox("Başvuran Kuruluş", ["Listeden Seçiniz"] + PARTNER_NAMES, index=0 if st.session_state.p_applicant not in PARTNER_NAMES else PARTNER_NAMES.index(st.session_state.p_applicant)+1)
            st.session_state.p_host = st.selectbox("Ev Sahibi Kuruluş", ["Listeden Seçiniz"] + PARTNER_NAMES, index=0 if st.session_state.p_host not in PARTNER_NAMES else PARTNER_NAMES.index(st.session_state.p_host)+1)
            st.session_state.p_other_partners = st.multiselect("Diğer Ortaklar", PARTNER_NAMES, default=st.session_state.p_other_partners)
            
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 2: EXCEL HIZLI AKTARIM ---
    with tab2:
        st.markdown('<div class="glass-card"><div class="glass-card-header">📋 Excel Kopyala-Yapıştır (Bulk Import)</div>', unsafe_allow_html=True)
        st.info("Excel dosyanızdan kopyaladığınız satırı aşağıya yapıştırın. Sistem verileri otomatik ayrıştıracak ve partner veritabanıyla akıllı eşleştirme yapacaktır.")
        
        st.markdown("""
        **Excel Sütun Sırası:**
        `1. Konu` | `2. Proje Adı` | `3. Tarih` | `4. Gün Sayısı` | `5. Yer` | `6. Somut Çıktılar` | `7. Katılımcı Sayısı` | `8. Ülkeler` | `9. Başvuran` | `10. Ev Sahibi` | `11-14. Ortaklar`
        """)
        
        import_text = st.text_area("Excel Satırı", height=90, key="excel_import_input")
        
        if st.button("⚡ Verileri Ayrıştır ve Forma Doldur"):
            parsed, err = parse_excel_tab_line(import_text)
            if err:
                st.error(err)
            else:
                for k, v in parsed.items():
                    st.session_state[k] = v
                st.success("✅ Veriler başarıyla aktarıldı ve partnerler eşleştirildi! Form güncellendi.")
                st.rerun()
                    
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 3: PARTNER KARTLARI ---
    with tab3:
        st.markdown('<div class="glass-card"><div class="glass-card-header">🤝 Seçili Ortaklık Portföyü</div>', unsafe_allow_html=True)
        
        selected_partners_list = []
        if st.session_state.p_applicant != "Listeden Seçiniz": selected_partners_list.append(("Başvuran Kurum", st.session_state.p_applicant))
        if st.session_state.p_host != "Listeden Seçiniz": selected_partners_list.append(("Ev Sahibi Kurum", st.session_state.p_host))
        for p in st.session_state.p_other_partners: selected_partners_list.append(("Ortak Kurum", p))
        
        if not selected_partners_list:
            st.warning("⚠️ 1. Sekmeden henüz partner seçilmedi. Lütfen başvuran ve ortak kurumları seçiniz.")
        else:
            for role, p_name in selected_partners_list:
                p_info = get_partner_details(p_name)
                if p_info:
                    with st.expander(f"🏢 [{role}] {p_info['name']} ({p_info['country']})", expanded=True):
                        st.markdown(f"**Uzmanlık Konuları:** {', '.join(p_info.get('topics', []))}")
                        st.markdown(f"**Kurumsal Profil & Kapasite:**\n{p_info.get('description', '')}")
        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 4: AI ORKESTRASINI BAŞLAT ---
    with tab4:
        st.markdown('<div class="glass-card"><div class="glass-card-header">🚀 AI Orkestrası</div>', unsafe_allow_html=True)
        st.markdown(f"""
        **Aktif Çalışan Model:** `{model_type}`  
        Aşağıdaki butona bastığınızda sistem **4 Aşamalı Orkestrasyon** sürecini başlatır:
        1. **Master Blueprint Architect:** Projenin sarsılmaz gün gün faaliyet ve atölye planını oluşturur.
        2. **31 Uzman Ajan:** Master Blueprint'e %100 sadık kalarak 31 soruyu sırayla derinlemesine yanıtlar.
        3. **Karakter Optimizasyonu:** Yanıtları 4500-5000 karakter ideal boyutuna otomatik getirir.
        4. **Denetçi Ajan (Auditor):** Tüm taslağı bütüncül olarak tarar ve mantık çelişkilerini otomatik düzeltir.
        """)
        
        if st.button("🔥 Orkestrayı Başlat ve Projeyi Oluştur", type="primary", use_container_width=True):
            if "ollama" not in str(api_provider).lower() and not api_key:
                st.error("❌ Lütfen sol menüden API Key anahtarınızı giriniz.")
            elif not st.session_state.p_name:
                st.error("❌ Lütfen 1. Sekmeden Proje Adını giriniz.")
            else:
                model_config = setup_llm(api_provider, api_key, model_type, custom_base_url)
                    
                full_partner_text = ""
                def build_p_desc(name):
                    p = get_partner_details(name)
                    return f"Ülke: {p['country']}\nKonular: {', '.join(p.get('topics',[]))}\nTanım: {p.get('description','')}" if p else ""
                    
                if st.session_state.p_applicant != "Listeden Seçiniz":
                    full_partner_text += f"--- BAŞVURAN KURUM ---\nAdı: {st.session_state.p_applicant}\n{build_p_desc(st.session_state.p_applicant)}\n\n"
                if st.session_state.p_host != "Listeden Seçiniz":
                    full_partner_text += f"--- EV SAHİBİ KURUM ---\nAdı: {st.session_state.p_host}\n{build_p_desc(st.session_state.p_host)}\n\n"
                for op in st.session_state.p_other_partners:
                    full_partner_text += f"--- ORTAK KURUM ---\nAdı: {op}\n{build_p_desc(op)}\n\n"
                    
                project_inputs = {
                    "PROJE TÜRÜ": st.session_state.p_type,
                    "PROJE ADI": st.session_state.p_name,
                    "YER": st.session_state.p_place,
                    "TARİH": st.session_state.p_date,
                    "ÜLKELER": st.session_state.p_countries,
                    "KONU": st.session_state.p_topic,
                    "ÇIKTILAR": st.session_state.p_outputs,
                    "KATILIMCILAR": st.session_state.p_participants,
                    "KATILIMCI_ZORLUKLARI": ", ".join(st.session_state.p_challenges),
                    "PARTNERLER": full_partner_text
                }
                
                progress_bar = st.progress(0.0)
                status_text = st.empty()
                log_container = st.container()
                
                # --- AŞAMA 1: MASTER BLUEPRINT ---
                status_text.text(f"Aşama 1/4: {model_type} ile Master Blueprint Architect kilitleniyor...")
                master_bp = run_blueprint_architect(model_config, project_inputs, log_container)
                st.session_state.master_blueprint = master_bp
                
                with log_container:
                    st.success("✅ Master Blueprint Başarıyla Kilitlendi!")
                    with st.expander("🔍 Oluşturulan Master Blueprint'i İncele", expanded=False):
                        st.markdown(master_bp)
                        
                # --- AŞAMA 2: 31 UZMAN AJAN ---
                draft_results = {}
                total_steps = len(EXECUTION_ORDER)
                
                for i, agent_id in enumerate(EXECUTION_ORDER):
                    step_num = i + 1
                    progress_val = step_num / (total_steps + 2)
                    progress_bar.progress(progress_val)
                    
                    title = QUESTION_TITLES.get(agent_id, f"Soru {agent_id}")
                    status_text.markdown(f"**Aşama 2/4:** {model_type} İşliyor - Ajan {agent_id}/{total_steps}: *{title}*")
                    
                    ans = run_single_agent(model_config, agent_id, project_inputs, master_bp, draft_results, log_container)
                    draft_results[title] = ans
                    
                    if safe_mode:
                        time.sleep(2)
                        
                # --- AŞAMA 3: DENETÇİ AJAN ---
                status_text.markdown("**Aşama 3/4:** Denetçi Ajan (Auditor V2) kalite taraması yapıyor...")
                audit_report = run_auditor_agent(model_config, project_inputs, master_bp, draft_results, log_container)
                draft_results["--- DENETİM RAPORU ---"] = audit_report
                
                st.session_state.draft_outputs = draft_results
                progress_bar.progress(1.0)
                status_text.success("🎉 TEBRİKLER! Tüm 31 Ajan Başarıyla Çalıştırıldı ve Projeniz Hazırlandı!")
                st.balloons()
                
        if st.session_state.get("draft_outputs"):
            st.markdown("---")
            st.subheader("📥 Hazır Belgenizi İndirin")
            col_quick1, col_quick2, col_quick3 = st.columns(3)
            
            docx_quick_buffer = generate_docx_report(
                {
                    "PROJE ADI": st.session_state.p_name,
                    "PROJE TÜRÜ": st.session_state.p_type,
                    "YER": st.session_state.p_place,
                    "TARİH": st.session_state.p_date,
                    "ÜLKELER": st.session_state.p_countries,
                    "PARTNERLER": st.session_state.p_applicant
                },
                st.session_state.master_blueprint,
                st.session_state.draft_outputs
            )
            
            with col_quick1:
                st.download_button(
                    label="📥 Word (.docx) İndir",
                    data=docx_quick_buffer,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}_KA152.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                    key="dl_docx_quick"
                )
            with col_quick2:
                json_str_q = json.dumps(st.session_state.draft_outputs, ensure_ascii=False, indent=2)
                st.download_button(
                    label="💾 JSON İndir",
                    data=json_str_q,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}_data.json",
                    mime="application/json",
                    use_container_width=True,
                    key="dl_json_quick"
                )
            with col_quick3:
                md_text_q = f"# {st.session_state.p_name}\n\n## Master Blueprint\n{st.session_state.master_blueprint}\n\n"
                for title, content in st.session_state.draft_outputs.items():
                    md_text_q += f"## {title}\n{content}\n\n"
                st.download_button(
                    label="📝 Markdown (.md) İndir",
                    data=md_text_q,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key="dl_md_quick"
                )

        st.markdown('</div>', unsafe_allow_html=True)

    # --- TAB 5: ÖNİZLEME & İNDİR ---
    with tab5:
        st.markdown('<div class="glass-card"><div class="glass-card-header">📄 Canlı Önizleme & İndirme Paneli</div>', unsafe_allow_html=True)
        
        if not st.session_state.draft_outputs:
            st.info("ℹ️ Henüz proje üretilmedi. Lütfen 4. Sekmeden yapay zeka orkestrasını çalıştırınız.")
        else:
            col_dl1, col_dl2, col_dl3 = st.columns(3)
            
            docx_buffer = generate_docx_report(
                {
                    "PROJE ADI": st.session_state.p_name,
                    "PROJE TÜRÜ": st.session_state.p_type,
                    "YER": st.session_state.p_place,
                    "TARİH": st.session_state.p_date,
                    "ÜLKELER": st.session_state.p_countries,
                    "PARTNERLER": st.session_state.p_applicant
                },
                st.session_state.master_blueprint,
                st.session_state.draft_outputs
            )
            
            with col_dl1:
                st.download_button(
                    label="📥 Word (.docx) İndir",
                    data=docx_buffer,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}_KA152.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                    key="dl_docx_main"
                )
                
            with col_dl2:
                json_str = json.dumps(st.session_state.draft_outputs, ensure_ascii=False, indent=2)
                st.download_button(
                    label="💾 JSON Verisi İndir",
                    data=json_str,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}_data.json",
                    mime="application/json",
                    use_container_width=True,
                    key="dl_json_main"
                )
                
            with col_dl3:
                md_text = f"# {st.session_state.p_name}\n\n## Master Blueprint\n{st.session_state.master_blueprint}\n\n"
                for title, content in st.session_state.draft_outputs.items():
                    md_text += f"## {title}\n{content}\n\n"
                st.download_button(
                    label="📝 Markdown (.md) İndir",
                    data=md_text,
                    file_name=f"{st.session_state.p_name.replace(' ', '_')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key="dl_md_main"
                )
                
            st.markdown("---")
            
            if st.session_state.master_blueprint:
                with st.expander("🧠 Master Blueprint (Ana Hikaye Mimarisi)", expanded=True):
                    st.markdown(st.session_state.master_blueprint)
                    
            st.subheader("📝 31 Soru Yanıt Taslağı")
            for title, content in st.session_state.draft_outputs.items():
                if title != "--- DENETİM RAPORU ---":
                    with st.expander(title, expanded=False):
                        st.markdown(content)
                        st.caption(f"📏 Karakter Sayısı: {len(content)}")
                        
        st.markdown('</div>', unsafe_allow_html=True)
