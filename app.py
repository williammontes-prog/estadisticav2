import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from pandas.api.types import is_numeric_dtype
import plotly.express as px

st.set_page_config(
    page_title="Análisis de Frecuencias",
    layout="wide"
)

st.title("📊 Generador de Tablas de Frecuencia y Gráficos")

# Cargar archivo
archivo = st.file_uploader(
    "Seleccione un archivo"
)

if archivo is not None:

    extension = archivo.name.split(".")[-1].lower()

    if extension not in ["csv", "xlsx"]:
        st.warning(
            "⚠️ Archivo no válido. Solo se permiten archivos CSV y Excel."
        )
        archivo = None
        st.stop()

if archivo is not None:

    try:

        # Leer archivo
        if archivo.name.endswith(".csv"):
            df = pd.read_csv(archivo)
        else:
            df = pd.read_excel(archivo)

        st.success("Archivo cargado correctamente")

# Dimensiones del dataset
        filas, columnas = df.shape

        col1, col2 = st.columns(2)

        with col1:
         st.metric(
        label="📄 Número de filas",
        value=filas
    )

        with col2:
         st.metric(
        label="📊 Número de columnas",
        value=columnas
         )

        st.subheader("Vista previa del Dataset")
        st.dataframe(df.head())

        # Selección de columna
        columna = st.selectbox(
            "Seleccione una columna",
            df.columns
        )

        if columna:

            st.subheader(f"Tabla de Frecuencias - {columna}")

            frecuencia = (
                df[columna]
                .value_counts(dropna=False)
                .reset_index()
            )

            frecuencia.columns = ["Valor", "Frecuencia"]

            frecuencia["Frecuencia Relativa (%)"] = (
                frecuencia["Frecuencia"]
                / frecuencia["Frecuencia"].sum()
                * 100
            ).round(2)

            frecuencia["Frecuencia Acumulada"] = (
                frecuencia["Frecuencia"].cumsum()
            )

            st.dataframe(frecuencia)

            # Descargar tabla
            csv = frecuencia.to_csv(index=False).encode("utf-8")

            st.download_button(
                "📥 Descargar Tabla de Frecuencias",
                csv,
                file_name=f"frecuencia_{columna}.csv",
                mime="text/csv"
            )

            # Opciones de gráficos
            opciones = [
                "Barras",
                "Barras Horizontales",
                "Líneas",
                "Pastel",
                "Área"
            ]

            # Si la variable es numérica
            if is_numeric_dtype(df[columna]):
                opciones.extend([
                    "Histograma",
                    "Boxplot"
                ])

            tipo_grafico = st.selectbox(
                "Seleccione el tipo de gráfico",
                opciones
            )

            st.subheader(f"Gráfico: {tipo_grafico}")

            fig, ax = plt.subplots(figsize=(10, 5))

            # Barras
            if tipo_grafico == "Barras":

                ax.bar(
                    frecuencia["Valor"].astype(str),
                    frecuencia["Frecuencia"]
                )

                ax.set_xlabel(columna)
                ax.set_ylabel("Frecuencia")

             

            # Barras horizontales
            elif tipo_grafico == "Barras Horizontales":

                ax.barh(
                    frecuencia["Valor"].astype(str),
                    frecuencia["Frecuencia"]
                )

                ax.set_xlabel("Frecuencia")
                ax.set_ylabel(columna)

            # Líneas
            elif tipo_grafico == "Líneas":

                ax.plot(
                    frecuencia["Valor"].astype(str),
                    frecuencia["Frecuencia"],
                    marker="o"
                )

                ax.set_xlabel(columna)
                ax.set_ylabel("Frecuencia")

            # Pastel
            elif tipo_grafico == "Pastel":

                ax.pie(
                    frecuencia["Frecuencia"],
                    labels=frecuencia["Valor"].astype(str),
                    autopct="%1.1f%%"
                )

            # Área
            elif tipo_grafico == "Área":

                ax.fill_between(
                    range(len(frecuencia)),
                    frecuencia["Frecuencia"]
                )

                ax.set_xticks(range(len(frecuencia)))

                ax.set_xticklabels(
                    frecuencia["Valor"].astype(str),
                    rotation=45
                )

                ax.set_ylabel("Frecuencia")

            # Histograma
            elif tipo_grafico == "Histograma":

                ax.hist(
                    df[columna].dropna(),
                    bins=10
                )

                ax.set_xlabel(columna)
                ax.set_ylabel("Frecuencia")

            # Boxplot
            elif tipo_grafico == "Boxplot":

                ax.boxplot(
                    df[columna].dropna()
                )

                ax.set_ylabel(columna)

            if tipo_grafico != "Pastel":
                ax.set_title(f"Análisis de {columna}")

            plt.tight_layout()

            st.pyplot(fig)

    except Exception as e:
        st.error(f"Error al procesar el archivo: {e}")

else:
    st.info("Cargue un archivo para comenzar.")