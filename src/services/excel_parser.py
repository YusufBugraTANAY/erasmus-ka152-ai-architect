from src.data.partners_repository import find_partner_fuzzy

def parse_excel_tab_line(import_text):
    """
    Excel'den kopyalanan sekme (tab) ile ayrılmış metin satırını ayrıştırır.
    Döndürdüğü sözlük oturum değişkenlerini güncellemek için kullanılır.
    """
    if not import_text:
        return None, "Boş metin."
        
    try:
        line = import_text.strip().split('\n')[0]
        cols = line.split('\t')
        
        if len(cols) < 5:
            return None, f"Yetersiz sütun sayısı ({len(cols)} algılandı, en az 5 gerekli)."
            
        topic = cols[0].strip().strip('"') if len(cols) > 0 else ""
        name = cols[1].strip().strip('"') if len(cols) > 1 else ""
        
        raw_date = cols[2].strip().strip('"') if len(cols) > 2 else ""
        days = cols[3].strip().strip('"') if len(cols) > 3 else ""
        date_str = f"{raw_date} ({days} Gün)" if days else raw_date
        
        place = cols[4].strip().strip('"') if len(cols) > 4 else ""
        outputs = cols[5].strip().strip('"') if len(cols) > 5 else ""
        participants = cols[6].strip().strip('"') if len(cols) > 6 else ""
        countries = cols[7].strip().strip('"') if len(cols) > 7 else ""
        
        applicant = find_partner_fuzzy(cols[8]) if len(cols) > 8 else None
        host = find_partner_fuzzy(cols[9]) if len(cols) > 9 else None
        
        other_partners = []
        for idx in range(10, 14):
            if len(cols) > idx:
                p_matched = find_partner_fuzzy(cols[idx])
                if p_matched and p_matched not in other_partners:
                    other_partners.append(p_matched)
                    
        parsed_data = {
            "p_topic": topic,
            "p_name": name,
            "p_date": date_str,
            "p_place": place,
            "p_outputs": outputs,
            "p_participants": participants,
            "p_countries": countries,
            "p_applicant": applicant or "Listeden Seçiniz",
            "p_host": host or "Listeden Seçiniz",
            "p_other_partners": other_partners
        }
        return parsed_data, None
    except Exception as e:
        return None, f"Ayrıştırma hatası: {e}"
