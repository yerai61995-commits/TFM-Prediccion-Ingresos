"""Vistas financieras interactivas — Financial Intelligence v4.1.

Se apoyan en datos transaccionales reales de UCI Online Retail (2010–2011).
No modifican las predicciones, el modelo ni los experimentos del TFM.
El Excel puede estar localmente o cargarse desde la interfaz, sin publicarlo.
"""
from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analisis_comercial import limpiar, PAISES, etiqueta

RAIZ = Path(__file__).resolve().parent
AZUL = "#2868A1"
VERDE = "#16857D"


@st.cache_data(show_spinner=False)
def _leer_local(ruta, version):
    return limpiar(pd.read_excel(ruta, engine="openpyxl"))


@st.cache_data(show_spinner=False)
def _leer_subido(contenido):
    return limpiar(pd.read_excel(BytesIO(contenido), engine="openpyxl"))


def cargar_historico():
    """Carga el Excel local o lo solicita en el centro de la página.

    Si el usuario lo sube, se conserva durante esta sesión de Streamlit
    para no repetir la carga al cambiar de pantalla.
    """
    ruta = next((p for p in (RAIZ / "Online Retail.xlsx", RAIZ / "data" / "Online Retail.xlsx")
                 if p.is_file()), None)
    if ruta is not None:
        st.sidebar.caption("Excel transaccional: disponible localmente")
        try:
            return _leer_local(str(ruta), ruta.stat().st_mtime_ns)
        except (OSError, ValueError, ImportError) as error:
            st.error(f"No se pudo leer el archivo de transacciones: {error}")
            return None

    contenido = st.session_state.get("fi_excel_bytes_v42")
    if contenido is None:
        with st.container(border=True):
            st.subheader("Activar el análisis interactivo")
            st.write(
                "Los 10 archivos CSV de resultados están disponibles, pero no incluyen "
                "todas las transacciones por fecha. Sube el archivo **Online Retail.xlsx** "
                "para activar el panel con filtros, gráficos y comparativas."
            )
            archivo = st.file_uploader(
                "Selecciona Online Retail.xlsx",
                type=["xlsx"],
                key="fi_excel_carga_principal_v42",
            )
            st.caption(
                "El archivo se procesa en tu sesión de Streamlit; "
                "no se añade al repositorio de GitHub."
            )
            if archivo is not None:
                contenido = archivo.getvalue()
                st.session_state["fi_excel_bytes_v42"] = contenido
    if contenido is None:
        return None

    try:
        datos = _leer_subido(contenido)
        st.caption("Excel original cargado correctamente para esta sesión.")
        return datos
    except (OSError, ValueError, ImportError) as error:
        st.error(f"No se pudo procesar el Excel: {error}")
        st.session_state.pop("fi_excel_bytes_v42", None)
        return None


def controles_filtros(df, prefijo):
    """Los widgets filtran ingresos, KPIs, rankings y gráficos juntos."""
    meses = sorted(df["Mes"].unique().tolist())
    paises = [PAISES] + sorted(df["Country"].unique().tolist())
    st.markdown("**Explora los datos** · modifica los filtros y todos los resultados se recalcularán.")
    a, b, c = st.columns([1.5, 1.05, 0.8])
    with a:
        intervalo = st.select_slider(
            "Periodo (mes inicial y final)",
            options=meses,
            value=(meses[0], meses[-1]),
            format_func=etiqueta,
            key=f"{prefijo}_intervalo",
        )
    with b:
        pais = st.selectbox("País / mercado", paises, key=f"{prefijo}_pais")
    with c:
        top = st.selectbox(
            "Elementos en rankings", [5, 10, 15, 20],
            index=[5, 10, 15, 20].index(
                int(st.session_state.get("fi_top_preferido", 10))
                if int(st.session_state.get("fi_top_preferido", 10)) in (5, 10, 15, 20)
                else 10
            ),
            key=f"{prefijo}_top",
        )
    inicio, fin = intervalo
    sub = df.loc[df["Mes"].between(inicio, fin)]
    if pais != PAISES:
        sub = sub.loc[sub["Country"] == pais]
    return sub, intervalo, pais, top, meses


