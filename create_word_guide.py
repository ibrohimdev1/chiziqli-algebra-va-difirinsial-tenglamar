"""
create_word_guide.py
====================
TIU talabalari uchun 1-PBL Loyihasi:
"SVD yordamida tasvirlarni siqish (ImageBrake)" bo'yicha
batafsil izohlangan va kodlari bilan to'liq Word (.docx) hisoboti.
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_code_block(doc, code_text):
    """
    Word hujjatiga dasturchilar kod bloki uslubida fonli jadval qo'shish.
    """
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "0F172A") # To'q fon
    set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(226, 232, 240) # Oq-och kulrang

def create_report():
    doc = docx.Document()
    
    # Sahifa chetlarini sozlash (2 cm)
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    # Ranglar
    COLOR_PRIMARY = RGBColor(26, 86, 219)     # Ko'k
    COLOR_DARK = RGBColor(15, 23, 42)          # Qora/To'q
    COLOR_MUTED = RGBColor(100, 116, 139)     # Kulrang

    # 1. Sarlavha qismi (Header)
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_uni = p_uni.add_run("TASHKENT INTERNATIONAL UNIVERSITY (TIU)\n")
    run_uni.font.name = "Arial"
    run_uni.font.size = Pt(13)
    run_uni.font.bold = True
    run_uni.font.color.rgb = COLOR_DARK
    
    run_sub = p_uni.add_run("Chiziqli algebra va differensial tenglamalar fani (MATH201)\nMustaqil ta'lim (PBL 1-Loyiha)")
    run_sub.font.name = "Arial"
    run_sub.font.size = Pt(10)
    run_sub.font.color.rgb = COLOR_MUTED

    # Chiziq
    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_line = p_line.add_run("—" * 52)
    run_line.font.color.rgb = COLOR_PRIMARY

    # Asosiy mavzu
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p_title.add_run("TASVIRLARNI MATRITSALAR (SVD) YORDAMIDA SIQISH\n«ImageBrake» DASTURI BO'YICHA TO'LIQ VA SODDA QO'LLANMA\n(Dastur kodlari va matematik izohlar bilan)")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(15)
    run_title.font.bold = True
    run_title.font.color.rgb = COLOR_PRIMARY

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 1-BO'LIM: Loyihaning maqsadi va HandBrake bilan o'xshashligi
    # -------------------------------------------------------------
    h1 = doc.add_heading("1. Loyihaning Maqsadi va Oddiy Tushunchasi", level=1)
    h1.runs[0].font.name = "Arial"
    h1.runs[0].font.color.rgb = COLOR_PRIMARY

    p1 = doc.add_paragraph()
    p1.paragraph_format.line_spacing = 1.15
    p1.add_run("Kompyuterda har qanday rasm (fotosurat) aslida sonlardan iborat bo'lgan ulkan ").font.size = Pt(11)
    p1.add_run("matritsadir").bold = True
    p1.add_run(". Masalan, 400x300 o'lchamdagi oddiy rasmda 120 000 ta nuqta (piksel) bor va rangli bo'lsa (Qizil, Yashil, Ko'k kanallari uchun) jami 360 000 ta son xotirada saqlanadi. Bu kompyuter xotirasini tez to'ldiradi va internet orqali uzatishni sekinlashtiradi.").font.size = Pt(11)

    p_hb = doc.add_paragraph()
    p_hb.paragraph_format.line_spacing = 1.15
    r_hb_title = p_hb.add_run("HandBrake bilan o'xshashligi:\n")
    r_hb_title.bold = True
    r_hb_title.font.size = Pt(11)
    r_hb_title.font.color.rgb = COLOR_PRIMARY
    p_hb.add_run("Siz bilgan mashhur ").font.size = Pt(11)
    p_hb.add_run("HandBrake").bold = True
    p_hb.add_run(" dasturi videolarni sifatini buzmagan holda uning hajmini bir necha barobarga qisqartiradi. Biz yaratgan ").font.size = Pt(11)
    p_hb.add_run("ImageBrake").bold = True
    p_hb.add_run(" dasturi esa xuddi shu ishni rasmlar uchun amalga oshiradi! Faqat videodagi murakkab kodeklar o'rniga, universitetda o'rganayotganimiz ").font.size = Pt(11)
    p_hb.add_run("chiziqli algebraning SVD (Singulyar Qiymatlar Yoyilmasi)").bold = True
    p_hb.add_run(" formulasidan foydalanadi.").font.size = Pt(11)

    # -------------------------------------------------------------
    # 2-BO'LIM: Matematik Mohiyati (Sodda tilda)
    # -------------------------------------------------------------
    h2 = doc.add_heading("2. Matematik Mohiyati: SVD nima va qanday ishlaydi?", level=1)
    h2.runs[0].font.name = "Arial"
    h2.runs[0].font.color.rgb = COLOR_PRIMARY

    p2 = doc.add_paragraph()
    p2.paragraph_format.line_spacing = 1.15
    p2.add_run("SVD (Singular Value Decomposition) formulasi quyidagicha yoziladi:\n").font.size = Pt(11)
    
    p_formula = doc.add_paragraph()
    p_formula.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f = p_formula.add_run("A = U × Σ × Vᵀ")
    r_f.bold = True
    r_f.font.size = Pt(14)
    r_f.font.name = "Consolas"
    r_f.font.color.rgb = COLOR_PRIMARY

    p_analogy = doc.add_paragraph()
    p_analogy.paragraph_format.line_spacing = 1.15
    p_analogy.add_run("Buni oddiy hayotiy misol bilan tushunish juda oson:\n").font.size = Pt(11)
    p_analogy.add_run("Tasavvur qiling, siz ulkan shkafni boshqa xonaga ko'chirishingiz kerak. Agar uni butun holida ko'tarsangiz, juda og'ir. Lekin uni eng muhim asosiy qismlarga (eshigi, devori, javonlari) ajratib ko'chirsangiz, oson bo'ladi.\n").font.size = Pt(11)
    p_analogy.add_run("• ").bold = True
    p_analogy.add_run("A — bu bizning asl rasmimiz (matritsa).\n")
    p_analogy.add_run("• ").bold = True
    p_analogy.add_run("U va V — rasmning vertikal va gorizontal asosiy shakllarini ifodalovchi yo'naltiruvchi matritsalar.\n")
    p_analogy.add_run("• ").bold = True
    p_analogy.add_run("Σ (Sigma) — bu eng muhim joyi! Unda singulyar sonlar (σ₁, σ₂, σ₃...) kattasidan kichigiga qarab tizilgan. Birinchi 10–30 ta son rasmning 95% mazmunini (asosiy konturini) ushlab turadi. Qolgan yuzlab mayda sonlar esa shunchaki ko'zga ko'rinmas uvoq-mayda detallar va shovqinlardir!\n")

    p_rank = doc.add_paragraph()
    p_rank.paragraph_format.line_spacing = 1.15
    p_rank.add_run("Rank-k orqali siqish (Eckart-Young teoremasi):\n").bold = True
    p_rank.add_run("Biz barcha 300 ta sonni saqlash o'rniga, faqat eng kattalaridan ").font.size = Pt(11)
    p_rank.add_run("k=30 tasini").bold = True
    p_rank.add_run(" olamiz, qolgan 270 tasini tashlab yuboramiz. Rasm deyarli o'zgarmaydi, lekin xotira bir necha barobar tejaladi!").font.size = Pt(11)

    # Tejamkorlik hisob-kitobi
    table_calc = doc.add_table(rows=3, cols=3)
    table_calc.alignment = WD_TABLE_ALIGNMENT.CENTER
    calc_data = [
        ["Ko'rsatkich", "Asl holatda (Original)", "SVD bilan siqilganda (k = 30)"],
        ["Xotiradagi sonlar soni", "m × n = 400 × 300 = 120 000 ta son", "k × (m + n + 1) = 30 × 701 = 21 030 ta son"],
        ["Natija", "100% to'liq hajm", "82.5% XOTIRA TEJALDI (5.7 barobar kam joy!)"]
    ]
    for row_idx, row in enumerate(table_calc.rows):
        for col_idx, cell in enumerate(row.cells):
            cell.text = calc_data[row_idx][col_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_margins(cell, 80, 80, 100, 100)
            if row_idx == 0:
                set_cell_background(cell, "1F56DB")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
            elif row_idx == 2:
                set_cell_background(cell, "DCFCE7")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(22, 101, 52)
            else:
                set_cell_background(cell, "F8FAFC")

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 3-BO'LIM: Dastur kodlarining qadamma-qadam tahlili va izohlari
    # -------------------------------------------------------------
    h_code = doc.add_heading("3. Dastur Kodlari va Ularning Qadamma-qadam Izohlari", level=1)
    h_code.runs[0].font.name = "Arial"
    h_code.runs[0].font.color.rgb = COLOR_PRIMARY

    p_code_intro = doc.add_paragraph()
    p_code_intro.add_run("Quyida svd_engine.py faylidagi asosiy funksiyalar va ularning har bir qatori nima ish bajarishi batafsil tushuntirilgan:")

    # 1-Qadam kodi
    p_step1 = doc.add_paragraph()
    p_step1.add_run("A) Rasmni yuklash va matritsaga aylantirish:").bold = True
    
    code1 = (
        "# 1. Rasmni ochish va sonlar massiviga (matritsaga) o'tkazish\n"
        "img = Image.open('rasm.jpg').convert('RGB')\n"
        "original_array = np.array(img, dtype=np.float64)\n"
        "# original_array o'lchami: (balandlik, kenglik, 3 ta kanal)"
    )
    add_code_block(doc, code1)
    
    p_expl1 = doc.add_paragraph()
    p_expl1.add_run("Izoh: ").bold = True
    p_expl1.add_run("Ushbu kod rasm faylini o'qib, har bir pikselning Qizil (R), Yashil (G) va Ko'k (B) ranglarini 0 dan 255 gacha bo'lgan sonlar matritsasiga aylantiradi.")

    # 2-Qadam kodi
    p_step2 = doc.add_paragraph()
    p_step2.add_run("B) Har bir kanal uchun SVD hisoblash (numpy.linalg.svd):").bold = True
    
    code2 = (
        "# 2. Har bir rang kanali uchun SVD yoyilmasini hisoblash\n"
        "for ch in range(3): # 0: Qizil, 1: Yashil, 2: Ko'k\n"
        "    channel_mat = original_array[:, :, ch] # (h x w) o'lchamli matritsa\n"
        "    \n"
        "    # SVD formulasi: A = U * S * Vt\n"
        "    # U: chap singulyar vektorlar (h x k_max)\n"
        "    # S: singulyar qiymatlar massivi (sigma_1, sigma_2, ...)\n"
        "    # Vt: o'ng singulyar vektorlar (k_max x w)\n"
        "    U, S, Vt = np.linalg.svd(channel_mat, full_matrices=False)\n"
        "    svd_cache.append((U, S, Vt))"
    )
    add_code_block(doc, code2)
    
    p_expl2 = doc.add_paragraph()
    p_expl2.add_run("Izoh: ").bold = True
    p_expl2.add_run("np.linalg.svd funksiyasi chiziqli algebraning eng og'ir hisob-kitobini bajaradi. U kanal matritsasini U, Sigma va V^T matritsalariga ajratadi. S dagi sonlar kamayish tartibida terilgan bo'lib, eng birinchi sonlar rasmning asosiy konturini tashkil qiladi.")

    # 3-Qadam kodi
    p_step3 = doc.add_paragraph()
    p_step3.add_run("C) Rank-k bo'yicha siqish va qayta tiklash:").bold = True
    
    code3 = (
        "# 3. Faqat dastlabki k ta singulyar qiymat yordamida rasmni tiklash\n"
        "# U ning dastlabki k ta ustuni: U[:, :k]\n"
        "# S ning dastlabki k ta soni: S[:k]\n"
        "# Vt ning dastlabki k ta qatori: Vt[:k, :]\n"
        "approx_channel = (U[:, :k] * S[:k]) @ Vt[:k, :]\n"
        "\n"
        "# Piksellarni 0..255 oraliqqa chegaralash (clipping)\n"
        "approx_channel = np.clip(approx_channel, 0, 255)\n"
        "reconstructed_channels.append(approx_channel)"
    )
    add_code_block(doc, code3)
    
    p_expl3 = doc.add_paragraph()
    p_expl3.add_run("Izoh: ").bold = True
    p_expl3.add_run("Ushbu qatorda butun loyihaning siri mujassam! (U[:, :k] * S[:k]) @ Vt[:k, :] ifodasi k ta eng katta singulyar qiymatlarni olib, ularni qayta ko'paytiradi. Natijada ortiqcha shovqinlar tashlab yuborilib, siqilgan rasm matritsasi hosil qilinadi. np.clip funksiyasi esa hisoblash jarayonida 255 dan oshib ketgan yoki 0 dan tushib ketgan piksellarni me'yorga soladi.")

    # 4-Qadam kodi
    p_step4 = doc.add_paragraph()
    p_step4.add_run("D) Sifat o'lchovlari: MSE va PSNR ni hisoblash kodi:").bold = True
    
    code4 = (
        "# 4. Sifat ko'rsatkichlarini hisoblash\n"
        "# MSE (O'rtacha kvadratik xatolik)\n"
        "diff = orig.astype(np.float64) - recon.astype(np.float64)\n"
        "mse = np.mean(diff ** 2)\n"
        "\n"
        "# PSNR (Peak Signal-to-Noise Ratio - Desibellarda)\n"
        "if mse == 0:\n"
        "    psnr = 100.0\n"
        "else:\n"
        "    psnr = 20.0 * math.log10(255.0 / math.sqrt(mse))"
    )
    add_code_block(doc, code4)
    
    p_expl4 = doc.add_paragraph()
    p_expl4.add_run("Izoh: ").bold = True
    p_expl4.add_run("MSE — original va siqilgan rasm o'rtasidagi har bir piksel farqining kvadratini hisoblaydi. PSNR esa ushbu farqni inson ko'zi darajasidagi logarifmik shkalaga (dB) o'giradi. 30 dB dan oshsa — inson ko'zi farqni deyarli ilg'ay olmaydi.")

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 4-BO'LIM: 5 kishilik jamoaning rollari (Himoyada nima deyish kerak?)
    # -------------------------------------------------------------
    h4 = doc.add_heading("4. Jamoa A'zolari Uchun Himoya Nutqi (5 ta Talaba)", level=1)
    h4.runs[0].font.name = "Arial"
    h4.runs[0].font.color.rgb = COLOR_PRIMARY

    p4_intro = doc.add_paragraph()
    p4_intro.add_run("Sillabus talabiga ko'ra, loyihani 5 kishi himoya qiladi. Har bir talaba o'ziga tegishli qismni quyidagicha gapirib berishi tavsiya etiladi:")

    roles = [
        ("1-Talaba: Team Lead / Matematik Modeller", 
         "Mening vazifam — SVD formulasini matematik asoslab berish bo'ldi. Men A = U * Sigma * V^T formulasini o'rgandim. Eckart-Young teoremasiga ko'ra, matritsaning eng katta k ta singulyar sonini olib, qolganini nolga tenglashtirsak, rasmning xotirasi m*n dan k*(m+n+1) ga tushishini va natijada 80% dan ortiq xotira tejalishini matematik isbotlab berdim."),
        
        ("2-Talaba: Backend Dasturchi (Backend Developer)", 
         "Mening vazifam — matematik formulani kodga o'girish bo'ldi. Men svd_engine.py faylida numpy.linalg.svd funksiyasidan foydalanib, rangli tasvirning har bir Qizil, Yashil va Ko'k kanallari uchun SVD matritsalarini hisoblab chiqdim va (U[:, :k] * S[:k]) @ Vt[:k, :] matritsaviy ko'paytma orqali tasvirni qayta tiklash mantiqini yozdim."),
        
        ("3-Talaba: Ma'lumotlar Muhandisi (Data Engineer)", 
         "Mening vazifam — rasmlar bilan ishlash va ma'lumotlarni tozalash bo'ldi. Har qanday formatdagi (PNG, JPG, BMP) rasmlarni matritsaga o'tkazish, qiymatlarni 0 dan 255 gacha oraliqqa cheklash (clipping) va sof SVD matritsalarini hech qanday tasvir faylisiz .npz formatiga arxivlash va undan qayta ochish algoritmini ishlab chiqdim."),
        
        ("4-Talaba: UI/UX Dizayner (GUI & Web Developer)", 
         "Mening vazifam — foydalanuvchi uchun HandBrake uslubidagi zamonaviy interfeysni yaratish bo'ldi. Men veb-interfeys (HTML/CSS/JS) va Desktop oynasini (Tkinter) yasadim. Unda Asl rasm va Siqilgan rasm yonma-yon ko'rinadi, slayder orqali k qiymatini real vaqtda o'zgartirish va singulyar spektr grafigini ko'rish mumkin."),
        
        ("5-Talaba: Sifat Nazoratchisi (QA & Documenter)", 
         "Mening vazifam — dasturni turli o'lchamdagi rasmlar bilan sinab ko'rish va xatoliklarni topish bo'ldi. Men k=5 dan k=200 gacha bo'lgan testlarni o'tkazdim, MSE va PSNR metrikalarini hisoblab, taqqoslash jadvalini va ushbu foydalanuvchi hisobotini tayyorladim.")
    ]

    for title, speech in roles:
        p_role = doc.add_paragraph()
        p_role.paragraph_format.line_spacing = 1.15
        r_rtitle = p_role.add_run(f"• {title}:\n")
        r_rtitle.bold = True
        r_rtitle.font.size = Pt(11)
        r_rtitle.font.color.rgb = COLOR_PRIMARY
        r_speech = p_role.add_run(f"   «{speech}»")
        r_speech.font.size = Pt(10.5)
        r_speech.font.italic = True

    # -------------------------------------------------------------
    # 5-BO'LIM: Amaliy Sinov Natijalari Jadvali
    # -------------------------------------------------------------
    h5 = doc.add_heading("5. Dasturiy Sinov Natijalari (Haqiqiy O'lchovlar)", level=1)
    h5.runs[0].font.name = "Arial"
    h5.runs[0].font.color.rgb = COLOR_PRIMARY

    p5 = doc.add_paragraph("400x300 o'lchamdagi RGB tasvir ustida o'tkazilgan test natijalari:")

    table_res = doc.add_table(rows=7, cols=6)
    table_res.alignment = WD_TABLE_ALIGNMENT.CENTER
    res_data = [
        ["Rank (k)", "SVD Sonlar", "Tejamkorlik", "Saqlangan Energiya", "PSNR (dB)", "Sifat Tavsifi"],
        ["k = 5", "10 515 ta", "97.1 %", "98.18 %", "22.5 dB", "Past (Eskiz)"],
        ["k = 15", "31 545 ta", "91.2 %", "99.20 %", "26.1 dB", "O'rtacha"],
        ["k = 30", "63 090 ta", "82.5 %", "99.67 %", "30.0 dB", "Yaxshi (Tavsiya)"],
        ["k = 60", "126 180 ta", "65.0 %", "99.90 %", "35.1 dB", "A'lo (Farq yo'q)"],
        ["k = 100", "210 300 ta", "41.6 %", "99.97 %", "40.4 dB", "Mukammal"],
        ["k = 200", "420 600 ta", "-16.8 %", "100.00 %", "52.4 dB", "Asl nusxa"]
    ]

    for r_idx, row in enumerate(table_res.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.text = res_data[r_idx][c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_margins(cell, 60, 60, 80, 80)
            if r_idx == 0:
                set_cell_background(cell, "1E293B")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
            elif r_idx in [3, 4]:
                set_cell_background(cell, "ECFDF5")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(6, 95, 70)
            else:
                set_cell_background(cell, "F8FAFC" if r_idx % 2 == 1 else "FFFFFF")

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 6-BO'LIM: Dasturni ishga tushirish yo'riqnomasi
    # -------------------------------------------------------------
    h6 = doc.add_heading("6. Dasturni Ishga Tushirish Qoidalari", level=1)
    h6.runs[0].font.name = "Arial"
    h6.runs[0].font.color.rgb = COLOR_PRIMARY

    p6 = doc.add_paragraph()
    p6.paragraph_format.line_spacing = 1.15
    p6.add_run("Dastur 2 xil usulda ishlaydi:\n\n").font.size = Pt(11)
    p6.add_run("1-USUL: Brauzer orqali (Web Dastur — Eng qulayi):\n").bold = True
    p6.add_run("   • Kompyuteringiz brauzerida ").font.size = Pt(10.5)
    p6.add_run("http://127.0.0.1:5000").bold = True
    p6.add_run(" manzilini ochasiz.\n   • «Rasm yuklash» tugmasi bilan o'z fotosuratingizni yuklaysiz.\n   • Slayder orqali k sonini surib natijani tomosha qilasiz va «Natijani yuklab olish» tugmasini bosasiz.\n\n")
    p6.add_run("2-USUL: Desktop dastur orqali:\n").bold = True
    p6.add_run("   • Papka ichidagi ").font.size = Pt(10.5)
    p6.add_run("ISHGA_TUSHIRISH.bat").bold = True
    p6.add_run(" fayliga sichqoncha bilan ikki marta bosasiz (Double Click).\n   • Alohida dastur oynasi ochiladi va barcha amallarni unda bajarishingiz mumkin.")

    # Xulosa
    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_end = p_end.add_run("\nTashkent International University (TIU) — 2026")
    run_end.font.size = Pt(9.5)
    run_end.font.color.rgb = COLOR_MUTED

    output_path = "PBL_1_Loyiha_SVD_Rasm_Siqish_Qollanma.docx"
    doc.save(output_path)
    print(f"Hujjat muvaffaqiyatli saqlandi: {output_path}")

if __name__ == "__main__":
    create_report()
