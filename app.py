import streamlit as st
from src.load_file import cargar_csv, validar_dataframes
from src.statistics import calcular_estadisticas, calcular_exactitud, PUNTOS_REFERENCIA
from src.plots import generar_graficos, mostrar_resultados, mostrar_exactitud
from PIL import Image
import os

def main():
    st.set_page_config(page_title="Evaluación ISO 17123-8", layout="centered")
    st.title("Evaluación ISO 17123-8 para equipos GNSS")

    with st.sidebar:
        st.header("Parámetros de entrada")
        serie = st.text_input("Número de serie del equipo", placeholder="PEX5-...")
        nro_rovers = st.number_input("Cantidad de rovers", min_value=1, value=1)
        sigma_fab_xy = st.number_input(
            "Precisión de fábrica horizontal (m)",
            value=0.007,
            step=0.001,
            format="%.3f"
        )
        sigma_fab_z = st.number_input(
            "Precisión de fábrica vertical (m)",
            value=0.012,
            step=0.001,
            format="%.3f"
        )

        st.divider()
        evaluar_exactitud = st.checkbox("Incluir evaluación de exactitud", value=False)

        if evaluar_exactitud:
            tolerancia_exactitud = st.number_input(
                "Tolerancia de exactitud 2D (m)",
                value=0.004,
                step=0.001,
                format="%.3f"
            )

        st.header("Carga de archivos")
        if evaluar_exactitud:
            lista_puntos = list(PUNTOS_REFERENCIA.keys())
            punto_1 = st.selectbox("Punto de referencia 1", lista_puntos, index=0)
            archivo_pa01 = st.file_uploader(f"Archivo CSV de {punto_1}", type="csv")

            punto_2 = st.selectbox("Punto de referencia 2", lista_puntos, index=1)
            archivo_pa02 = st.file_uploader(f"Archivo CSV de {punto_2}", type="csv")
        else:
            archivo_pa01 = st.file_uploader("Archivo CSV de PA01", type="csv")
            archivo_pa02 = st.file_uploader("Archivo CSV de PA02", type="csv")

    if archivo_pa01 and archivo_pa02:
        df1 = cargar_csv(archivo_pa01)
        df2 = cargar_csv(archivo_pa02)

        if validar_dataframes(df1, df2):
            resultados = calcular_estadisticas(df1, df2, sigma_fab_xy, sigma_fab_z, nro_rovers)

            st.divider()
            mostrar_resultados(resultados, serie)

            if evaluar_exactitud:
                exactitud_1 = calcular_exactitud(df1, punto_1, tolerancia_exactitud)
                exactitud_2 = calcular_exactitud(df2, punto_2, tolerancia_exactitud)
                st.divider()
                mostrar_exactitud(exactitud_1, exactitud_2, tolerancia_exactitud)

            st.divider()
            generar_graficos(df1, df2)

    # Insertar logos
    col1, col2 = st.columns(2, vertical_alignment="bottom")
    with col1:
        if os.path.exists("files/metta_logo_hd.png"):
            st.logo(Image.open("files/metta_logo_hd.png"))
    with col2:
        if os.path.exists("files/Shabby stamp(bonus).png"):
            st.image(Image.open("files/Shabby stamp(bonus).png"), width=170)

if __name__ == "__main__":
    main()