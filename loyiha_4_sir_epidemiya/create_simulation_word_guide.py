"""
create_simulation_word_guide.py
===============================
TIU talabalari uchun 4-PBL Loyihasi:
"Kompyuter simulyatsiyasi (SIR Epidemiya & Logistik Populyatsiya)" bo'yicha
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

    COLOR_PRIMARY = RGBColor(190, 24, 60)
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

    r_sub = p_uni.add_run("Chiziqli algebra va differensial tenglamalar fani (MATH201)\nMustaqil ta'lim (PBL 4-Loyiha)")
    r_sub.font.name = "Arial"
    r_sub.font.size = Pt(10)
    r_sub.font.color.rgb = COLOR_MUTED

    p_line = doc.add_paragraph()
    p_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.add_run("—" * 52).font.color.rgb = COLOR_PRIMARY

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_title.add_run(
        "KOMPYUTER SIMULYATSIYASI (EPIDEMIYA / POPULYATSIYA)\n"
        "EYLER VA 4-TARTIBLI RUNGE-KUTTA (RK4) USULLARI BILAN SIR VA LOGISTIK MODEL\n"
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
        "Tabiat va jamiyatdagi ko'plab jarayonlar (yuqumli kasalliklarning tarqalishi, biologik populyatsiyalarning o'sishi) "
        "oddiy differensial tenglamalar (ODE) sistemasi bilan ifodalanadi. Ko'pincha bunday no-chiziqli sistemalarni qog'ozda "
        "analitik formula bilan yechib bo'lmaydi. Shuning uchun zamonaviy ilm-fan va muhandislikda "
    ).font.size = Pt(11)
    p1.add_run("Eyler va 4-tartibli Runge-Kutta (RK4)").bold = True
    p1.add_run(" sonli usullari yordamida kompyuter simulyatsiyasi amalga oshiriladi.").font.size = Pt(11)

    # 2-BO'LIM
    h2 = doc.add_heading("2. Matematik Modellar va Sonli Usullar", level=1)
    h2.runs[0].font.name = "Arial"
    h2.runs[0].font.color.rgb = COLOR_PRIMARY

    p2 = doc.add_paragraph()
    p2.paragraph_format.line_spacing = 1.15
    p2.add_run("A) SIR Epidemiya Sistemasi (S — Sog'lom, I — Kasal, R — Tuzalgan):\n").bold = True
    p2.add_run("   dS/dt = -β·S·I / N\n   dI/dt =  β·S·I / N - γ·I\n   dR/dt =  γ·I\n")
    p2.add_run("   Bazaviy reproduksiya soni: R₀ = β / γ. Agar R₀ > 1 bo'lsa epidemiya avj oladi, R₀ < 1 bo'lsa so'nadi.\n\n")

    p2.add_run("B) Logistik Populyatsiya Modeli (Verhulst tenglamasi):\n").bold = True
    p2.add_run("   dP/dt = r · P · (1 - P / K)\n")
    p2.add_run("   bu yerda r — o'sish sur'ati, K — muhitning maksimal sig'imi.\n\n")

    p2.add_run("C) Eyler vs Runge-Kutta (RK4) sonli usullari:\n").bold = True
    p2.add_run("   • Eyler usuli: y_{n+1} = y_n + h·f(t_n, y_n) — 1-tartibli aniqlik, xatolik O(h).\n")
    p2.add_run("   • RK4 usuli: har qadamda 4 ta qiyalik (k₁, k₂, k₃, k₄) o'rtacha vazn bilan olinadi — 4-tartibli aniqlik, xatolik O(h⁴)!")

    # 3-BO'LIM
    h3 = doc.add_heading("3. Dastur Kodlari va Qadamma-qadam Izohlar", level=1)
    h3.runs[0].font.name = "Arial"
    h3.runs[0].font.color.rgb = COLOR_PRIMARY

    p_c1 = doc.add_paragraph()
    p_c1.add_run("A) Eyler va 4-tartibli Runge-Kutta (RK4) funksiyalari (ode_engine.py):").bold = True
    add_code_block(doc, (
        "# 1. EYLER USULI: y_{n+1} = y_n + h * f(t_n, y_n)\n"
        "for i in range(num_steps):\n"
        "    Y[i + 1] = Y[i] + h * f(t[i], Y[i])\n\n"
        "# 2. 4-TARTIBLI RUNGE-KUTTA (RK4): O(h^4) aniqlik\n"
        "for i in range(num_steps):\n"
        "    k1 = f(t[i],         Y[i])\n"
        "    k2 = f(t[i] + 0.5*h, Y[i] + 0.5*h*k1)\n"
        "    k3 = f(t[i] + 0.5*h, Y[i] + 0.5*h*k2)\n"
        "    k4 = f(t[i] + h,     Y[i] + h*k3)\n"
        "    Y[i + 1] = Y[i] + (h / 6.0) * (k1 + 2*k2 + 2*k3 + k4)"
    ))
    p_e1 = doc.add_paragraph()
    p_e1.add_run("Izoh: ").bold = True
    p_e1.add_run("Eyler usuli faqat nuqtaning boshidagi hosilaga qarab qadam tashlaydi, shu sababli qadam h katta bo'lsa xatolik yig'ilib ketadi. RK4 esa oraliqning boshi, o'rtasi (2 marta) va oxiridagi qiyaliklarni hisobga olib, deyarli ideal aniqlik beradi.")

    p_c2 = doc.add_paragraph()
    p_c2.add_run("B) SIR differensial tenglamalar sistemasi:").bold = True
    add_code_block(doc, (
        "def sir_rhs(t, state):\n"
        "    S, I, R = state\n"
        "    dS = -beta * S * I / N\n"
        "    dI = (beta * S * I / N) - gamma * I\n"
        "    dR = gamma * I\n"
        "    return np.array([dS, dI, dR])"
    ))

    # 4-BO'LIM: 5 ta talaba rollari
    h4 = doc.add_heading("4. Jamoa A'zolari Uchun Himoya Nutqi (5 ta Talaba)", level=1)
    h4.runs[0].font.name = "Arial"
    h4.runs[0].font.color.rgb = COLOR_PRIMARY

    roles = [
        ("1-Talaba: Team Lead / Matematik Modeller",
         "Mening vazifam — SIR epidemiya sistemasi va Verhulst logistik populyatsiya differensial tenglamalarini, shuningdek R₀ = β/γ epidemiologik shartini hamda Eyler O(h) va RK4 O(h⁴) xatolik nazariyasini asoslash bo'ldi."),
        ("2-Talaba: Backend Dasturchi (Backend Developer)",
         "Mening vazifam — ode_engine.py faylida tayyor scipy ishlatmasdan, noldan Eyler va 4-tartibli Runge-Kutta (RK4) sonli yechuvchilarini yozish va ularni vektorli SIR tizimiga tatbiq etish bo'ldi."),
        ("3-Talaba: Ma'lumotlar Muhandisi (Data Engineer)",
         "Mening vazifam — simulyatsiya vaqt qadamlari (h), boshlang'ich shartlar (S₀, I₀, R₀, P₀), pik kasallanish kuni va aniq analitik yechim bilan xatoliklar farqini hisoblash tuzilmasini tayyorlash bo'ldi."),
        ("4-Talaba: UI/UX Dizayner (Visualizer)",
         "Mening vazifam — web_app_simulation.py va gui_simulation.py grafik interfeyslarini yaratish bo'ldi. Unda foydalanuvchi β, γ, r, K va h slayderlarini surib, S(t), I(t), R(t) egri chiziqlari hamda Eyler va RK4 farqini jonli kuzata oladi."),
        ("5-Talaba: Sifat Nazoratchisi (QA & Documenter)",
         "Mening vazifam — test_simulation.py orqali h = 2.0, 1.0, 0.5, 0.1 qadamlarda Eyler va RK4 aniqligini aniq yechim bilan solishtirib, RK4 ning minglab marta aniqroq ekanini isbotlash va ushbu hisobotni tayyorlash bo'ldi.")
    ]
    for title, speech in roles:
        pr = doc.add_paragraph()
        pr.paragraph_format.line_spacing = 1.15
        rt2 = pr.add_run(f"• {title}:\n")
        rt2.bold = True
        rt2.font.color.rgb = COLOR_PRIMARY
        rs = pr.add_run(f"   «{speech}»")
        rs.font.italic = True

    # 5-BO'LIM: Sinov natijalari jadvali
    h5 = doc.add_heading("5. Amaliy Sinov Natijalari: Eyler vs RK4 Aniqligi", level=1)
    h5.runs[0].font.name = "Arial"
    h5.runs[0].font.color.rgb = COLOR_PRIMARY

    p_sir = doc.add_paragraph()
    p_sir.add_run("SIR Epidemiya modeli (N=10,000, I₀=50, β=0.35, γ=0.10, h=1 kun): ").bold = True
    p_sir.add_run("R₀ = 3.50, Pik kuni = 25-kun, Pik kasallar = 3,577 kishi (35.8%), Jami tuzalganlar = 9,660 (96.6%), Eyler vs RK4 max farqi = 443 kishi.\n")

    p_log = doc.add_paragraph("Logistik populyatsiya modeli (P₀=50, r=0.25, K=1000) bo'yicha aniq yechimga nisbatan xatolik:")

    tbl = doc.add_table(rows=5, cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows_data = [
        ["Vaqt qadami (h)", "Eyler max xatolik O(h)", "RK4 max xatolik O(h⁴)", "RK4 ustunligi"],
        ["h = 2.0", "99.23989", "0.10941092", "907× aniqroq"],
        ["h = 1.0", "51.24331", "0.00783919", "6,537× aniqroq"],
        ["h = 0.5", "25.84772", "0.00052541", "49,195× aniqroq"],
        ["h = 0.1", "5.18625", "0.00000089", "5,829,689× aniqroq"],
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
            elif r_i == 4:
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
    p6.add_run("python loyiha_4_sir_epidemiya/web_app_simulation.py -> http://127.0.0.1:5003\n")
    p6.add_run("2-USUL (Desktop): ").bold = True
    p6.add_run("loyiha_4_sir_epidemiya/ISHGA_TUSHIRISH_SIMULATION.bat fayliga 2 marta bosing.\n")
    p6.add_run("3-USUL (Test): ").bold = True
    p6.add_run("python loyiha_4_sir_epidemiya/test_simulation.py")

    out_path = "loyiha_4_sir_epidemiya/PBL_4_SIR_Simulyatsiya_Qollanma.docx"
    doc.save(out_path)
    print(f"Hujjat muvaffaqiyatli saqlandi: {out_path}")


if __name__ == "__main__":
    create_report()
