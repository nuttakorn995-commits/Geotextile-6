import streamlit as st
import math
from fpdf import FPDF
import base64

st.set_page_config(page_title="Geotextile Retaining Wall Design", layout="wide")

st.title("🧱 Geotextile Retaining Wall Design Calculator")
st.markdown("โปรแกรมคำนวณการออกแบบกำแพงกันดินเสริมกำลังด้วย Geotextile ตามหลักวิศวกรรมปฐพี")

# --- ข้อมูลตาราง Bearing Capacity Factors ---
BEARING_FACTORS = {
    0: (5.14, 0.00), 1: (5.38, 0.07), 2: (5.63, 0.15), 3: (5.90, 0.24), 4: (6.19, 0.34),
    5: (6.49, 0.45), 6: (6.81, 0.57), 7: (7.16, 0.71), 8: (7.53, 0.86), 9: (7.92, 1.03),
    10: (8.35, 1.22), 11: (8.80, 1.44), 12: (9.28, 1.69), 13: (9.81, 1.97), 14: (10.37, 2.29),
    15: (10.98, 2.65), 16: (11.63, 3.06), 17: (12.34, 3.53), 18: (13.10, 4.07), 19: (13.93, 4.68),
    20: (14.83, 5.39), 21: (15.82, 6.20), 22: (16.88, 7.13), 23: (18.05, 8.20), 24: (19.32, 9.44),
    25: (20.72, 10.88), 26: (22.25, 12.54), 27: (23.94, 14.47), 28: (25.80, 16.72), 29: (27.86, 19.34),
    30: (30.14, 22.40), 31: (32.67, 25.99), 32: (35.49, 30.22), 33: (38.64, 35.19), 34: (42.16, 41.06),
    35: (46.12, 48.03), 36: (50.59, 56.31), 37: (55.63, 66.19), 38: (61.35, 78.03), 39: (67.87, 92.25),
    40: (75.31, 109.41), 41: (83.86, 130.22), 42: (93.71, 155.55), 43: (105.11, 186.54), 44: (118.37, 224.64),
    45: (133.88, 271.76), 46: (152.10, 330.35), 47: (173.64, 403.67), 48: (199.26, 496.01), 49: (229.93, 613.16),
    50: (266.89, 762.89)
}

GEOTEXTILE_TYPES = {
    "Woven-monofilament / concrete sand": 0.87,
    "Woven-silt film / concrete sand": 0.80,
    "Woven-silt film / rounded sand": 0.86,
    "Woven-silt film / silty sand": 0.92,
    "Nonwoven-melt-bonded / concrete sand": 0.87,
    "Nonwoven-needle-punched / concrete sand": 1.00,
    "Nonwoven-needle-punched / rounded sand": 0.93,
    "Nonwoven-needle-punched / silty sand": 0.91,
    "ทั่วไป (ประมาณ 2/3)": 0.667
}

# --- Sidebar Inputs ---
st.sidebar.header("📥 พารามิเตอร์ขาเข้า (Inputs)")
H = st.sidebar.number_input("ความสูงของกำแพง (H) [m]", min_value=1.0, value=5.0, step=0.5)
gamma_1 = st.sidebar.number_input("หน่วยน้ำหนักดินถม (γ₁) [kN/m³]", min_value=10.0, value=15.7, step=0.1)
phi_1 = st.sidebar.number_input("มุมเสียดทานภายในดินถม (φ₁') [degree]", min_value=10, value=36, step=1)

gamma_2 = st.sidebar.number_input("หน่วยน้ำหนักดินฐานราก (γ₂) [kN/m³]", min_value=10.0, value=18.0, step=0.1)
phi_2 = st.sidebar.number_input("มุมเสียดทานภายในดินฐานราก (φ₂') [degree]", min_value=0, max_value=50, value=22, step=1)
c_2 = st.sidebar.number_input("แรงยึดเหนี่ยวของดินฐานราก (c₂') [kN/m²]", min_value=0.0, value=28.0, step=1.0)

geo_type = st.sidebar.selectbox("ประเภท Geotextile และดินถม", list(GEOTEXTILE_TYPES.keys()))
T_ult = st.sidebar.number_input("Ultimate Tensile Strength (T_ult) [kN/m]", min_value=1.0, value=52.5, step=0.5)
RF_id = st.sidebar.number_input("Installation Damage (RF_id)", min_value=1.0, value=1.2, step=0.05)
RF_cr = st.sidebar.number_input("Creep (RF_cr)", min_value=1.0, value=2.5, step=0.1)
RF_cbd = st.sidebar.number_input("Degradation (RF_cbd)", min_value=1.0, value=1.25, step=0.05)

FS_B = st.sidebar.number_input("Safety Factor for Bursting (FS_B)", min_value=1.0, value=1.5, step=0.1)
FS_P = st.sidebar.number_input("Safety Factor for Pullout (FS_P)", min_value=1.0, value=1.5, step=0.1)

