import os
import io
import pandas as pd
import streamlit as st
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage

st.set_page_config(page_title="Ritzlite Spec Sheet Generator", layout="wide")

DATA_PATH = "data/specs.csv"
IMG_DIRS = {
    "logo": "images/logos",
    "product": "images/products",
    "dimension": "images/dimensions",
    "application": "images/applications",
}

def load_data():
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()

def img_path(category, filename):
    if pd.isna(filename) or not str(filename).strip():
        return None
    p = os.path.join(IMG_DIRS[category], str(filename).strip())
    return p if os.path.exists(p) else None

def build_pdf(row, project_title, location, legend_code, addon_text):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=24, rightMargin=24, topMargin=20, bottomMargin=20
    )
    elements = []
    styles = getSampleStyleSheet()

    # Colors (Ritzlite Green Theme)
    GREEN_DARK = colors.HexColor("#2E7D32")
    GREEN_LIGHT = colors.HexColor("#E8F5E9")
    GRAY_BORDER = colors.HexColor("#BDBDBD")

    # Header Company Info
    header_data = [
        [
            Paragraph("<b><font size=18 color='#2E7D32'>Ritzlite Sdn. Bhd.</font></b><br/><font size=8 color='#555555'>The Lighting Expert</font>", styles["Normal"]),
            Paragraph(
                "<b>Ritzlite Sdn. Bhd. (656162-D)</b><br/>"
                "<font size=8>N-0-10 Block N, Kuchai Business Park<br/>"
                "Jalan 1/127 Off Jalan Kuchai Lama, 58200 Kuala Lumpur<br/>"
                "Tel: 03-7983 2575, 03-7982 9609  Fax: 03-7983 8775</font>",
                ParagraphStyle("RightAlign", parent=styles["Normal"], alignment=2, leading=11)
            ),
        ]
    ]
    t_hdr = Table(header_data, colWidths=[240, 307])
    t_hdr.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -1), 2, GREEN_DARK),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(t_hdr)
    elements.append(Spacer(1, 6))

    elements.append(Paragraph("<b><font size=12 color='#2E7D32'>LIGHTING SPECIFICATIONS</font></b>", styles["Normal"]))
    elements.append(Spacer(1, 6))

    # Project & Model Info
    full_model = str(row["Model Description"])
    if addon_text.strip():
        full_model += f" {addon_text.strip()}"

    meta_data = [
        [Paragraph("<b><font color='white' size=8>PROJECT TITLE</font></b>", styles["Normal"]),
         Paragraph("<b><font color='white' size=8>LOCATION</font></b>", styles["Normal"])],
        [Paragraph(project_title or "-", styles["Normal"]),
         Paragraph(location or "-", styles["Normal"])],
        [Paragraph("<b><font color='white' size=8>MODEL DESCRIPTION</font></b>", styles["Normal"]),
         Paragraph("<b><font color='white' size=8>LEGEND CODE</font></b>", styles["Normal"])],
        [Paragraph(f"<b>{full_model}</b>", styles["Normal"]),
         Paragraph(legend_code or "-", styles["Normal"])],
    ]
    t_meta = Table(meta_data, colWidths=[330, 217])
    t_meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_DARK),
        ("BACKGROUND", (0, 2), (-1, 2), GREEN_DARK),
        ("BACKGROUND", (0, 1), (0, 1), GREEN_LIGHT),
        ("BACKGROUND", (0, 3), (0, 3), GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, GRAY_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_meta)
    elements.append(Spacer(1, 6))

    # Features
    features_html = str(row.get("Features", "")).replace("\\n", "<br/>").replace("\n", "<br/>")
    feat_data = [
        [Paragraph("<b><font color='white' size=8>FEATURES</font></b>", styles["Normal"]), ""],
        [Paragraph(features_html, ParagraphStyle("Feat", parent=styles["Normal"], fontSize=8.5, leading=11)), ""],
        [Paragraph("<b>COMMONLY USED IN / AS</b>", ParagraphStyle("Lbl", fontSize=8)),
         Paragraph(str(row.get("Commonly Used In", "-")), ParagraphStyle("Val", fontSize=8))],
        [Paragraph("<b>LED DRIVER</b>", ParagraphStyle("Lbl", fontSize=8)),
         Paragraph(str(row.get("LED Driver", "-")), ParagraphStyle("Val", fontSize=8))],
        [Paragraph("<b>FITTING DIMENSIONS (mm)</b>", ParagraphStyle("Lbl", fontSize=8)),
         Paragraph(str(row.get("Dimensions", "-")), ParagraphStyle("Val", fontSize=8))],
    ]
    t_feat = Table(feat_data, colWidths=[140, 407])
    t_feat.setStyle(TableStyle([
        ("SPAN", (0, 0), (1, 0)),
        ("SPAN", (0, 1), (1, 1)),
        ("BACKGROUND", (0, 0), (1, 0), GREEN_DARK),
        ("BACKGROUND", (0, 2), (0, 4), GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, GRAY_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_feat)
    elements.append(Spacer(1, 6))

    # Specifications Table
    lbl_s = ParagraphStyle("SpecL", fontSize=8, leading=10)
    val_s = ParagraphStyle("SpecV", fontSize=8, leading=10)
    spec_data = [
        [Paragraph("<b><font color='white' size=8>SPECIFICATIONS</font></b>", styles["Normal"]), "", "", ""],
        [Paragraph("<b>Type of Mounting</b>", lbl_s), Paragraph("Surface / Bracket", val_s),
         Paragraph("<b>Light Source</b>", lbl_s), Paragraph(str(row.get("Light Source", "LED")), val_s)],
        [Paragraph("<b>Wattage</b>", lbl_s), Paragraph(f"{row.get('Wattage (W)', '')}W", val_s),
         Paragraph("<b>Color Temp. (CCT)</b>", lbl_s), Paragraph(str(row.get("CCT", "-")), val_s)],
        [Paragraph("<b>Beam Angle</b>", lbl_s), Paragraph(str(row.get("Beam Angle", "-")), val_s),
         Paragraph("<b>Adjustable Angle Range</b>", lbl_s), Paragraph(str(row.get("Adjustable Angle Range", "-")), val_s)],
        [Paragraph("<b>Lumen</b>", lbl_s), Paragraph(f"{row.get('Lumen (lm)', '')}lm", val_s),
         Paragraph("<b>Efficacy</b>", lbl_s), Paragraph(f"{row.get('Efficacy (lm/W)', '')} lm/W", val_s)],
        [Paragraph("<b>CRI</b>", lbl_s), Paragraph(str(row.get("CRI", "-")), val_s),
         Paragraph("<b>Input Voltage</b>", lbl_s), Paragraph(str(row.get("Input Voltage", "-")), val_s)],
        [Paragraph("<b>Lifespan</b>", lbl_s), Paragraph(str(row.get("Lifespan", "-")), val_s),
         Paragraph("<b>Power Factor</b>", lbl_s), Paragraph(str(row.get("Power Factor", "-")), val_s)],
        [Paragraph("<b>Operating Temp.</b>", lbl_s), Paragraph(str(row.get("Operating Temp.", "-")), val_s),
         Paragraph("<b>Dimmable</b>", lbl_s), Paragraph(str(row.get("Dimmable", "-")), val_s)],
        [Paragraph("<b>Materials</b>", lbl_s), Paragraph(str(row.get("Materials", "-")), val_s), "", ""],
        [Paragraph("<b>Degree of Protection</b>", lbl_s), Paragraph(str(row.get("IP / IK", "-")), val_s), "", ""],
        [Paragraph("<b>Quality Standards</b>", lbl_s), Paragraph(str(row.get("Standards", "-")), val_s), "", ""],
    ]
    t_spec = Table(spec_data, colWidths=[125, 148, 125, 149])
    t_spec.setStyle(TableStyle([
        ("SPAN", (0, 0), (3, 0)),
        ("SPAN", (1, 8), (3, 8)),
        ("SPAN", (1, 9), (3, 9)),
        ("SPAN", (1, 10), (3, 10)),
        ("BACKGROUND", (0, 0), (3, 0), GREEN_DARK),
        ("BACKGROUND", (0, 1), (0, 10), GREEN_LIGHT),
        ("BACKGROUND", (2, 1), (2, 7), GREEN_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, GRAY_BORDER),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_spec)
    elements.append(Spacer(1, 10))

    # Bottom 3 Images (Product, Dimension, Application)
    def make_img_cell(cat, fname, label, w=165, h=140):
        p = img_path(cat, fname)
        if p:
            return RLImage(p, width=w, height=h, kind="proportional")
        return Paragraph(f"<font color='#888888' size=9>[ {label} ]</font>",
                         ParagraphStyle("Ctr", alignment=1))

    img_row = [[
        make_img_cell("product", row.get("Product Photo"), "Product Photo"),
        make_img_cell("dimension", row.get("Dimension Photo"), "Product Dimension"),
        make_img_cell("application", row.get("Application Photo"), "Application Photo"),
    ]]
    t_img = Table(img_row, colWidths=[182, 182, 183], rowHeights=[155])
    t_img.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, GRAY_BORDER),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    elements.append(t_img)
    elements.append(Spacer(1, 8))
    elements.append(Paragraph("<font size=8 color='#2E7D32'><b>\" The Lighting Expert \"</b></font>",
                              ParagraphStyle("Ftr", alignment=2)))

    doc.build(elements)
    buf.seek(0)
    return buf

# ==========================================
# UI Tabs
# ==========================================
st.title("💡 Ritzlite Lighting Spec Sheet Generator")
tab1, tab2 = st.tabs(["📄 Generate Spec Sheet (导出规格书)", "➕ Add New Model (新增型号)"])

df = load_data()

with tab1:
    if df.empty:
        st.warning("Database is empty. Please add a model in the 'Add New Model' tab.")
    else:
        col_left, col_right = st.columns([1, 2])
       # 1. 关键词搜索
search_q = st.text_input("🔍 Search (Model / Order Code / Wattage)", placeholder="e.g., 800W, GL2310025955, 9D")

# 2. 级联筛选（若 CSV 有 Brand / Category 列可一并加入）
f_col1, f_col2 = st.columns(2)
series_options = ["All"] + sorted(df["Series"].dropna().unique().tolist())
cct_options = ["All"] + sorted(df["CCT"].dropna().astype(str).unique().tolist())

sel_series = f_col1.selectbox("Series", series_options)
sel_cct = f_col2.selectbox("CCT", cct_options)

filtered = df.copy()
if sel_series != "All":
    filtered = filtered[filtered["Series"] == sel_series]
if sel_cct != "All":
    filtered = filtered[filtered["CCT"].astype(str) == sel_cct]
if search_q.strip():
    q = search_q.strip().lower()
    mask = (
        filtered["Model Description"].astype(str).str.lower().str.contains(q, na=False)
        | filtered["Order Code"].astype(str).str.lower().str.contains(q, na=False)
        | filtered["Wattage (W)"].astype(str).str.lower().str.contains(q, na=False)
    )
    filtered = filtered[mask]

st.caption(f"Matched: {len(filtered)} models")
model_list = filtered["Model Description"].tolist() if not filtered.empty else df["Model Description"].tolist()
model_name = st.selectbox("MODEL DESCRIPTION (主型号)", model_list)

            row = df[df["Model Description"] == model_name].iloc[0]
            pdf_bytes = build_pdf(row, project_title, location, legend_code, addon_text)
            safe_name = model_name.replace(" ", "_").replace("/", "-")[:40]
            st.download_button(
                label="⬇️ Download A4 PDF",
                data=pdf_bytes,
                file_name=f"Ritzlite_Spec_{safe_name}.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )

        with col_right:
            st.subheader("Live Preview")
            full_title = f"{model_name} {addon_text}".strip()
            st.markdown(f"**{full_title}**")
            st.caption(f"Series: {row.get('Series', '-')} | Order Code: {row.get('Order Code', '-')} | {row.get('Standards', '-')}")
            c1, c2, c3 = st.columns(3)
            c1.metric("Wattage", f"{row.get('Wattage (W)', '-')} W")
            c2.metric("Lumen", f"{row.get('Lumen (lm)', '-')} lm")
            c3.metric("Efficacy", f"{row.get('Efficacy (lm/W)', '-')} lm/W")

            st.markdown("**Features:**")
            st.text(str(row.get("Features", "")).replace("\\n", "\n"))

            ic1, ic2, ic3 = st.columns(3)
            for col, cat, label, key in [
                (ic1, "product", "Product Photo", "Product Photo"),
                (ic2, "dimension", "Product Dimension", "Dimension Photo"),
                (ic3, "application", "Application Photo", "Application Photo"),
            ]:
                p = img_path(cat, row.get(key))
                if p:
                    col.image(p, caption=label, use_container_width=True)
                else:
                    col.info(f"[{label}]\nNo image uploaded yet")

with tab2:
    st.subheader("Add New Luminaire Model")
    with st.form("add_model_form", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            series = st.text_input("Series *", placeholder="e.g., OSRAM Simplitz Floodlight V3-General")
            order_code = st.text_input("Order Code", placeholder="e.g., GL23100174055")
            wattage = st.number_input("Wattage (W) *", min_value=1.0, step=1.0, value=50.0)
            lumen = st.number_input("Lumen (lm) *", min_value=1.0, step=10.0, value=7000.0)
            cct = st.selectbox("CCT *", ["2700K", "3000K", "4000K", "5000K", "5700K", "6500K"])
            beam_angle = st.text_input("Beam Angle *", placeholder="e.g., 20D, 30D, 150x70D")
            cri = st.text_input("CRI", value=">80")
            adj_angle = st.text_input("Adjustable Angle Range", value="N/A")
        with c2:
            voltage = st.text_input("Input Voltage", value="AC220-240V 50/60Hz")
            pf = st.text_input("Power Factor", value=">0.95")
            dimmable = st.selectbox("Dimmable", ["On/Off", "0-10V Dimming", "1-10V Dimming", "DALI 2", "DMX-RDM"])
            ip_ik = st.text_input("IP / IK Rating", value="IP66 / IK08")
            lifespan = st.text_input("Lifespan", value="50,000 hours (L70)")
            op_temp = st.text_input("Operating Temp.", value="-30°C to +50°C")
            dims = st.text_input("Dimensions & Weight", placeholder="e.g., 266×198×46mm (1.5kg)")
            materials = st.text_input("Materials", value="Die-casting aluminum, tempered glass")
        standards = st.text_input("Quality Standards", value="Class I / CB / CQC / RoHS")
        used_in = st.text_input("Commonly Used In", placeholder="e.g., Facade lighting, parking lots")
        driver = st.text_input("LED Driver", value="Integrated (On/Off)")
        features = st.text_area("Features (one per line)", placeholder="• Feature 1\n• Feature 2")

        u1, u2, u3 = st.columns(3)
        f_prod = u1.file_uploader("Upload Product Photo", type=["png", "jpg", "jpeg"])
        f_dim = u2.file_uploader("Upload Dimension Drawing", type=["png", "jpg", "jpeg"])
        f_app = u3.file_uploader("Upload Application Photo", type=["png", "jpg", "jpeg"])

        submitted = st.form_submit_button("💾 Save New Model", type="primary")
        if submitted:
            if not series or not beam_angle:
                st.error("Please fill in required fields marked with *.")
            else:
                efficacy = round(lumen / wattage, 2)
                model_desc = f"{series} {int(wattage) if wattage.is_integer() else wattage}W {int(lumen) if lumen.is_integer() else lumen}lm {cct} {beam_angle}"

                def save_img(file_obj, cat):
                    if file_obj is None:
                        return ""
                    save_path = os.path.join(IMG_DIRS[cat], file_obj.name)
                    with open(save_path, "wb") as f:
                        f.write(file_obj.getbuffer())
                    return file_obj.name

                new_row = {
                    "Model Description": model_desc,
                    "Series": series,
                    "Order Code": order_code,
                    "Wattage (W)": wattage,
                    "Lumen (lm)": lumen,
                    "Efficacy (lm/W)": efficacy,
                    "CCT": cct,
                    "Beam Angle": beam_angle,
                    "CRI": cri,
                    "Light Source": "LED",
                    "Adjustable Angle Range": adj_angle,
                    "Input Voltage": voltage,
                    "Power Factor": pf,
                    "Dimmable": dimmable,
                    "IP / IK": ip_ik,
                    "Lifespan": lifespan,
                    "Operating Temp.": op_temp,
                    "Dimensions": dims,
                    "Materials": materials,
                    "Standards": standards,
                    "Commonly Used In": used_in,
                    "LED Driver": driver,
                    "Features": features.replace("\n", "\\n"),
                    "Logo File": "",
                    "Product Photo": save_img(f_prod, "product"),
                    "Dimension Photo": save_img(f_dim, "dimension"),
                    "Application Photo": save_img(f_app, "application"),
                }
                df_new = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                df_new.to_csv(DATA_PATH, index=False)
                st.success(f"Saved: {model_desc}! Refresh or switch back to Tab 1 to use it.")
