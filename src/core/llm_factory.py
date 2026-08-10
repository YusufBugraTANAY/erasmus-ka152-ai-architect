import time
import google.generativeai as genai
import openai

class UnifiedResponse:
    def __init__(self, text):
        self.text = text

def setup_llm(api_provider, api_key, model_type, custom_base_url=None):
    """API istemcisini yapılandırır ve nesne/konfigürasyon sözlüğü döndürür."""
    provider_lower = str(api_provider).lower()
    
    if "ollama" in provider_lower:
        base_url = custom_base_url or "http://localhost:11434/v1"
        if not base_url.endswith("/v1"):
            base_url = base_url.rstrip("/") + "/v1"
        return {
            "provider": "ollama",
            "model": model_type,
            "api_key": "ollama",
            "base_url": base_url
        }
    elif "gemini" in provider_lower:
        genai.configure(api_key=api_key)
        return genai.GenerativeModel(model_type)
    elif "deepseek" in provider_lower:
        return {
            "provider": "deepseek",
            "model": model_type,
            "api_key": api_key,
            "base_url": "https://api.deepseek.com"
        }
    elif "anthropic" in provider_lower or "claude" in provider_lower:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=api_key)
            return {
                "provider": "anthropic",
                "client": client,
                "model": model_type
            }
        except ImportError:
            raise Exception("anthropic kütüphanesi yüklü değil. pip install anthropic çalıştırın.")
    else:
        # Default OpenAI
        return {
            "provider": "openai",
            "model": model_type,
            "api_key": api_key,
            "base_url": "https://api.openai.com/v1"
        }

def generate_with_retry(model_config, prompt, status_container=None, retries=3, **kwargs):
    """API ve Yerel Modeller için güvenli istek ve yeniden deneme mekanizması."""
    is_gemini = hasattr(model_config, "generate_content")
    
    for attempt in range(retries):
        try:
            if is_gemini:
                return model_config.generate_content(prompt, **kwargs)
                
            elif isinstance(model_config, dict):
                provider = model_config.get("provider")
                
                if provider == "anthropic":
                    client = model_config["client"]
                    model_name = model_config["model"]
                    final_prompt = prompt[0] if isinstance(prompt, list) else prompt
                    response = client.messages.create(
                        model=model_name,
                        max_tokens=kwargs.get("generation_config", {}).get("max_output_tokens", 4000),
                        temperature=kwargs.get("generation_config", {}).get("temperature", 0.7),
                        messages=[{"role": "user", "content": final_prompt}]
                    )
                    return UnifiedResponse(response.content[0].text)
                    
                else:
                    # Ollama, DeepSeek, OpenAI (OpenAI Compatible Clients)
                    api_key = model_config.get("api_key", "ollama")
                    base_url = model_config.get("base_url")
                    model_name = model_config.get("model")
                    
                    client = openai.Client(api_key=api_key, base_url=base_url)
                    gen_config = kwargs.get("generation_config", {})
                    temperature = gen_config.get("temperature", 0.7)
                    max_tokens = gen_config.get("max_output_tokens", 4000)
                    
                    final_prompt = prompt[0] if isinstance(prompt, list) else prompt
                    
                    # Chat API'lerinde tetikleyici olarak "user" rolü zorunludur!
                    response = client.chat.completions.create(
                        model=model_name,
                        messages=[
                            {"role": "system", "content": "Sen kıdemli bir AB Erasmus+ KA152 Gençlik Değişimi proje uzmanısın."},
                            {"role": "user", "content": final_prompt}
                        ],
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    return UnifiedResponse(response.choices[0].message.content)
            else:
                raise Exception(f"Bilinmeyen model konfigürasyonu: {type(model_config)}")
                
        except Exception as e:
            error_msg = str(e).lower()
            if "429" in error_msg or "quota" in error_msg or "rate limit" in error_msg:
                wait_time = 20 * (attempt + 1)
                if status_container:
                    with status_container:
                        import streamlit as st
                        st.warning(f"⚠️ API Kotası Uyarısı ({error_msg[:60]}). {wait_time}s beklenip deneniyor... (Deneme {attempt+1}/{retries})")
                time.sleep(wait_time)
            else:
                raise e
    raise Exception("Model isteği başarısız oldu.")