# --- Calculations ---
K_a = (math.tan(math.radians(45 - phi_1 / 2)))**2
T_all = T_ult / (RF_id * RF_cr * RF_cbd)
S_v_calc = T_all / (gamma_1 * H * K_a * FS_B)
S_v_used = st.sidebar.number_input("ระยะเรียงแนวดิ่งที่เลือกใช้ (S_v) [m]", min_value=0.1, max_value=1.0, value=0.5, step=0.05)
phi_F = GEOTEXTILE_TYPES[geo_type] * phi_1
L_top = ((H - 0.5 * S_v_used) / math.tan(math.radians(45 + phi_1 / 2))) + ((S_v_used * K_a * FS_P) / (2 * math.tan(math.radians(phi_F))))
L_used = math.ceil(L_top * 10) / 10.0  
l_l_calc = (S_v_used * K_a * FS_P) / (4 * math.tan(math.radians(phi_F)))
l_l_used = max(1.0, l_l_calc)

W_1 = H * L_used * gamma_1
x_1 = L_used / 2.0
P_a = 0.5 * gamma_1 * (H**2) * K_a
FS_overturning = (W_1 * x_1) / (P_a * (H / 3.0))
FS_sliding = (W_1 * math.tan(math.radians(phi_F))) / P_a

N_c, N_gamma = BEARING_FACTORS.get(int(phi_2), (5.14, 0.00))
q_u = (c_2 * N_c) + (0.5 * gamma_2 * L_used * N_gamma)
sigma_o = gamma_1 * H
FS_bearing = q_u / sigma_o if sigma_o > 0 else 0

# --- Main Results ---
st.header("📋 ผลการคำนวณการออกแบบ (Calculation Results)")
c1, c2, c3, c4 = st.columns(4)
c1.metric("K_a (Active Coeff)", f"{K_a:.3f}")
c2.metric("T_all [kN/m]", f"{T_all:.2f}")
c3.metric("มุมเสียดทานผ้า (φ_F')", f"{phi_F:.2f}°")
c4.metric("S_v คำนวณต่ำสุด [m]", f"{S_v_calc:.3f}")

st.subheader("พารามิเตอร์ที่สรุปใช้สำหรับก่อสร้าง")
m1, m2, m3 = st.columns(3)
m1.metric("ระยะเรียงแนวดิ่ง (S_v)", f"{S_v_used:.2f} m")
m2.metric("ความยาวแผ่น Geotextile (L)", f"{L_used:.2f} m")
m3.metric("ระยะซ้อนทับหน้ากำแพง (l_l)", f"{l_l_used:.2f} m")

st.subheader("ตรวจสอบเสถียรภาพ (Stability Check)")
s1, s2, s3 = st.columns(3)
s1.metric("FS (Overturning)", f"{FS_overturning:.2f}", delta="Pass (≥ 2.0)" if FS_overturning >= 2.0 else "Fail (< 2.0)")
s2.metric("FS (Sliding)", f"{FS_sliding:.2f}", delta="Pass (≥ 1.5)" if FS_sliding >= 1.5 else "Fail (< 1.5)")
s3.metric("FS (Bearing Capacity)", f"{FS_bearing:.2f}", delta="Pass (≥ 3.0)" if FS_bearing >= 3.0 else "Fail (< 3.0)")

st.divider()

# --- Summary & Evaluation ---
st.header("📌 สรุปผลทางวิศวกรรมและข้อเสนอแนะ (Engineering Summary)")
eval_texts = []
rec_texts = []

if S_v_used > S_v_calc:
    eval_texts.append("⚠️ **เสถียรภาพภายใน (Internal Stability - Bursting):** ไม่ผ่านเกณฑ์")
    rec_texts.append("- แรงดันดินด้านข้าง (Lateral Earth Pressure) อาจเกินขีดความสามารถต้านทานแรงดึงของวัสดุ (Tensile Rupture) แนะนำให้ลดระยะ S_v ลงให้ไม่เกินค่าคำนวณ หรือเลือกใช้ Geotextile ที่มีค่า T_ult สูงขึ้น")

if FS_overturning < 2.0:
    eval_texts.append("⚠️ **เสถียรภาพภายนอก (External Stability - Overturning):** โมเมนต์ต้านทานไม่เพียงพอ")
    rec_texts.append("- น้ำหนักมวลรวม (Mass Weight) ของบริเวณที่เสริมกำลังมีไม่เพียงพอ แนะนำให้เพิ่มความยาวฝังยึด (Embedment Length, L) เพื่อเพิ่มแขนโมเมนต์ต้านทาน")

if FS_sliding < 1.5:
    eval_texts.append("⚠️ **เสถียรภาพภายนอก (External Stability - Sliding):** แรงเสียดทานต้านทานการเลื่อนไถลต่ำกว่าเกณฑ์")
    rec_texts.append("- แรงกดตั้งฉาก (Normal Force) ที่ฐานรากไม่เพียงพอต่อการสร้างแรงเสียดทาน แนะนำให้เพิ่มความยาวแผ่นเสริมกำลัง (L) หรือพิจารณาใช้วัสดุรองพื้น (Leveling pad) ที่มีค่ามุมเสียดทานสูงขึ้น")

