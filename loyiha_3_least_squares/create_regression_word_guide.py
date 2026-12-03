"""
create_regression_word_guide.py
===============================
TIU talabalari uchun 3-PBL Loyihasi:
"Eng kichik kvadratlar usuli (Machine Learning — Linear Regression)" bo'yicha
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
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/></w:tcMar>'
    )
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

    COLOR_PRIMARY = RGBColor(16, 128, 86)
    COLOR_DARK = RGBColor(15, 23, 42)
    COLOR_MUTED = RGBColor(100, 116, 139)

    # Sarlavha
    p_uni = doc.add_paragraph()
    p_uni.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_uni = p_uni.add_run("TASHKENT INTERNATIONAL UNIVERSITY (TIU)\n")
    r_uni.font.name = "Arial"
    r_uni.font.size = Pt(13)
    r_uni.font.bold = True
    r_uni.font.color.rgb = COLOR_DARK

    r_sub = p_uni.add_run("Chiziqli algebra va differensial tenglamalar fani (MATH201)\nMustaqil ta'lim (PBL 3-Loyiha)")
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = COLOR_MUTED

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.add_run("—" * 52).font.color.rgb = COLOR_PRIMARY

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_title.add_run(
        "ENG KICHIK KVADRATLAR USULI (MACHINE LEARNING)\n"
        "«Least Squares ML Studio» — LINEAR REGRESSION VA BASHORAT DASTURI\n"
        "(Dastur kodlari va matematik izohlar bilan)"
    )
    rt.font.name = "Arial"
    rt.font.size = Pt(15)
    rt.font.bold = True
    rt.font.color.rgb = COLOR_PRIMARY

    doc.add_paragraph()

    # 1-BO'LIM
    h1 = doc.add_heading("1. Loyihaning Maqsadi va Hayotiy Ahamiyati", level=1)
    h1.runs[0].font.name = "Arial"
    h1.runs[0].font.color.rgb = COLOR_PRIMARY

    p1 = doc.add_paragraph()
    p1.paragraph_format.line_spacing = 1.15
    p1.add_run(
        "Sun'iy intellekt (Machine Learning) va iqtisodiy tahlilda eng ko'p uchraydigan vazifa — "
        "mavjud tarixiy ma'lumotlar asosida kelajakni yoki noma'lum qiymatni bashorat qilishdir. "
        "Masalan: uyning maydoniga qarab narxini, dasturchining tajribasiga qarab maoshini yoki "
        "talabaning tayyorgarlik soatiga qarab imtihon balini oldindan topish.\n"
    ).font.size = Pt(11)
    p1.add_run("Eng kichik kvadratlar usuli (Least Squares)").bold = True
    p1.add_run(
        " — nuqtalar orasidan shunday eng optimal trend chizig'ini o'tkazadiki, barcha nuqtalardan "
        "chiziqqacha bo'lgan xatoliklar kvadratlari yig'indisi minimal bo'ladi!"
    ).font.size = Pt(11)

    # 2-BO'LIM
    h2 = doc.add_heading("2. Matematik Asos: Normal Tenglamalar Sistemasi", level=1)
    h2.runs[0].font.name = "Arial"
    h2.runs[0].font.color.rgb = COLOR_PRIMARY

    p2 = doc.add_paragraph()
    p2.paragraph_format.line_spacing = 1.15
    p2.add_run("Chiziqli regressiya modeli: y = β₀ + β₁·x. Matritsa ko'rinishida X·β ≈ y. Chiziqli algebrada ortogonal proyeksiya shartidan Normal tenglama hosil bo'ladi:\n").font.size = Pt(11)

    pf = doc.add_paragraph()
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf = pf.add_run("(Xᵀ · X) · β = Xᵀ · y    ⇒    β = (Xᵀ · X)⁻¹ · Xᵀ · y")
    rf.bold = True
    rf.font.size = Pt(13)
    rf.font.name = "Consolas"
    rf.font.color.rgb = COLOR_PRIMARY

    p_m = doc.add_paragraph()
    p_m.paragraph_format.line_spacing = 1.15
    p_m.add_run("• ").bold = True
    p_m.add_run("X — Dizayn (Vandermonde) matritsasi: ustunlari [1, x, x², ...].\n")
    p_m.add_run("• ").bold = True
    p_m.add_run("Xᵀ · X — Gram matritsasi (simmetrik kvadrat matritsa).\n")
    p_m.add_run("• ").bold = True
    p_m.add_run("β — Topilgan optimal koeffitsiyentlar vektori (β₀ kesishma, β₁ qiyalik).\n")
    p_m.add_run("• ").bold = True
    p_m.add_run("R² (Determinatsiya koeffitsiyenti) — 1.0 (100%) ga qancha yaqin bo'lsa, model shunchalik aniq bashorat qiladi.")

    # 3-BO'LIM
    h3 = doc.add_heading("3. Dastur Kodlari va Qadamma-qadam Izohlar", level=1)
    h3.runs[0].font.name = "Arial"
    h3.runs[0].font.color.rgb = COLOR_PRIMARY

    p_c1 = doc.add_paragraph()
    p_c1.add_run("A) Dizayn matritsasi va Normal tenglamani yechish (regression_engine.py):").bold = True
    add_code_block(doc, (
        "# 1. Dizayn matritsasini (Vandermonde) qurish: X = [1, x, x^2, ..., x^d]\n"
        "X = np.column_stack([self.x ** p for p in range(self.degree + 1)])\n\n"
        "# 2. Normal tenglama matritsalari: XtX = X^T * X va Xty = X^T * y\n"
        "XtX = X.T @ X\n"
        "Xty = X.T @ y\n\n"
        "# 3. Chiziqli sistemani yechib, beta koeffitsiyentlarini topish\n"
        "beta = np.linalg.solve(XtX, Xty)"
    ))
    p_e1 = doc.add_paragraph()
    p_e1.add_run("Izoh: ").bold = True
    p_e1.add_run("Ushbu kod hech qanday tayyor Machine Learning kutubxonasiz (sklearn ishlatmasdan!), sof chiziqli algebra matritsalari orqali regressiya tenglamasini hisoblaydi.")

    p_c2 = doc.add_paragraph()
    p_c2.add_run("B) Sifat metrikalari (R², MSE, RMSE) va yangi qiymatni bashorat qilish:").bold = True
    add_code_block(doc, (
        "y_pred = X @ beta                      # Model bashoratlari\n"
        "residuals = y - y_pred                 # Haqiqiy va bashorat orasidagi farq\n"
        "ss_res = np.sum(residuals ** 2)        # Qoldiqlar kvadratlari yig'indisi\n"
        "ss_tot = np.sum((y - np.mean(y)) ** 2) # Umumiy dispersiya\n"
        "r2 = 1.0 - (ss_res / ss_tot)           # R^2 aniqlik ko'rsatkichi\n"
        "rmse = math.sqrt(ss_res / len(y))      # O'rtacha kvadratik og'ish"
    ))

    # 4-BO'LIM: 5 ta talaba rollari
    h4 = doc.add_heading("4. Jamoa A'zolari Uchun Himoya Nutqi (5 ta Talaba)", level=1)
    h4.runs[0].font.name = "Arial"
    h4.runs[0].font.color.rgb = COLOR_PRIMARY

    roles = [
        ("1-Talaba: Team Lead / Matematik Modeller",
         "Mening vazifam — ortogonal proyeksiya nazariyasi orqali (X^T X) beta = X^T y normal tenglamalar sistemasini keltirib chiqarish va R², MSE, RMSE metrikalarining matematik ma'nosini asoslash bo'ldi."),
        ("2-Talaba: Backend Dasturchi (Backend Developer)",
         "Mening vazifam — regression_engine.py faylida Vandermonde matritsasi X ni qurish, Gram matritsasi X^T*X ni hisoblash va chiziqli hamda polinomial regressiya koeffitsiyentlarini topuvchi algoritmni yozish bo'ldi."),
        ("3-Talaba: Ma'lumotlar Muhandisi (Data Engineer)",
         "Mening vazifam — realistik datasetlarni (uy narxlari, talaba ballari, IT maoshlar, tormoz masofasi) shakllantirish, CSV fayllarni yuklash va noto'g'ri (NaN) qiymatlarni tozalash mexanizmini yaratish bo'ldi."),
        ("4-Talaba: UI/UX Dizayner (Visualizer)",
         "Mening vazifam — web_app_regression.py va gui_regression.py interfeyslarini yaratish bo'ldi. Grafikda nuqtalar, trend chizig'i, qoldiq kesmalari (residuals) va foydalanuvchi sichqoncha bilan bosib yangi nuqta qo'shish imkoniyati amalga oshirildi."),
        ("5-Talaba: Sifat Nazoratchisi (QA & Documenter)",
         "Mening vazifam — test_regression.py orqali barcha datasetlarda 1-, 2- va 3-darajali modellarni sinab ko'rish, ayniqsa chiziqli bo'lmagan ma'lumotlarda 2-darajali polinom R² ni 0.9999 gacha oshirishini isbotlash va ushbu hisobotni yozish bo'ldi.")
    ]
    for title, speech in roles:
        pr = doc.add_paragraph()
        pr.paragraph_format.line_spacing = 1.15
        rt2 = pr.add_run(f"• {title}:\n")
        rt2.bold = True
        rt2.font.color.rgb = COLOR_PRIMARY
        rs = pr.add_run(f"   «{speech}»")
        rs.font.italic = True

    # 5-BO'LIM: Sinov jadvali
    h5 = doc.add_heading("5. Amaliy Sinov Natijalari Jadvali", level=1)
    h5.runs[0].font.name = "Arial"
    h5.runs[0].font.color.rgb = COLOR_PRIMARY

    tbl = doc.add_table(rows=6, cols=5)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows_data = [
        ["Dataset", "Daraja", "R² Aniqlik", "RMSE", "Bashorat misoli"],
        ["Ko'chmas mulk (Housing)", "1 (Chiziqli)", "0.9990 (99.9%)", "1.218 ming $", "90 m² -> 113.97 ming $"],
        ["Talaba bali (Study)", "1 (Chiziqli)", "0.9835 (98.4%)", "2.259 ball", "8 soat -> 82.99 ball"],
        ["IT Maosh (Salary)", "1 (Chiziqli)", "0.9969 (99.7%)", "91.438 $", "5 yil -> 2899.52 $"],
        ["Tormoz masofasi", "1 (Chiziqli)", "0.9626 (96.3%)", "10.204 m", "85 km/s -> 95.10 m (xatolik bor)"],
        ["Tormoz masofasi", "2 (Kvadrat)", "1.0000 (100%)", "0.275 m", "85 km/s -> 86.15 m (Mukammal!)"],
    ]
    for r_i, row in enumerate(tbl.rows):
        for c_i, cell in enumerate(row.cells):
            cell.text = rows_data[r_i][c_i]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_margins(cell, 60, 60, 80, 80)
            if r_i == 0:
                set_cell_background(cell, "1E293B")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(255, 255, 255)
            elif r_i == 5:
                set_cell_background(cell, "ECFDF5")
                p.runs[0].font.bold = True
                p.runs[0].font.color.rgb = RGBColor(6, 95, 70)
            else:
                set_cell_background(cell, "F8FAFC" if r_i % 2 == 1 else "FFFFFF")

    doc.add_paragraph()

    # 6-BO'LIM
    h6 = doc.add_heading("6. Dasturni Ishga Tushirish", level=1)
    h6.runs[0].font.name = "Arial"
    h6.runs[0].font.color.rgb = COLOR_PRIMARY
    p6 = doc.add_paragraph()
    p6.add_run("1-USUL (Web): ").bold = True
    p6.add_run("python loyiha_3_least_squares/web_app_regression.py -> http://127.0.0.1:5002\n")
    p6.add_run("2-USUL (Desktop): ").bold = True
    p6.add_run("loyiha_3_least_squares/ISHGA_TUSHIRISH_REGRESSION.bat fayliga 2 marta bosing.\n")
    p6.add_run("3-USUL (Test): ").bold = True
    p6.add_run("python loyiha_3_least_squares/test_regression.py")

    out_path = "loyiha_3_least_squares/PBL_3_Least_Squares_Qollanma.docx"
    doc.save(out_path)
    print(f"Hujjat muvaffaqiyatli saqlandi: {out_path}")


if __name__ == "__main__":
    create_report()