def dibujar_evolucion(sub, plot_style, clave):
    mensual = (
        sub.groupby("Mes", as_index=False)["IngresoComercial"].sum()
        .sort_values("Mes")
    )
    mensual["Fecha"] = pd.to_datetime(mensual["Mes"] + "-01")
    a, b = st.columns(2)
    with a:
        granularidad = st.radio(
            "Agrupación", ["Mes", "Jornada registrada"],
            horizontal=True, key=f"{clave}_granularidad"
        )
    with b:
        preferencia = st.session_state.get("fi_grafico_preferido", "Columnas")
        tipo = st.radio(
            "Gráfico", ["Columnas", "Línea"],
            horizontal=True,
            index=0 if preferencia == "Columnas" else 1,
            key=f"{clave}_grafico",
        )
    if granularidad == "Mes":
        grafico = mensual
        eje = "Fecha"
        titulo_eje = "Mes"
    else:
        grafico = (
            sub.assign(Fecha=sub["InvoiceDate"].dt.normalize())
            .groupby("Fecha", as_index=False)["IngresoComercial"].sum()
            .sort_values("Fecha")
        )
        eje = "Fecha"
        titulo_eje = "Fecha"
    labels = {"Fecha": titulo_eje, "IngresoComercial": "Ingresos netos (£)"}
    if tipo == "Línea":
        fig = px.line(
            grafico, x=eje, y="IngresoComercial",
            labels=labels, markers=True,
            color_discrete_sequence=[VERDE],
        )
    else:
        fig = px.bar(
            grafico, x=eje, y="IngresoComercial",
            labels=labels, color_discrete_sequence=[AZUL],
        )
    if granularidad == "Mes":
        fig.update_xaxes(dtick="M1", tickformat="%m/%Y")
    st.plotly_chart(plot_style(fig, 355), use_container_width=True)
    st.caption(
        "Importes comerciales netos históricos; incluyen devoluciones. "
        "Las jornadas sin registros no se imputan como cero."
    )
    return mensual


def metricas_filtradas(sub, gbp, number):
    ingresos = float(sub["IngresoComercial"].sum())
    facturas = int(sub["InvoiceNo"].nunique())
    clientes = int(sub["CustomerID"].nunique())
    jornadas = int(sub["InvoiceDate"].dt.normalize().nunique())
    mercados = sub.groupby("Country")["IngresoComercial"].sum()
    principal = mercados.idxmax() if not mercados.empty else "—"
    cuota = (mercados.max() / ingresos * 100) if ingresos > 0 else None
    a, b, c, d = st.columns(4)
    a.metric("Ingresos netos", gbp(ingresos))
    b.metric("Documentos de factura", number(facturas))
    c.metric("Clientes identificados", number(clientes))
    d.metric("Jornadas con datos", number(jornadas))
    st.caption(
        f"Mercado principal del periodo: **{principal}**"
        + (f" ({number(cuota, 2)} % del ingreso neto)." if cuota is not None else ".")
        + " Los clientes sin ID no se cuentan. Documentos incluyen cancelaciones."
    )


def rankings(sub, top, gbp, plot_style):
    mercados = (
        sub.groupby("Country", as_index=False)["IngresoComercial"]
        .sum().sort_values("IngresoComercial", ascending=False)
    )
    productos = (
        sub.loc[~sub["StockCode"].isin(["DOT", "POST"])]
        .groupby(["StockCode", "Description"], as_index=False)["IngresoComercial"]
        .sum()
    )
    productos = productos.loc[productos["IngresoComercial"] > 0].copy()
    productos["Producto"] = productos["Description"] + " · " + productos["StockCode"]
    productos = productos.sort_values("IngresoComercial", ascending=False)
    a, b = st.columns(2)
    with a:
        st.subheader("Ingresos por mercado")
        top_mercados = mercados.head(top).sort_values("IngresoComercial")
        if not top_mercados.empty:
            fig = px.bar(
                top_mercados, x="IngresoComercial", y="Country",
                orientation="h", color_discrete_sequence=[AZUL],
                labels={"IngresoComercial": "Ingresos netos (£)", "Country": ""},
            )
            st.plotly_chart(plot_style(fig, 390), use_container_width=True)
    with b:
        st.subheader("Productos con mayores ingresos")
        top_productos = productos.head(top).sort_values("IngresoComercial")
        if not top_productos.empty:
            fig = px.bar(
                top_productos, x="IngresoComercial", y="Producto",
                orientation="h", color_discrete_sequence=[VERDE],
                labels={"IngresoComercial": "Ingresos netos (£)", "Producto": ""},
            )
            fig.update_yaxes(tickfont=dict(size=10))
            st.plotly_chart(plot_style(fig, 390), use_container_width=True)
        else:
            st.info("No hay productos con importe neto positivo en el periodo.")
    st.caption("Los portes no se incluyen en el ranking de productos, pero sí en el ingreso neto general.")
    return mercados, productos


def _fallback_sin_excel(get, gbp, number, plot_style):
    """Métricas históricas agregadas; evita fingir un filtro de fechas sin el Excel."""
    st.info(
        "Mientras no esté disponible el Excel original, puedes explorar los "
        "ingresos agregados por país, pero no filtrar por fechas."
    )
    paises = get("paises", ["Country", "Ingresos (£)"])
    if paises is None or paises.empty:
        st.info("No se encontraron datos consolidados.")
        return
    paises = paises.copy()
    paises["Ingresos (£)"] = pd.to_numeric(paises["Ingresos (£)"], errors="coerce")
    paises = paises.dropna(subset=["Ingresos (£)"])
    if paises.empty:
        return
    total = paises["Ingresos (£)"].sum()
    opciones = [PAISES] + sorted(paises["Country"].dropna().unique().tolist())
    pais = st.selectbox("Explorar mercado", opciones, key="fi_agregado_pais")
    n = st.slider("Número de mercados mostrados", 5, 20, 10, key="fi_agregado_top")
    cuota = None
    if pais != PAISES:
        valor = float(paises.loc[paises["Country"] == pais, "Ingresos (£)"].sum())
        cuota = (100 * valor / total) if total > 0 else None
    a, b = st.columns(2)
    a.metric("Ingresos netos históricos (total)", gbp(total))
    b.metric(
        "Participación del país seleccionado",
        f"{number(cuota, 2)} %" if cuota is not None else "Selecciona un país",
    )
    top = paises.nlargest(n, "Ingresos (£)").sort_values("Ingresos (£)")
    top["Seleccionado"] = top["Country"].eq(pais)
    fig = px.bar(
        top, x="Ingresos (£)", y="Country", orientation="h",
        color="Seleccionado",
        color_discrete_map={True: VERDE, False: AZUL},
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(plot_style(fig, 400), use_container_width=True)
    st.caption("Resumen agregado de todo el histórico, sin posibilidad de segmentar por fecha.")


def mostrar_resumen_financiero(header, gbp, number, plot_style, get, conclusiones):
    header(
        "Panel financiero",
        "Exploración interactiva de ingresos, clientes, mercados y productos.",
    )
    datos = cargar_historico()
    if datos is None:
        _fallback_sin_excel(get, gbp, number, plot_style)
        return
    df, auditoria = datos
    with st.container(border=True):
        sub, intervalo, pais, top, meses = controles_filtros(df, "fi_panel")
    if sub.empty:
        st.warning("No hay operaciones registradas en este periodo y mercado.")
        return
    metricas_filtradas(sub, gbp, number)
    if intervalo[0] == meses[0] or intervalo[1] == meses[-1]:
        st.info("Los meses de inicio y final del dataset pueden tener cobertura parcial.")
    st.subheader("Cómo evolucionan los ingresos")
    mensual = dibujar_evolucion(sub, plot_style, "fi_panel")
    st.subheader("Qué mercados y productos generan ingresos")
    mercados, productos = rankings(sub, top, gbp, plot_style)
    with st.expander("Interpretación financiera y exportación", expanded=True):
        mayor = mensual.loc[mensual["IngresoComercial"].idxmax()]
        st.markdown(
            f"El mes con más ingresos del filtro es **{etiqueta(mayor['Mes'])}**, "
            f"con **{gbp(mayor['IngresoComercial'])}**."
        )
        if len(mensual) > 1:
            prev, actual = mensual.iloc[-2], mensual.iloc[-1]
            if prev["IngresoComercial"] > 0 and prev["Mes"] not in (meses[0], meses[-1]) and actual["Mes"] not in (meses[0], meses[-1]):
                cambio = (actual["IngresoComercial"] / prev["IngresoComercial"] - 1) * 100
                st.markdown(
                    f"Variación entre los últimos dos meses comparables del filtro: "
                    f"**{number(cambio, 2)} %** ({etiqueta(prev['Mes'])} a {etiqueta(actual['Mes'])})."
                )
            else:
                st.caption("La variación mensual no se presenta cuando la base no es positiva o interviene un mes de borde.")
        st.caption(
            "Estos datos no incluyen gastos, rentabilidad ni cobros efectivos. "
            "La composición por mercado refleja concentración descriptiva, no riesgo causal."
        )
        st.download_button(
            "Descargar ingresos mensuales filtrados (CSV)",
            data=mensual[["Mes", "IngresoComercial"]].to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            file_name="ingresos_filtrados.csv", mime="text/csv",
            key="fi_export_panel",
        )
    st.caption(
        f"Fuente UCI Online Retail · 2010–2011 · {number(auditoria[2])} líneas comerciales "
        f"tras eliminar {number(auditoria[1])} duplicados exactos y aplicar reglas del TFM."
    )


def mostrar_analisis_ingresos(header, gbp, number, plot_style, get):
    header(
        "Análisis de ingresos",
        "Compara periodos, filtra mercados y consulta la evolución histórica sin alterar modelos.",
    )
    datos = cargar_historico()
    if datos is None:
        st.subheader("Exploración disponible sin el Excel")
        _fallback_sin_excel(get, gbp, number, plot_style)
        return
    df, auditoria = datos
    with st.container(border=True):
        sub, intervalo, pais, top, meses = controles_filtros(df, "fi_ingresos")
    if sub.empty:
        st.warning("No hay transacciones para los filtros seleccionados.")
        return
    metricas_filtradas(sub, gbp, number)
    if intervalo[0] == meses[0] or intervalo[1] == meses[-1]:
        st.warning("Los meses de borde pueden estar incompletos; evita atribuirles un crecimiento real.")
    st.subheader("Evolución y comparativa")
    mensual = dibujar_evolucion(sub, plot_style, "fi_ingresos")
    with st.expander("Comparar dos meses del mercado seleccionado"):
        posibles = mensual["Mes"].tolist()
        if len(posibles) >= 2:
            a, b = st.columns(2)
            with a:
                mes_a = st.selectbox("Mes de referencia", posibles, index=0, format_func=etiqueta, key="fi_comparar_a")
            with b:
                mes_b = st.selectbox("Mes que quieres comparar", posibles, index=len(posibles)-1, format_func=etiqueta, key="fi_comparar_b")
            valores = mensual.set_index("Mes")["IngresoComercial"]
            base, actual = float(valores.loc[mes_a]), float(valores.loc[mes_b])
            st.metric("Ingreso de referencia", gbp(base))
            st.metric("Ingreso comparado", gbp(actual))
            if mes_a == mes_b:
                st.info("Elige dos meses distintos.")
            elif (mes_a in (meses[0], meses[-1]) or mes_b in (meses[0], meses[-1])):
                st.warning("Alguno de los meses corresponde a una cobertura parcial: variación no calculada.")
            elif base <= 0:
                st.warning("La variación porcentual no se calcula con base no positiva.")
            else:
                st.metric("Variación entre meses", f"{number((actual/base-1)*100, 2)} %")
        else:
            st.info("Selecciona un intervalo con al menos dos meses registrados.")
    st.subheader("Desglose de ingresos")
    rankings(sub, top, gbp, plot_style)
    with st.expander("Tabla y exportación"):
        tabla = mensual[["Mes", "IngresoComercial"]].rename(
            columns={"Mes": "Periodo", "IngresoComercial": "Ingresos netos (£)"}
        )
        st.dataframe(tabla, hide_index=True, use_container_width=True)
        st.download_button(
            "Descargar tabla (CSV)",
            data=tabla.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
            file_name="analisis_ingresos.csv", mime="text/csv",
            key="fi_export_ingresos",
        )
    st.caption(
        "Datos históricos, no actuales. Los días sin registros no son ceros. "
        "Los importes netos no representan beneficios ni caja."
    )