if FS_bearing < 3.0:
    eval_texts.append("⚠️ **กำลังรับน้ำหนัก (Bearing Capacity):** หน่วยแรงเค้นแนวดิ่งเกินขีดความสามารถของดินฐานราก")
    rec_texts.append("- แนะนำให้ปรับปรุงคุณภาพดินฐานราก (Ground Improvement) เช่น การทำเสาเข็มสั้น, การใช้ PVD หรือขยายความยาว L เพื่อช่วยกระจายหน่วยแรง (Stress distribution) ให้กว้างขึ้น")

if not eval_texts:
    st.success("🎉 **สรุป:** การออกแบบมีเสถียรภาพทั้งภายในและภายนอก (Internal & External Stability) ตรงตามมาตรฐานการออกแบบโครงสร้างดินเสริมกำลัง สามารถจัดทำเป็นเอกสาร Calculation Sheet เพื่อดำเนินงานต่อไปได้")
else:
    for t in eval_texts:
        st.markdown(t)
    st.markdown("### ข้อเสนอแนะแนวทางแก้ไข:")
    for r in rec_texts:
        st.markdown(r)

st.divider()

# --- PDF Export Function ---
def create_pdf():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(200, 10, txt="GEOTEXTILE RETAINING WALL - CALCULATION REPORT", ln=True, align='C')
    
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(200, 10, txt="1. DESIGN PARAMETERS", ln=True)
    pdf.set_font("Arial", '', 10)
    pdf.cell(200, 6, txt=f"Wall Height (H): {H} m", ln=True)
    pdf.cell(200, 6, txt=f"Backfill Soil: Gamma = {gamma_1} kN/m3, Phi = {phi_1} deg", ln=True)
    pdf.cell(200, 6, txt=f"Foundation Soil: Gamma = {gamma_2} kN/m3, Phi = {phi_2} deg, c' = {c_2} kN/m2", ln=True)
    pdf.cell(200, 6, txt=f"Geotextile: T_ult = {T_ult} kN/m, T_all = {T_all:.2f} kN/m", ln=True)
    
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(200, 10, txt="2. DIMENSIONS SUMMARY", ln=True)
    pdf.set_font("Arial", '', 10)
    pdf.cell(200, 6, txt=f"Vertical Spacing (S_v): {S_v_used:.2f} m", ln=True)
    pdf.cell(200, 6, txt=f"Geotextile Length (L): {L_used:.2f} m", ln=True)
    pdf.cell(200, 6, txt=f"Overlap Length (l_l): {l_l_used:.2f} m", ln=True)
    
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(200, 10, txt="3. STABILITY CHECKS", ln=True)
    pdf.set_font("Arial", '', 10)
    pdf.cell(200, 6, txt=f"FS Overturning: {FS_overturning:.2f} (Required: >= 2.0)", ln=True)
    pdf.cell(200, 6, txt=f"FS Sliding: {FS_sliding:.2f} (Required: >= 1.5)", ln=True)
    pdf.cell(200, 6, txt=f"FS Bearing Capacity: {FS_bearing:.2f} (Required: >= 3.0)", ln=True)
    
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(200, 10, txt="4. ENGINEERING RECOMMENDATIONS", ln=True)
    pdf.set_font("Arial", '', 10)
    if not eval_texts:
        pdf.multi_cell(0, 6, txt="All stability checks PASSED. The design complies with standard geotechnical engineering requirements for MSE walls.")
    else:
        if S_v_used > S_v_calc:
            pdf.multi_cell(0, 6, txt="- Internal Stability: FAIL. Reduce S_v or increase Geotextile T_ult to prevent bursting.")
        if FS_overturning < 2.0:
            pdf.multi_cell(0, 6, txt="- Overturning: FAIL. Increase Geotextile embedment length (L) to provide higher resisting mass.")
        if FS_sliding < 1.5:
            pdf.multi_cell(0, 6, txt="- Sliding: FAIL. Increase length (L) for higher base friction or use higher friction backfill.")
        if FS_bearing < 3.0:
            pdf.multi_cell(0, 6, txt="- Bearing Capacity: FAIL. Ground improvement required or expand reinforced zone to distribute stress.")
            
    return pdf.output(dest="S").encode("latin-1")

pdf_data = create_pdf()

st.header("🖨️ ดาวน์โหลดรายงาน (Export Report)")
st.markdown("คุณสามารถดาวน์โหลดผลการวิเคราะห์ทางวิศวกรรมฉบับสมบูรณ์ (Calculation Sheet) เพื่อนำไปใช้งานหรือแนบในเอกสารรายงานได้ทันที")

st.download_button(
    label="📄 ดาวน์โหลดรายงาน (PDF)",
    data=pdf_data,
    file_name="Geotextile_Wall_Calculation_Report.pdf",
    mime="application/pdf"
)