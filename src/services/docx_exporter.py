from io import BytesIO
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from src.prompts.question_prompts import QUESTION_PROMPTS, QUESTION_TITLES

def generate_docx_report(project_inputs, master_blueprint, draft_outputs):
    """Profesyonel biçimlendirilmiş Word (.docx) rapor belgesi oluşturur."""
    doc = Document()
    
    # Sayfa Kenar Boşlukları
    for section in doc.sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
        
    # Başlık
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f"{project_inputs.get('PROJE ADI', 'Erasmus+ Projesi')}\nKA152 Gençlik Değişimi Başvuru Taslağı")
    run.font.name = 'Calibri'
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGBColor(31, 78, 121)
    
    doc.add_paragraph().paragraph_format.space_after = Pt(20)
    
    # Proje Özeti Kutusu
    doc.add_heading("1. Proje Genel Bilgileri", level=1)
    table = doc.add_table(rows=0, cols=2)
    table.style = 'Table Grid'
    
    metadata = [
        ("Proje Adı", project_inputs.get("PROJE ADI", "")),
        ("Proje Türü", project_inputs.get("PROJE TÜRÜ", "")),
        ("Tarih ve Yer", f"{project_inputs.get('TARİH', '')} | {project_inputs.get('YER', '')}"),
        ("Katılımcı Ülkeler", project_inputs.get("ÜLKELER", "")),
        ("Başvuran Kurum", project_inputs.get("PARTNERLER", "").split("\n")[0]),
    ]
    for key, val in metadata:
        row_cells = table.add_row().cells
        row_cells[0].text = key
        row_cells[1].text = val
        row_cells[0].paragraphs[0].runs[0].font.bold = True
        
    doc.add_paragraph().paragraph_format.space_after = Pt(20)
    
    # Master Blueprint Ekranı
    if master_blueprint:
        doc.add_heading("2. Proje Ana Hikayesi ve Faaliyet Programı (Master Blueprint)", level=1)
        bp_p = doc.add_paragraph(master_blueprint)
        bp_p.style = 'Quote'
        
    doc.add_page_break()
    
    # 31 Soru Detaylı Yanıtları
    doc.add_heading("3. Erasmus+ Başvuru Formu Soruları ve Yanıtları", level=1)
    
    for agent_id in sorted(QUESTION_PROMPTS.keys(), key=lambda x: int(x)):
        q_title = QUESTION_TITLES.get(agent_id, f"Soru {agent_id}")
        content = draft_outputs.get(q_title, "")
        
        if content:
            h = doc.add_heading(q_title, level=2)
            h.paragraph_format.space_before = Pt(14)
            h.paragraph_format.space_after = Pt(6)
            
            for para in content.split("\n\n"):
                if para.strip():
                    p = doc.add_paragraph(para.strip())
                    p.paragraph_format.line_spacing = 1.15
                    p.paragraph_format.space_after = Pt(8)
                    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer
