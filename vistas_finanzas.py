"""Vistas ejecutivas de Finanzas. Análisis descriptivo sin alterar los modelos del TFM.

El resumen puede abrirse con los CSV públicos. El detalle temporal necesita
Online Retail.xlsx, disponible localmente o cargado por el usuario.
"""
from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analisis_comercial import limpiar, TODOS, PAISES, etiqueta

RAIZ = Path(__file__).resolve().parent


def _excel_local():
    return next(
        (p for p in (RAIZ / "Online Retail.xlsx", RAIZ / "data" / "Online Retail.xlsx")
         if p.is_file()),
        None,
    )


@st.cache_data(show_spinner=False)
def _cargar_excel_local(ruta, version):
    datos, auditoria = limpiar(pd.read_excel(ruta, engine="openpyxl"))
    return datos, auditoria


@st.cache_data(show_spinner=False)
def _cargar_excel_subido(contenido):
    datos, auditoria = limpiar(pd.read_excel(BytesIO(contenido), engine="openpyxl"))
    return datos, auditoria


def _datos_temporales(permitir_subida=False):
    ruta = _excel_local()
    archivo = None
    if ruta is None and permitir_subida:
        archivo = st.file_uploader(
            "Cargar Online Retail.xlsx para analizar ingresos por fecha",
            type=["xlsx"],
            key="finanzas_ingresos_excel",
        )
    if ruta is None and archivo is None:
        st.info(
            "La evolución temporal completa necesita Online Retail.xlsx. "
            "Las métricas consolidadas del resumen siguen disponibles sin ese archivo."
        )
        return None
    try:
        with st.spinner("Preparando el histórico comercial..."):
            if ruta is not None:
                return _cargar_excel_local(str(ruta), ruta.stat().st_mtime_ns)
            return _cargar_excel_subido(archivo.getvalue())
    except (OSError, ValueError, ImportError) as error:
        st.error(f"No se pudo cargar el histórico: {error}")
        return None


def mostrar_resumen_financiero(header, gbp, number, plot_style, get, conclusiones):
    header(
        "Resumen financiero",
        "Visión ejecutiva del ingreso comercial neto, su composición y concentración.",
    )
    paises = get("paises", ["Country", "Ingresos (£)"])
    productos = get("productos", ["Description", "Ingresos"])
    facturas = get("facturas", ["InvoiceNo", "Ingresos"])
    clientes = get("clientes", ["CustomerID", "IngresoComercial"])

    if paises is None or paises.empty:
        st.warning("No hay datos comerciales consolidados para elaborar el resumen.")
        return

    mercados = paises.copy()
    mercados["Ingresos (£)"] = pd.to_numeric(mercados["Ingresos (£)"], errors="coerce")
    mercados = mercados.dropna(subset=["Ingresos (£)"])
    if mercados.empty:
        st.warning("La columna de ingresos por país no contiene valores válidos.")
        return

    total = float(mercados["Ingresos (£)"].sum())
    principal = mercados.loc[mercados["Ingresos (£)"].idxmax()]
    cuota = float(principal["Ingresos (£)"]) / total * 100 if total > 0 else None
    n_facturas = facturas["InvoiceNo"].nunique() if facturas is not None else None
    n_clientes = clientes["CustomerID"].nunique() if clientes is not None else None

    a, b, c, d = st.columns(4)
    a.metric("Ingresos comerciales netos", gbp(total))
    b.metric("Documentos de factura", number(n_facturas) if n_facturas is not None else "—")
    c.metric("Clientes identificados", number(n_clientes) if n_clientes is not None else "—")
    d.metric(
        "Cuota del mercado principal",
        f"{number(cuota, 2)} %" if cuota is not None else "—",
        help=f"País: {principal['Country']}. Participación sobre ingresos comerciales netos.",
    )
    st.caption(
        "Datos históricos de comercio electrónico (2010–2011), en GBP. "
        "Los importes netos incluyen devoluciones; no son beneficios, márgenes ni caja. "
        "Los documentos incluyen cancelaciones. Los clientes sin ID no se cuentan."
    )

    st.subheader("Evolución mensual de ingresos netos")
    detalle = _datos_temporales(permitir_subida=False)
    if detalle is not None:
        df, _ = detalle
        mensual = df.groupby("Mes", as_index=False)["IngresoComercial"].sum()
        mensual["Fecha"] = pd.to_datetime(mensual["Mes"] + "-01")
        grafico = px.bar(
            mensual, x="Fecha", y="IngresoComercial",
            labels={"Fecha": "Mes", "IngresoComercial": "Ingresos netos (£)"},
            color_discrete_sequence=["#2868A1"],
        )
        grafico.update_xaxes(dtick="M1", tickformat="%m/%Y")
        st.plotly_chart(plot_style(grafico, 340), use_container_width=True)
        st.caption(
            "Primer y último mes con cobertura potencialmente parcial. "
            "Los meses sin registros no se convierten en ventas cero."
        )
    else:
        st.caption(
            "Puedes cargar el Excel original en «Análisis de ingresos» "
            "para consultar su evolución temporal. No se inventan series mensuales."
        )

    izquierda, derecha = st.columns(2)
    with izquierda:
        st.subheader("Mercados que aportan más ingresos")
        top = mercados.nlargest(10, "Ingresos (£)").sort_values("Ingresos (£)")
        grafico = px.bar(
            top, x="Ingresos (£)", y="Country", orientation="h",
            color_discrete_sequence=["#2868A1"],
            labels={"Country": "País"},
        )
        st.plotly_chart(plot_style(grafico, 420), use_container_width=True)
    with derecha:
        st.subheader("Productos con más ingresos")
        if productos is not None and not productos.empty:
            tabla = productos.copy()
            tabla["Ingresos"] = pd.to_numeric(tabla["Ingresos"], errors="coerce")
            tabla = tabla.dropna(subset=["Ingresos"])
            if not tabla.empty:
                top = tabla.nlargest(10, "Ingresos").sort_values("Ingresos")
                grafico = px.bar(
                    top, x="Ingresos", y="Description", orientation="h",
                    color_discrete_sequence=["#16857D"],
                    labels={"Ingresos": "Ingresos netos (£)", "Description": "Producto"},
                )
                grafico.update_yaxes(tickfont=dict(size=10))
                st.plotly_chart(plot_style(grafico, 420), use_container_width=True)
                st.caption("El ranking de productos excluye portes; el total general no.")
        else:
            st.info("No está disponible el ranking de productos.")

    st.subheader("Lectura ejecutiva para Finanzas")
    mensajes = conclusiones(paises, productos, facturas, clientes)
    if mensajes:
        for mensaje in mensajes:
            st.markdown(mensaje)
    st.caption(
        "Interpretación descriptiva. No se dispone de gastos, cobros efectivos "
        "ni de datos recientes para valorar rentabilidad o liquidez."
    )


def mostrar_analisis_ingresos(header, gbp, number, plot_style):
    header(
        "Análisis de ingresos",
        "Explora ingresos comerciales netos históricos por fechas y mercados, sin predicciones.",
    )
    detalle = _datos_temporales(permitir_subida=True)
    if detalle is None:
        return

    datos, auditoria = detalle
    meses = sorted(datos["Mes"].unique())
    if not meses:
        st.info("No hay periodos comerciales disponibles.")
        return

    a, b = st.columns([1.2, 1])
    with a:
        inicio, fin = st.select_slider(
            "Intervalo mensual",
            options=meses,
            value=(meses[0], meses[-1]),
            format_func=etiqueta,
            key="finanzas_intervalo",
        )
    with b:
        pais = st.selectbox(
            "Mercado",
            [PAISES] + sorted(datos["Country"].unique().tolist()),
            key="finanzas_pais_ingresos",
        )

    sub = datos.loc[datos["Mes"].between(inicio, fin)].copy()
    if pais != PAISES:
        sub = sub.loc[sub["Country"] == pais]
    if sub.empty:
        st.info("Sin transacciones registradas para estos filtros. No se imputan ceros.")
        return

    ingresos = float(sub["IngresoComercial"].sum())
    n_documentos = sub["InvoiceNo"].nunique()
    n_clientes = sub["CustomerID"].nunique()
    n_jornadas = sub["InvoiceDate"].dt.normalize().nunique()

    a, b, c, d = st.columns(4)
    a.metric("Ingresos netos del periodo", gbp(ingresos))
    b.metric("Documentos", number(n_documentos))
    c.metric("Clientes identificados", number(n_clientes))
    d.metric("Jornadas con registros", number(n_jornadas))
    st.caption(
        f"{number(auditoria[2])} líneas comerciales tras limpieza del fichero completo. "
        "Se incluyen devoluciones y cancelaciones. "
        "Los resultados no representan beneficios ni cobros efectivos."
    )
    if inicio == meses[0] or fin == meses[-1]:
        st.warning(
            "El primer y último mes del histórico pueden estar incompletos; "
            "no interpretes sus diferencias como crecimiento empresarial confirmado."
        )

    mensual = sub.groupby("Mes", as_index=False)["IngresoComercial"].sum()
    mensual["Fecha"] = pd.to_datetime(mensual["Mes"] + "-01")
    st.subheader("Evolución mensual")
    fig = px.bar(
        mensual, x="Fecha", y="IngresoComercial",
        labels={"Fecha": "Mes", "IngresoComercial": "Ingresos netos (£)"},
        color_discrete_sequence=["#2868A1"],
    )
    fig.update_xaxes(dtick="M1", tickformat="%m/%Y")
    st.plotly_chart(plot_style(fig, 360), use_container_width=True)

    st.subheader("Evolución por jornada registrada")
    diario = (
        sub.assign(Fecha=sub["InvoiceDate"].dt.normalize())
        .groupby("Fecha", as_index=False)["IngresoComercial"].sum()
    )
    fig = px.line(
        diario, x="Fecha", y="IngresoComercial",
        labels={"Fecha": "Fecha", "IngresoComercial": "Ingresos netos (£)"},
        color_discrete_sequence=["#16857D"],
    )
    st.plotly_chart(plot_style(fig, 350), use_container_width=True)
    st.caption(
        "Las jornadas sin registros no se presuponen de ingreso cero. "
        "Las curvas describen importes históricos; no son predicciones."
    )

    with st.expander("Detalle mensual y trazabilidad"):
        tabla = mensual[["Mes", "IngresoComercial"]].rename(
            columns={"Mes": "Periodo", "IngresoComercial": "Ingresos netos (£)"}
        )
        st.dataframe(tabla, hide_index=True, use_container_width=True)
        st.caption(
            "Fuente: Online Retail (UCI), reglas de limpieza del proyecto. "
            "Las transacciones pueden incluir importes negativos por devoluciones."
        )
