# 🇪🇺 Erasmus+ KA152 Gençlik Değişimi AI Proje Mimarı V2.0

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red)
![Architecture](https://img.shields.io/badge/Architecture-Clean%20Layered-emerald)
![Ollama](https://img.shields.io/badge/Local%20AI-Ollama%20Qwen%202.5-purple)

**Erasmus+ KA152 Gençlik Değişimi** projeleri için 31 Uzman Yapay Zeka Ajanı ve Master Blueprint Mimarısı ile %100 uyumlu, tutarlı ve profesyonel başvuru metinleri oluşturan katmanlı otomasyon sistemi.

---

## 🌟 Öne Çıkan Özellikler

- **🧠 Master Blueprint Architect V2.0:** 31 soru üretilmeden önce projenin 10 günlük atölye haritasını, partner rollerini ve çıktısını Single Source of Truth olarak kilitler.
- **🤖 31 Uzman Ajan:** Her soru için AB standartlarında 4500-5000 karakter ideal boyutunda yanıtlar üretir.
- **🛡️ Auditor V2.0 (Denetçi Ajan):** Bütünsel metin denetimi yapar ve çelişkileri otomatik düzeltir.
- **🏠 Yerel & Bulut LLM Desteği:**
  - **Ollama (Local LLM):** Qwen 2.5 (7B / 14B) ile %100 ücretsiz, sınırsız ve gizli çalışma.
  - **DeepSeek / Gemini / Claude / OpenAI:** Bulut modelleriyle ışık hızında üretim.
- **📊 Excel Hızlı Aktarım (Bulk Import):** Excel satırını yapıştırıp partnerleri otomatik eşleme (Fuzzy Matching).
- **📥 Çoklu Dışa Aktarım:** `.docx` (Word), `.json` ve `.md` formatlarında tek tıkla indirme.

---

## 📁 Proje Mimarısı (Clean Layered Architecture)

```
ai_otomasyon V1.2/
├── app.py                      # Ana Streamlit Giriş Noktası (~45 Satır)
├── src/
│   ├── agents/                 # Yapay Zeka Ajanları
│   │   ├── blueprint_architect.py  # Aşama 1: Master Blueprint
│   │   ├── specialist_agent.py     # Aşama 2: 31 Soru Ajanı
│   │   └── auditor_agent.py        # Aşama 3: Denetçi Ajan
│   ├── core/                   # Çoklu LLM Fabrikası
│   │   └── llm_factory.py
│   ├── data/                   # Ortak Kuruluşlar Veritabanı
│   │   ├── partners.json
│   │   └── partners_repository.py
│   ├── prompts/                # Sistem ve Soru Promptları
│   │   ├── system_prompts.py
│   │   └── question_prompts.py
│   ├── services/               # Raporlama ve Excel Servisleri
│   │   ├── docx_exporter.py
│   │   └── excel_parser.py
│   └── ui/                     # Cam Efektli (Glassmorphism) Arayüz
│       ├── styles.py
│       └── views.py
├── requirements.txt            # Proje Bağımlılıkları
└── README.md                   # Proje Dokümantasyonu
```

---

## 🚀 Kurulum ve Çalıştırma

### 1. Depoyu Klonlayın
```bash
git clone https://github.com/YusufBugraTANAY/REPOSU_ADI.git
cd REPOSU_ADI
```

### 2. Bağımlılıkları Yükleyin
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı Başlatın
```bash
python -m streamlit run app.py
```

---

## 🤝 Katkıda Bulunma
Pull request'ler kabul edilir. Büyük değişiklikler için lütfen önce neyi değiştirmek istediğinizi tartışmak üzere bir konu açın.

---

## 📜 Lisans
[MIT](LICENSE)
