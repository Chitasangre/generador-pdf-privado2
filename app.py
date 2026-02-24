import streamlit as st
import pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import HRFlowable
from reportlab.lib import colors
from reportlab.lib.units import inch
from datetime import datetime
import io

# 🔐 CONTRASEÑA
PASSWORD = "Conchi2026"

def check_password():
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False

    if not st.session_state.password_correct:
        password = st.text_input("Introduce la contraseña", type="password")
        if password == PASSWORD:
            st.session_state.password_correct = True
        else:
            st.stop()

check_password()

st.title("Generador de PDF desde Excel")

uploaded_file = st.file_uploader("Sube tu archivo Excel (.xlsx)", type=["xlsx"])

if uploaded_file:
    df = pd.read_excel(uploaded_file)
    df.columns = df.columns.str.lower().str.strip()

    def find_column(possible_names):
        for col in df.columns:
            for name in possible_names:
                if name in col:
                    return col
        return None

    fecha_col = find_column(["fecha", "dia", "data"])
    programa_col = find_column(["programa", "obra"])
    direccion_col = find_column(["direccion", "director"])
    lugar_col = find_column(["lugar", "sala", "espacio"])
    instrumento_col = find_column(["instrumento"])

    if not all([fecha_col, programa_col, direccion_col, lugar_col, instrumento_col]):
        st.error("No se pudieron detectar todas las columnas necesarias.")
        st.stop()

    df[fecha_col] = pd.to_datetime(df[fecha_col], errors="coerce")

    fecha_filtro = st.date_input("Fecha exacta")
    programa_filtro = st.selectbox("Programa", ["Todos"] + sorted(df[programa_col].dropna().unique()))
    lugar_filtro = st.selectbox("Lugar", ["Todos"] + sorted(df[lugar_col].dropna().unique()))
    instrumento_filtro = st.selectbox("Instrumento", ["Todos"] + sorted(df[instrumento_col].dropna().unique()))

    filtered_df = df.copy()

    if fecha_filtro:
        filtered_df = filtered_df[filtered_df[fecha_col].dt.date == fecha_filtro]

    if programa_filtro != "Todos":
        filtered_df = filtered_df[filtered_df[programa_col] == programa_filtro]

    if lugar_filtro != "Todos":
        filtered_df = filtered_df[filtered_df[lugar_col] == lugar_filtro]

    if instrumento_filtro != "Todos":
        filtered_df = filtered_df[filtered_df[instrumento_col] == instrumento_filtro]

    st.write(f"Registros encontrados: {len(filtered_df)}")
    st.dataframe(filtered_df)

    if st.button("Generar PDF"):
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        elements.append(Paragraph("LISTADO DE ACTIVIDAD", styles["Heading1"]))
        elements.append(Spacer(1, 0.3 * inch))

        for _, row in filtered_df.iterrows():
            elements.append(Paragraph(f"PROGRAMA: {row[programa_col]}", styles["Normal"]))
            elements.append(Paragraph(f"DIRECCIÓN: {row[direccion_col]}", styles["Normal"]))
            elements.append(Paragraph(f"LUGAR: {row[lugar_col]}", styles["Normal"]))
            elements.append(Paragraph(f"FECHA EXACTA: {row[fecha_col].date()}", styles["Normal"]))
            elements.append(Spacer(1, 0.2 * inch))
            elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
            elements.append(Spacer(1, 0.2 * inch))

        doc.build(elements)
        buffer.seek(0)

        nombre = f"Listado_{datetime.now().strftime('%Y-%m-%d')}.pdf"

        st.download_button("Descargar PDF", buffer, nombre, "application/pdf")
