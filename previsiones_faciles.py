"""Página de previsiones sencilla, reutilizando el motor validado del TFM.

El ejemplo del 09/12/2011 es histórico. Una nueva previsión necesita
un archivo con datos del usuario y no implica servicio en tiempo real.
"""
from datetime import timedelta
import hashlib

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from generador_ui import preparar_carga
from motor_previsiones import generar_prevision


def _fecha(fecha):
    if pd.isna(fecha):
        return "Fecha no disponible"
    return pd.Timestamp(fecha).strftime("%d/%m/%Y")


def _estado(previsto, objetivo, gbp, titulo="La estimación"):
    diferencia = float(previsto) - float(objetivo)
    if diferencia < 0:
        st.error(
            f"**ALERTA: INGRESOS POR DEBAJO DEL OBJETIVO**. "
            f"{titulo} está {gbp(-diferencia)} por debajo de lo que has indicado."
        )
        st.write(
            "Conviene revisar los ingresos y la planificación. "
            "La aplicación no toma decisiones por ti."
        )
    else:
        st.success(
            f"**SIN ALERTA POR OBJETIVO**. "
            f"{titulo} alcanza el importe elegido o lo supera en {gbp(diferencia)}."
        )


def _resumen(previsto, objetivo, fecha, gbp):
    a, b = st.columns(2, gap="medium")
    a.metric(f"Ingresos previstos · {fecha}", gbp(previsto))
    b.metric("Objetivo de ingresos", gbp(objetivo))
    _estado(previsto, objetivo, gbp)
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=["Previsión", "Objetivo"],
        y=[previsto, objetivo],
        marker_color=["#2868A1", "#16857D"],
        text=[gbp(previsto), gbp(objetivo)],
        textposition="auto",
        hovertemplate="%{x}: %{y:,.2f} £<extra></extra>",
    ))
    fig.update_layout(
        height=320, showlegend=False,
        yaxis_title="Ingresos en libras (£)",
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        margin=dict(t=25, b=35, l=20, r=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def _ver_ejemplo(get, gbp):
    fila = get("prevision", [
        "FechaPrevision", "UltimaFechaConocida", "IngresoPrevisto",
        "UmbralAdaptativo", "Media7", "MAE_TestHistorico", "WAPE_TestHistorico",
    ])
    if fila is None or fila.empty:
        st.warning("No está disponible el ejemplo de previsión histórica.")
        return

    row = fila.iloc[0]
    previsto = float(row["IngresoPrevisto"])
    umbral = float(row["UmbralAdaptativo"])
    st.subheader("Previsión de ejemplo")
    st.write(
        f"Con las ventas registradas hasta **{_fecha(row['UltimaFechaConocida'])}**, "
        f"el sistema estimó los ingresos de **{_fecha(row['FechaPrevision'])}**."
    )
    st.caption(
        "Es una simulación histórica basada en ventas de 2010–2011. "
        "No es una previsión de hoy ni corresponde a una empresa conectada."
    )
    objetivo = st.number_input(
        "¿Cuánto necesita ingresar la empresa en esa jornada? (£)",
        min_value=0.0, value=50000.0, step=1000.0,
        key="fi_prevision_objetivo_historico",
    )
    _resumen(previsto, objetivo, _fecha(row["FechaPrevision"]), gbp)

    if previsto < umbral:
        st.warning(
            "Además, la previsión está por debajo del umbral calculado "
            "con el histórico reciente."
        )
    else:
        st.caption(
            "Según el umbral histórico automático, esta jornada no activa "
            "un aviso adicional."
        )

    def ir_a_alertas():
        st.session_state["fi_navegacion_facil_v42"] = "Alertas financieras"

    st.button(
        "Examinar las alertas",
        use_container_width=True,
        on_click=ir_a_alertas,
        key="fi_previsiones_ir_alertas",
    )

    with st.expander("¿Cómo de fiable fue este sistema en las pruebas históricas?"):
        a, b = st.columns(2)
        a.metric("Error medio de las pruebas", gbp(row["MAE_TestHistorico"]))
        b.metric("Error porcentual global", f"{float(row['WAPE_TestHistorico']):.2f} %")
        st.caption(
            "Son errores retrospectivos del dataset de ejemplo; "
            "no garantizan precisión con los datos de otra empresa. "
            "El modelo puede equivocarse, especialmente en jornadas atípicas."
        )


def _cargar_serie(archivo):
    contenido = archivo.getvalue()
    formato = archivo.name.lower()
    separador, decimal = ";", ","
    if formato.endswith(".csv"):
        with st.expander("Opciones del archivo CSV (solo si no carga correctamente)"):
            opcion = st.selectbox(
                "¿Cómo están separados los datos?",
                [
                    "Punto y coma (;) y decimales con coma",
                    "Coma (,) y decimales con punto",
                    "Punto y coma (;) y decimales con punto",
                ],
                key="fi_previsiones_csv_formato",
            )
        separador, decimal = {
            "Punto y coma (;) y decimales con coma": (";", ","),
            "Coma (,) y decimales con punto": (",", "."),
            "Punto y coma (;) y decimales con punto": (";", "."),
        }[opcion]
    firma = hashlib.sha256(contenido).hexdigest()[:16] + separador + decimal
    # El motor admite las transacciones Online Retail o un histórico diario.
    # La clasificación se hace por las columnas reales, no por el nombre del archivo.
    import io
    from motor_previsiones import leer_archivo
    tabla = leer_archivo(contenido, archivo.name, separador, decimal)
    if set(("Fecha", "IngresoComercial")).issubset(tabla.columns):
        tipo = "diario"
    elif set(("InvoiceNo", "StockCode", "Description", "Quantity",
              "InvoiceDate", "UnitPrice", "CustomerID", "Country")).issubset(tabla.columns):
        tipo = "retail"
    else:
        raise ValueError(
            "El archivo debe tener las columnas Fecha e IngresoComercial, "
            "o las ocho columnas del histórico Online Retail."
        )
    serie, auditoria = preparar_carga(
        contenido, archivo.name, tipo, separador, decimal
    )
    return serie, auditoria, firma + tipo


def _nueva_prevision(gbp):
    st.subheader("Crear una nueva previsión")
    st.write(
        "Solo necesitas las ventas de jornadas anteriores. "
        "El sistema prepara los datos y realiza el cálculo."
    )
    st.info(
        "Este prototipo genera estimaciones bajo demanda y necesita "
        "al menos 37 jornadas completas. No está conectado a ventas en directo."
    )
    archivo = st.file_uploader(
        "1. Selecciona tu archivo de ventas (Excel o CSV)",
        type=["xlsx", "csv"],
        key="fi_previsiones_archivo",
    )
    with st.expander("¿No tienes un archivo? Ver un ejemplo de formato"):
        st.write(
            "El formato sencillo necesita dos columnas: **Fecha** e "
            "**IngresoComercial**. Cada fila representa una jornada con datos completos."
        )
        st.download_button(
            "Descargar plantilla de ejemplo",
            data=("Fecha;IngresoComercial\n"
                  "2011-01-03;25000,00\n"
                  "2011-01-04;30000,00\n").encode("utf-8-sig"),
            file_name="plantilla_ingresos_diarios.csv",
            mime="text/csv",
            key="fi_previsiones_plantilla",
        )
    if archivo is None:
        st.caption("Elige un archivo para continuar con los siguientes pasos.")
        return
    try:
        with st.spinner("Comprobando las ventas del archivo..."):
            serie, auditoria, firma = _cargar_serie(archivo)
    except Exception as error:
        st.error(f"No hemos podido interpretar el archivo: {error}")
        return

    st.success(f"Archivo preparado: {len(serie)} jornadas con datos.")
    fechas = serie["Fecha"].dt.date.tolist()
    opciones = fechas[36:]
    cierre_por_defecto = max(0, len(opciones) - 2)
    cierre = st.selectbox(
        "2. ¿Cuál es la última jornada completa de ventas?",
        opciones, index=cierre_por_defecto,
        format_func=lambda d: d.strftime("%d/%m/%Y"),
        key="fi_previsiones_cierre_" + firma,
    )
    posteriores = serie.loc[serie["Fecha"].dt.date > cierre, "Fecha"]
    sugerida = (
        posteriores.iloc[0].date()
        if len(posteriores) else cierre + timedelta(days=1)
    )
    fecha = st.date_input(
        "3. ¿Para qué jornada necesitas la previsión?",
        value=sugerida,
        min_value=cierre + timedelta(days=1),
        key="fi_previsiones_fecha_" + firma + str(cierre),
    )
    st.caption(
        "Debes elegir la primera jornada operativa después del cierre. "
        "Los días posteriores al cierre, si los hay en el archivo, "
        "no se usan como información conocida."
    )
    confirma = st.checkbox(
        "Confirmo que las ventas hasta el cierre están completas "
        "y que he elegido la siguiente jornada operativa.",
        key="fi_previsiones_confirmar_" + firma + str(cierre) + str(fecha),
    )
    identidad = (firma, str(cierre), str(fecha))
    if st.button(
        "Calcular los ingresos previstos",
        type="primary", use_container_width=True,
        disabled=not confirma, key="fi_previsiones_calcular",
    ):
        try:
            if len(posteriores) and fecha != sugerida:
                raise ValueError(
                    "Con este histórico solo puede simularse la jornada "
                    f"siguiente: {sugerida:%d/%m/%Y}. "
                    "Si necesitas otra fecha, cambia la jornada de cierre."
                )
            with st.spinner("Calculando la previsión de la próxima jornada..."):
                resultado = generar_prevision(serie, cierre, fecha)
            st.session_state["fi_prevision_nueva"] = (identidad, resultado)
        except Exception as error:
            st.session_state.pop("fi_prevision_nueva", None)
            st.error(f"No se pudo calcular la previsión: {error}")
    guardado = st.session_state.get("fi_prevision_nueva")
    if not confirma or guardado is None or guardado[0] != identidad:
        return

    datos = guardado[1]
    objetivo = st.number_input(
        "Objetivo de ingresos para esta jornada (£)",
        min_value=0.0, value=30000.0, step=1000.0,
        key="fi_prevision_objetivo_nuevo",
    )
    st.subheader("Resultado de tu previsión")
    _resumen(
        float(datos["IngresoPrevisto"]), objetivo,
        _fecha(datos["FechaPrevision"]), gbp,
    )
    if float(datos["IngresoPrevisto"]) < float(datos["UmbralAdaptativo"]):
        st.warning("También se activa una alerta por ingresos bajos respecto al histórico reciente.")
    else:
        st.caption("El umbral histórico automático no activa otra alerta.")
    st.caption(
        f"Se usaron {datos['JornadasCompletas']} jornadas conocidas. "
        "Esta predicción necesita validación con datos nuevos antes de "
        "utilizarla como base de decisiones financieras reales."
    )
    exportar = dict(datos, ObjetivoSimulado=objetivo,
                    AlertaObjetivo=float(datos["IngresoPrevisto"]) < objetivo)
    st.download_button(
        "Guardar previsión en CSV",
        data=pd.DataFrame([exportar]).to_csv(
            index=False, sep=";", decimal=","
        ).encode("utf-8-sig"),
        file_name="prevision_generada.csv",
        mime="text/csv",
        key="fi_previsiones_descarga",
    )


def mostrar_previsiones(get, gbp):
    st.title("Previsiones de ingresos")
    st.write("Conoce los ingresos esperados y comprueba si alcanzan el objetivo de la empresa.")
    modo = st.radio(
        "¿Qué quieres hacer?",
        ["Consultar una previsión de ejemplo", "Calcular una nueva previsión"],
        horizontal=True,
        key="fi_previsiones_modo",
    )
    st.divider()
    if modo == "Consultar una previsión de ejemplo":
        _ver_ejemplo(get, gbp)
    else:
        _nueva_prevision(gbp)
