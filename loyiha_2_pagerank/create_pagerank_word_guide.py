"""
create_pagerank_word_guide.py
=============================
TIU talabalari uchun 2-PBL Loyihasi:
"Qidiruv tizimlari asosi (Google PageRank)" bo'yicha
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
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "0F172A")
    set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
    p = cell.paragraphs[0]
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(226, 232, 240)

def create_report():
    doc = docx.Document()
    
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    COLOR_PRIMARY = RGBColor(37, 99, 235)     # Ko'k
    COLOR_DARK = RGBColor(15, 23, 42)          # Qora
    COLOR_MUTED = RGBColor(100, 116, 139)     # Kulrang

    # 1. Sarlavha qismi (Header)
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_uni = p_uni.add_run("TASHKENT INTERNATIONAL UNIVERSITY (TIU)\n")
    run_uni.font.name = "Arial"
    run_uni.font.size = Pt(13)
    run_uni.font.bold = True
    run_uni.font.color.rgb = COLOR_DARK
    
    run_sub = p_uni.add_run("Chiziqli algebra va differensial tenglamalar fani (MATH201)\nMustaqil ta'lim (PBL 2-Loyiha)")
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
    run_title = p_title.add_run("QIDIRUV TIZIMLARI ASOSI (GOOGLE PAGERANK)\nXOS SONLAR VA XOS VEKTORLAR YORDAMIDA VEB-SAYTLARNI REYTINGLASH\n(Dastur kodlari va matematik izohlar bilan)")
    run_title.font.name = "Arial"
    run_title.font.size = Pt(15)
    run_title.font.bold = True
    run_title.font.color.rgb = COLOR_PRIMARY

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 1-BO'LIM: Loyihaning maqsadi va Hayotiy tushunchasi
    # -------------------------------------------------------------
    h1 = doc.add_heading("1. Loyihaning Maqsadi va Oddiy Tushunchasi", level=1)
    h1.runs[0].font.name = "Arial"
    h1.runs[0].font.color.rgb = COLOR_PRIMARY

    p1 = doc.add_paragraph()
    p1.paragraph_format.line_spacing = 1.15
    p1.add_run("Internetda milliardlab veb-sahifalar mavjud. Qidiruv tizimi (masalan, Google) qaysi sayt haqiqatdan ham ishonchli va nufuzli ekanini qanday biladi? 1998-yilda Google asoschilari Larri Peyj (Larry Page) va Sergey Brin inqilobiy g'oyani o'ylab topdilar: ").font.size = Pt(11)
    p1.add_run("«Bir sayt boshqa saytga havola (link) bersa, bu unga berilgan ovozdir!»").bold = True

    p_vote = doc.add_paragraph()
    p_vote.paragraph_format.line_spacing = 1.15
    p_vote.add_run("Hayotiy misol:\n").bold = True
    p_vote.add_run("Tasavvur qiling, ilmiy anjumanda 100 ta olim bor. Agar biror yosh tadqiqotchining ishiga oddiy talaba havola qilsa, uning nufuzi biroz oshadi. Lekin agar uning maqolasiga dunyoga mashhur Nobel mukofoti laureati havola bersa-chi? Albatta, uning nufuzi birdaniga osmonga ko'tariladi!\nPageRank aynan shu mantiq ustiga qurilgan: ").font.size = Pt(11)
    p_vote.add_run("saytning nufuzi faqat unga berilgan havolalar soniga emas, balki havola berayotgan saytlarning o'z nufuziga ham bog'liq!").bold = True

    # -------------------------------------------------------------
    # 2-BO'LIM: Matematik Mohiyati (Xos sonlar va xos vektorlar)
    # -------------------------------------------------------------
    h2 = doc.add_heading("2. Matematik Mohiyati: Xos Sonlar va Xos Vektorlar", level=1)
    h2.runs[0].font.name = "Arial"
    h2.runs[0].font.color.rgb = COLOR_PRIMARY

    p2 = doc.add_paragraph()
    p2.paragraph_format.line_spacing = 1.15
    p2.add_run("Chiziqli algebradagi eng mashhur tenglama: ").font.size = Pt(11)

    p_formula = doc.add_paragraph()
    p_formula.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f = p_formula.add_run("G × r = λ × r")
    r_f.bold = True
    r_f.font.size = Pt(14)
    r_f.font.name = "Consolas"
    r_f.font.color.rgb = COLOR_PRIMARY

    p_math_expl = doc.add_paragraph()
    p_math_expl.paragraph_format.line_spacing = 1.15
    p_math_expl.add_run("Bu yerda:\n").font.size = Pt(11)
    p_math_expl.add_run("• ").bold = True
    p_math_expl.add_run("M — Stoxastik o'tish matritsasi (Transition Matrix). Uning har bir ustuni yig'indisi 1 ga teng (ehtimolliklar yig'indisi).\n")
    p_math_expl.add_run("• ").bold = True
    p_math_expl.add_run("d — Damping factor (d = 0.85). Tasodifiy foydalanuvchi 85% ehtimol bilan havolalar bo'yicha yuradi, 15% ehtimol bilan ixtiyoriy boshqa saytga sakraydi.\n")
    p_math_expl.add_run("• ").bold = True
    p_math_expl.add_run("G — Google matritsasi: G = d*M + ((1-d)/N)*E.\n")
    p_math_expl.add_run("• ").bold = True
    p_math_expl.add_run("λ (Lambda) — Perron-Frobenius teoremasiga ko'ra, G stoxastik matritsasining eng katta (dominant) xos qiymati AYNAN λ = 1 ga teng bo'ladi!\n")
    p_math_expl.add_run("• ").bold = True
    p_math_expl.add_run("r — Ushbu λ = 1 ga mos keluvchi xos vektor (Statsionar ehtimollik vektori). Aynan shu vektor har bir veb-saytning PageRank ballini bildiradi!")

    # -------------------------------------------------------------
    # 3-BO'LIM: Dastur kodlari va izohlari
    # -------------------------------------------------------------
    h3 = doc.add_heading("3. Dastur Kodlari va Ularning Qadamma-qadam Izohlari", level=1)
    h3.runs[0].font.name = "Arial"
    h3.runs[0].font.color.rgb = COLOR_PRIMARY

    # A) Matritsalarni qurish
    p_s1 = doc.add_paragraph()
    p_s1.add_run("A) Stoxastik o'tish matritsasi (M) va Google matritsasini (G) tuzish:").bold = True
    
    code1 = (
        "# 1. Qo'shnilik matritsasini stoxastik M matritsaga aylantirish\n"
        "for j in range(N):\n"
        "    if out_degrees[j] > 0:\n"
        "        M[:, j] = A[:, j] / out_degrees[j] # Havolalarga teng taqsimlash\n"
        "    else:\n"
        "        M[:, j] = 1.0 / N # Tupik sayt (Dangling node) uchun\n"
        "\n"
        "# 2. Google matritsasi G = d * M + ((1 - d) / N) * E\n"
        "E = np.ones((N, N))\n"
        "G = d * M + ((1.0 - d) / N) * E"
    )
    add_code_block(doc, code1)
    
    p_ex1 = doc.add_paragraph()
    p_ex1.add_run("Izoh: ").bold = True
    p_ex1.add_run("Agar biror saytda 4 ta havola bo'lsa, har bir havola bo'yicha ketish ehtimoli 1/4 (25%) bo'ladi. Google matritsasi G esa foydalanuvchining havolalar bo'ylab sayohatini (85%) va tasodifiy sakrashini (15%) birlashtirib, uzluksiz Markov zanjirini hosil qiladi.")

    # B) Quvvat iteratsiyasi
    p_s2 = doc.add_paragraph()
    p_s2.add_run("B) Quvvat iteratsiyasi (Power Iteration) orqali xos vektorni topish:").bold = True
    
    code2 = (
        "# Boshlang'ich vektor: barcha saytlarga teng ehtimollik (1 / N)\n"
        "r = np.ones(N) / N\n"
        "\n"
        "for step in range(max_iter):\n"
        "    # Yangi PageRank vektori: r_{t+1} = d * M * r_t + (1 - d) / N\n"
        "    r_new = d * (M @ r) + ((1.0 - d) / N)\n"
        "    r_new = r_new / np.sum(r_new) # Normalizatsiya (yig'indi = 1.0)\n"
        "    \n"
        "    # Agar vektor o'zgarmay qolsa (yaqinlashsa), to'xtaymiz\n"
        "    if np.sum(np.abs(r_new - r)) < 1e-6:\n"
        "        break\n"
        "    r = r_new"
    )
    add_code_block(doc, code2)
    
    p_ex2 = doc.add_paragraph()
    p_ex2.add_run("Izoh: ").bold = True
    p_ex2.add_run("Quvvat iteratsiyasi — chiziqli algebraning eng katta xos qiymatga mos xos vektorni topish usulidir. Har bir qadamda vektor matritsaga ko'paytirilib boriladi va 15-20 ta qadamdan so'ng vektor qimirlamay qoladi (statsionar holat). Bu statsionar vektor saytlarning haqiqiy nufuz ballaridir.")

    # C) Aniq xos vektor topish
    p_s3 = doc.add_paragraph()
    p_s3.add_run("C) Aniq algebraik xos vektor usuli (np.linalg.eig):").bold = True
    
    code3 = (
        "# numpy orqali barcha xos son va xos vektorlarni topish\n"
        "eigenvalues, eigenvectors = np.linalg.eig(G)\n"
        "\n"
        "# lambda = 1.0 ga eng yaqin xos son indeksini topamiz\n"
        "idx = np.argmin(np.abs(eigenvalues - 1.0))\n"
        "dominant_vector = np.real(eigenvectors[:, idx])\n"
        "dominant_vector = dominant_vector / np.sum(dominant_vector)"
    )
    add_code_block(doc, code3)
    
    p_ex3 = doc.add_paragraph()
    p_ex3.add_run("Izoh: ").bold = True
    p_ex3.add_run("Ushbu funksiya to'g'ridan-to'g'ri G matritsasining spektral yoyilmasini hisoblab, dominant xos son aynan 1.0 ekanini va unga mos xos vektor Quvvat iteratsiyasi bergan natija bilan 100% bir xil chiqishini matematik isbotlaydi.")

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 4-BO'LIM: 5 Talaba Uchun Himoya Nutqi (PBL Rollari)
    # -------------------------------------------------------------
    h4 = doc.add_heading("4. Jamoa A'zolari Uchun Himoya Nutqi (5 ta Talaba)", level=1)
    h4.runs[0].font.name = "Arial"
    h4.runs[0].font.color.rgb = COLOR_PRIMARY

    roles = [
        ("1-Talaba: Team Lead / Matematik Modeller", 
         "Mening vazifam — PageRank algoritmining chiziqli algebraik modelini ishlab chiqish bo'ldi. Men G*r = lambda*r xos vektor tenglamasini va Perron-Frobenius teoremasiga ko'ra Google matritsasining eng katta xos soni lambda = 1 ga teng ekanini isbotlab berdim. Ushbu xos soniga mos keluvchi xos vektor har bir veb-saytning PageRank nufuzini belgilaydi."),
        
        ("2-Talaba: Backend Dasturchi (Backend Developer)", 
         "Mening vazifam — pagerank_engine.py faylida algoritmni kodga o'girish bo'ldi. Men ustun-stoxastik M matritsasini, Google matritsasi G ni va Quvvat iteratsiyasi (Power Iteration) orqali r_{t+1} = d*M*r_t + (1-d)/N formulasini kodladim. Shuningdek, np.linalg.eig orqali algebraik xos vektorni hisoblab, ikkala usul bir xil natija berishini ko'rsatdim."),
        
        ("3-Talaba: Ma'lumotlar Muhandisi (Data Engineer)", 
         "Mening vazifam — veb-tarmoq topologiyasini va havolalar grafigini modellashtirish bo'ldi. Men Dangling nodes (hech qayerga havola bermaydigan tupik saytlar) va Spider Traps (o'zidan chiqarmaydigan tuzoq saytlar) muammolarini damping factor d=0.85 yordamida qanday hal etilishini amaliyotda ta'minlab berdim."),
        
        ("4-Talaba: UI/UX Dizayner (GUI & Web Developer)", 
         "Mening vazifam — foydalanuvchilar va o'qituvchi uchun veb-tarmoq simulyatorini yaratish bo'ldi. Men web_app_pagerank.py da HTML5 Canvas orqali interaktiv veb-grafikni yasadim: unda saytning PageRank balli qancha yuqori bo'lsa, uning doirasi shuncha katta va yorqin ko'rinadi. Shuningdek, yangi sayt qo'shish va havolalarni ulash imkoniyatini yaratdim."),
        
        ("5-Talaba: Sifat Nazoratchisi (QA & Documenter)", 
         "Mening vazifam — tizimni turli murakkablikdagi tarmoqlarda test qilish bo'ldi. Men 8 ta saytli 'Google Mini Web' modelida test o'tkazdim, Wikipedia va Google saytlari eng yuqori 28% va 18% reyting bilan g'olib chiqqanini tekshirdim hamda ushbu to'liq loyiha hujjatini tayyorladim.")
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
    h5 = doc.add_heading("5. Amaliy Sinov Natijalari (Google Mini Web Modeli)", level=1)
    h5.runs[0].font.name = "Arial"
    h5.runs[0].font.color.rgb = COLOR_PRIMARY

    p5 = doc.add_paragraph("8 ta veb-sayt va 18 ta yo'naltirilgan havolalar tarmog'i ustida o'tkazilgan test:")

    table_res = doc.add_table(rows=9, cols=5)
    table_res.alignment = WD_TABLE_ALIGNMENT.CENTER
    res_data = [
        ["O'rni", "Veb-sayt Nomi", "Kategoriya", "PageRank Balli", "Ulush (%)"],
        ["#1", "Google Qidiruv", "Qidiruv", "0.2799", "27.99 %"],
        ["#2", "YouTube Video Portal", "Video/Media", "0.1775", "17.75 %"],
        ["#3", "Wikipedia Entsiklopediya", "Entsiklopediya", "0.1599", "15.99 %"],
        ["#4", "Onlayn Do'kon", "Savdo", "0.1411", "14.11 %"],
        ["#5", "Texnologiyalar Yangiliklari", "Yangiliklar", "0.1035", "10.35 %"],
        ["#6", "TIU Universitet Sayti", "Ta'lim", "0.0565", "5.65 %"],
        ["#7", "Shaxsiy Blog (Dasturchi)", "Blog", "0.0440", "4.40 %"],
        ["#8", "IT Dasturchilar Forumi", "Hamjamiyat", "0.0376", "3.76 %"]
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
            elif r_idx in [1, 2]:
                set_cell_background(cell, "EFF6FF")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(29, 78, 216)
            else:
                set_cell_background(cell, "F8FAFC" if r_idx % 2 == 1 else "FFFFFF")

    doc.add_paragraph()

    # -------------------------------------------------------------
    # 6-BO'LIM: Dasturni Ishga Tushirish
    # -------------------------------------------------------------
    h6 = doc.add_heading("6. Dasturni Ishga Tushirish Yo'riqnomasi", level=1)
    h6.runs[0].font.name = "Arial"
    h6.runs[0].font.color.rgb = COLOR_PRIMARY

    p6 = doc.add_paragraph()
    p6.paragraph_format.line_spacing = 1.15
    p6.add_run("1-USUL: Web Simulyator (Brauzerda — Tavsiya etiladi):\n").bold = True
    p6.add_run("   • Brauzeringizda ").font.size = Pt(10.5)
    p6.add_run("http://127.0.0.1:5001").bold = True
    p6.add_run(" manzilini ochasiz.\n   • Ekranda rangli veb-tarmoq grafigi chiqadi. Slayder orqali Damping factorni o'zgartirishingiz, yangi sayt va havolalar qo'shib, natijani kuzatishingiz mumkin.\n\n")
    p6.add_run("2-USUL: Desktop dastur orqali:\n").bold = True
    p6.add_run("   • ").font.size = Pt(10.5)
    p6.add_run("loyiha_2_pagerank/ISHGA_TUSHIRISH_PAGERANK.bat").bold = True
    p6.add_run(" fayliga ikki marta bosasiz (Double-Click).\n\n")
    p6.add_run("3-USUL: Sinov skriptini yurgizish:\n").bold = True
    p6.add_run("   • python loyiha_2_pagerank/test_pagerank.py buyrug'i orqali konsolda barcha hisob-kitoblar ko'rinadi.")

    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_end = p_end.add_run("\nTashkent International University (TIU) — 2026")
    run_end.font.size = Pt(9.5)
    run_end.font.color.rgb = COLOR_MUTED

    output_path = "loyiha_2_pagerank/PBL_2_PageRank_Qollanma.docx"
    doc.save(output_path)
    print(f"Hujjat saqlandi: {output_path}")

if __name__ == "__main__":
    create_report()
