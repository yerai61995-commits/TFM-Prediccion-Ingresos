"""Financial Intelligence — demostración histórica del TFM de Data Science.

Datos: UCI Online Retail (2010–2011). Empresa ficticia; importes en GBP.
Prototipo v3: vistas históricas y generación de previsiones bajo demanda.
"""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Financial Intelligence | TFM",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).resolve().parent / "data"
FILES = {
    "prevision": "prevision_financiera_v2.csv",
    "seguimiento": "seguimiento_financiero_v2.csv",
    "modelos": "evaluacion_modelos_v2.csv",
    "alertas": "evaluacion_alertas_v2.csv",
    "periodos": "comparacion_periodos_v2.csv",
    "adaptativos": "comparacion_modelos_adaptativos_v2.csv",
    "paises": "finanzas_paises.csv",
    "productos": "finanzas_productos.csv",
    "facturas": "finanzas_facturas.csv",
    "clientes": "finanzas_clientes.csv",
}
NAV = ["Previsión financiera", "Seguimiento de ingresos", "Análisis comercial",
       "Alertas financieras", "Simulador económico", "Monitorización del modelo", "Generador de previsiones"]
NAV_FINANZAS = ["Inicio", "Resumen financiero", "Análisis de ingresos", "Análisis comercial",
                "Alertas financieras", "Simulador económico", "⚙️ Ajustes"]
NAV_TECNICA = ["Seguimiento de ingresos", "Previsión financiera",
               "Monitorización del modelo", "Generador de previsiones"]
RF = "Random Forest expansivo"
MEDIA = "Media de 7 jornadas"
C_NAVY = "#152A45"
C_BLUE = "#2868A1"
C_TEAL = "#16857D"
C_RED = "#D9624F"
C_GREY = "#67768A"

st.markdown("""
<style>
.stApp { background: #F5F7FB; color: #152A45; }
.block-container { padding-top: 1.45rem; max-width: 1450px; }
[data-testid="stSidebar"] { background: #13243B; }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p { color: #F7FAFF; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] { background: #FFFFFF; color: #152A45; border-radius: 12px; padding: 8px; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] * { color: #152A45; }
[data-testid="stButton"] button { min-height: 52px; font-size: 1.05rem; font-weight: 650; }
[data-testid="stRadio"] label, [data-testid="stSelectbox"] label { font-size: 1rem; }
[data-testid="stMetricValue"] { font-size: clamp(1.45rem, 3vw, 2.1rem); }
@media (max-width:640px) {.block-container {padding: 1rem;} .fin-heading {font-size: 1.55rem;} }
[data-testid="stMetric"] {
    background: #FFFFFF; border: 1px solid #E3E9F0;
    border-radius: 12px; padding: 18px 18px 14px;
    box-shadow: 0px 2px 10px rgba(18,44,72,.035);
}
[data-testid="stMetricLabel"] { color: #67768A; }
.fin-heading { font-size: 2.05rem; font-weight: 750; letter-spacing: -.035em; margin: .1rem 0 .2rem; }
.fin-subtitle { color: #66778A; font-size: .95rem; margin-bottom: 1.5rem; }
.fin-small { font-size: .76rem; color: #64748B; text-transform: uppercase; letter-spacing: .12em; font-weight: 700; }
hr { border-color: #E2E8F0; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_csv(filename: str, version: int):
    path = DATA_DIR / filename
    if not path.is_file():
        return None
    try:
        df = pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig")
    except (OSError, ValueError, UnicodeError) as exc:
        st.error(f"No se pudo leer {filename}: {exc}")
        return None
    for date_col in ("Fecha", "FechaPrevision", "UltimaFechaConocida"):
        if date_col in df.columns:
            df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    return df


def get(name: str, required=None):
    path = DATA_DIR / FILES[name]
    df = load_csv(FILES[name], path.stat().st_mtime_ns if path.is_file() else 0)
    if df is None:
        return None
    missing = sorted(set(required or []) - set(df.columns))
    if missing:
        st.error(f"En **{FILES[name]}** faltan las columnas: {', '.join(missing)}")
        return None
    return df


def gbp(value, decimals=2):
    if pd.isna(value):
        return "—"
    value = f"{float(value):,.{decimals}f}"
    return value.replace(",", "·").replace(".", ",").replace("·", ".") + " £"


def number(value, decimals=0):
    return f"{value:,.{decimals}f}".replace(",", "·").replace(".", ",").replace("·", ".")


def plot_style(fig, height=390):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(t=35, b=25, l=20, r=20),
        paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family="Arial, sans-serif", color=C_NAVY, size=12),
        legend=dict(orientation="h", y=1.08, x=0),
    )
    fig.update_xaxes(showgrid=False, linecolor="#DFE6EE")
    fig.update_yaxes(gridcolor="#EAF0F5", zerolinecolor="#BAC5D0")
    return fig


def conclusiones_financieras(df, periodo):
    """Interpretación descriptiva del subconjunto seleccionado; no predice nada nuevo."""
    diferencias = df["DesviacionCalculada"]
    jornadas = len(df)
    infraestimadas = int((diferencias > 0).sum())
    sobreestimadas = int((diferencias < 0).sum())
    pct_infra = infraestimadas / jornadas * 100
    etiqueta_jornadas = "jornada" if jornadas == 1 else "jornadas"
    etiqueta_infra = "jornada" if infraestimadas == 1 else "jornadas"
    mae_periodo = diferencias.abs().mean()
    sesgo_medio = diferencias.mean()

    if sesgo_medio > 0:
        tendencia = "**infraestimar** los ingresos en las jornadas seleccionadas"
        implicacion = (
            "Para Finanzas, conviene vigilar especialmente los picos de ingresos "
            "que el modelo podría no anticipar."
        )
    elif sesgo_medio < 0:
        tendencia = "**sobreestimar** los ingresos en las jornadas seleccionadas"
        implicacion = (
            "Para Finanzas, conviene evitar compromisos basados únicamente "
            "en un pronóstico que puede resultar optimista."
        )
    else:
        tendencia = "no presentar sesgo medio neto en las jornadas seleccionadas"
        implicacion = (
            "Un sesgo medio nulo no descarta errores importantes en jornadas individuales."
        )

    posicion_maxima = diferencias.abs().idxmax()
    fecha_maxima = df.loc[posicion_maxima, "Fecha"].strftime("%d/%m/%Y")
    error_maximo = diferencias.abs().max()
    pct_texto = f"{pct_infra:.1f}".replace(".", ",")

    descripcion = (
        f"Durante **{jornadas} {etiqueta_jornadas}** del periodo **{periodo}**, "
        f"los ingresos reales superaron la previsión en "
        f"**{infraestimadas} {etiqueta_infra} ({pct_texto} %)** y fueron inferiores "
        f"en **{sobreestimadas}**. "
        f"El error absoluto medio (MAE) fue **{gbp(mae_periodo)}** y el "
        f"sesgo medio (ingreso real menos previsto) fue **{gbp(sesgo_medio)}**. "
        f"En conjunto, el modelo tendió a {tendencia}.\n\n"
        f"La mayor desviación absoluta observada fue **{gbp(error_maximo)}** "
        f"el **{fecha_maxima}**. {implicacion}"
    )
    advertencia = (
        "La interpretación cambia con las fechas filtradas y es descriptiva: "
        "no garantiza aciertos futuros ni implica causalidad."
    )
    if jornadas < 7:
        advertencia += " **Atención:** hay menos de siete jornadas; es una muestra muy pequeña."
    return descripcion, advertencia


def conclusiones_comerciales(paises, productos, facturas, clientes):
    """Conclusiones descriptivas obtenidas de los CSV, sin alterar cálculos ni modelos."""
    mensajes = []
    total = float("nan")
    if paises is not None and not paises.empty:
        mercado = paises.copy()
        mercado["Ingresos (£)"] = pd.to_numeric(mercado["Ingresos (£)"], errors="coerce")
        mercado = mercado.dropna(subset=["Ingresos (£)"])
        if not mercado.empty:
            total = float(mercado["Ingresos (£)"].sum())
            if total > 0:
                principal = mercado.loc[mercado["Ingresos (£)"].idxmax()]
                porcentaje = float(principal["Ingresos (£)"]) / total * 100
                mensajes.append(
                    f"**Mercados.** **{principal['Country']}** aporta "
                    f"**{number(porcentaje, 2)} %** de los ingresos comerciales netos "
                    f"(**{gbp(principal['Ingresos (£)'])}**). Esta concentración "
                    "merece seguimiento por la exposición a un solo mercado; "
                    "no demuestra por sí sola una relación causal ni permite estimar el riesgo futuro."
                )

    if productos is not None and not productos.empty:
        ranking = productos.copy()
        ranking["Ingresos"] = pd.to_numeric(ranking["Ingresos"], errors="coerce")
        ranking = ranking.dropna(subset=["Ingresos"])
        if not ranking.empty:
            lider = ranking.loc[ranking["Ingresos"].idxmax()]
            cuota = (
                f" (**{number(100 * lider['Ingresos'] / total, 2)} %** del total comercial)"
                if pd.notna(total) and total > 0 else ""
            )
            mensajes.append(
                f"**Productos.** En el ranking disponible de artículos físicos, "
                f"**{lider['Description']}** lidera los ingresos con "
                f"**{gbp(lider['Ingresos'])}**{cuota}. "
                "El ranking describe facturación neta, no rentabilidad: "
                "no disponemos de costes ni márgenes por artículo."
            )

    if clientes is not None and not clientes.empty:
        identificados = clientes.copy()
        identificados["IngresoComercial"] = pd.to_numeric(
            identificados["IngresoComercial"], errors="coerce"
        )
        identificados = identificados.dropna(subset=["IngresoComercial"])
        ingreso_identificado = float(identificados["IngresoComercial"].sum())
        if not identificados.empty and ingreso_identificado > 0:
            mayor = identificados.loc[identificados["IngresoComercial"].idxmax()]
            id_cliente = str(mayor["CustomerID"])
            try:
                id_cliente = str(int(float(mayor["CustomerID"])))
            except (ValueError, TypeError):
                pass
            cuota_cliente = float(mayor["IngresoComercial"]) / ingreso_identificado * 100
            cobertura = (
                f" Los clientes identificados representan el **{number(100 * ingreso_identificado / total, 2)} %** "
                "de los ingresos comerciales netos."
                if pd.notna(total) and total > 0 else ""
            )
            mensajes.append(
                f"**Clientes.** El cliente **{id_cliente}** concentra "
                f"**{number(cuota_cliente, 2)} %** del ingreso atribuible a clientes "
                f"identificados (**{gbp(mayor['IngresoComercial'])}**)."
                f"{cobertura} Parte de los registros no tiene CustomerID, "
                "por lo que esta comparación no representa a toda la clientela."
            )

    if facturas is not None and not facturas.empty:
        importes = pd.to_numeric(facturas["Ingresos"], errors="coerce").dropna()
        if not importes.empty:
            porcentaje_negativos = (importes < 0).mean() * 100
            mensajes.append(
                f"**Documentos de factura.** Hay **{number(len(importes))}** documentos "
                f"con una mediana de ingreso neto de **{gbp(importes.median())}**; "
                f"el **{number(porcentaje_negativos, 1)} %** presenta un importe neto negativo. "
                "El análisis incluye documentos de cancelación y ajustes, "
                "por lo que no debe interpretarse como el importe habitual de un pedido positivo."
            )
    return mensajes


def header(title, subtitle):
    st.markdown(f'<div class="fin-heading">{title}</div><div class="fin-subtitle">{subtitle}</div>', unsafe_allow_html=True)


def missing_hint(name):
    st.info(f"Falta **data/{FILES[name]}**. Comprueba que esté copiado en **data/**.")



def seguimiento():
    required = ["Fecha", "Periodo", "Ingreso real", RF, MEDIA,
                "Umbral adaptativo", "Umbral fijo simulado"]
    df = get("seguimiento", required)
    if df is None or df.empty:
        missing_hint("seguimiento")
        return pd.DataFrame()
    df = df.copy().rename(columns={"Ingreso real": "IngresoReal", RF: "IngresoPrevisto"})
    numeric = ["IngresoReal", "IngresoPrevisto", MEDIA, "Umbral adaptativo", "Umbral fijo simulado"]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    clean = df.dropna(subset=["Fecha", "Periodo", *numeric]).sort_values("Fecha").reset_index(drop=True)
    if len(clean) != len(df):
        st.warning(f"Se excluyen {len(df)-len(clean)} filas incompletas del seguimiento.")
    if clean["Fecha"].duplicated().any():
        st.error("Hay fechas duplicadas en seguimiento. Revisa la exportación.")
        return pd.DataFrame()
    clean["DesviacionCalculada"] = clean["IngresoReal"] - clean["IngresoPrevisto"]
    return clean


def seleccionar_periodo(df, key):
    options = {"Validación": "Validacion", "TEST retrospectivo": "Test retrospectivo"}
    options = {k: v for k,v in options.items() if v in df["Periodo"].unique()}
    if not options:
        st.warning("No se encontraron periodos reconocidos.")
        return pd.DataFrame()
    selected = st.selectbox("Periodo de evaluación", list(options), index=len(options)-1, key=key)
    return df.loc[df["Periodo"] == options[selected]].copy()


def calcular_alertas(df, modelo, umbral):
    reales = df["IngresoReal"] < umbral
    alertas = df[modelo] < umbral
    vp = int((reales & alertas).sum())
    fp = int((~reales & alertas).sum())
    fn = int((reales & ~alertas).sum())
    vn = int((~reales & ~alertas).sum())
    return {"vp": vp, "fp": fp, "fn": fn, "vn": vn,
            "precision": 100*vp/(vp+fp) if vp+fp else None,
            "sensibilidad": 100*vp/(vp+fn) if vp+fn else None,
            "f1": 2*vp/(2*vp+fp+fn) if 2*vp+fp+fn else None}


def pct(value):
    return "—" if value is None or pd.isna(value) else number(value, 2) + " %"


def elegir_umbral(df, key):
    mode = st.radio("Tipo de alerta", ["Adaptativa (histórico reciente)", "Objetivo financiero simulado"], key=key+"_mode")
    if mode.startswith("Adaptativa"):
        st.caption("Percentil 25 de las 30 jornadas anteriores a cada fecha. No es un objetivo de presupuesto ni un umbral de liquidez.")
        return df["Umbral adaptativo"]
    target = st.number_input("Objetivo mínimo por jornada (£)", min_value=0.0, value=30000.0, step=1000.0, key=key+"_target")
    st.caption("Objetivo hipotético editable; no disponemos de los objetivos reales de la empresa.")
    return pd.Series(target, index=df.index)


def grafico_seguimiento(df, umbral=None):
    fig = go.Figure()
    for col, label, color in [("IngresoReal", "Ingresos reales", C_BLUE), ("IngresoPrevisto", "RF expansivo", C_TEAL)]:
        fig.add_trace(go.Scatter(x=df["Fecha"], y=df[col], name=label, mode="lines+markers", line=dict(color=color,width=2.5)))
    if umbral is not None:
        fig.add_trace(go.Scatter(x=df["Fecha"], y=umbral, name="Umbral seleccionado", line=dict(color="#C28A26",dash="dash")))
    fig.update_layout(yaxis_title="Ingresos comerciales (£)")
    st.plotly_chart(plot_style(fig,440), use_container_width=True)


def prevision_actual():
    cols = ["FechaPrevision", "UltimaFechaConocida", "Modelo", "IngresoPrevisto", "Media7", "UmbralAdaptativo", "MAE_TestHistorico", "RMSE_TestHistorico", "WAPE_TestHistorico"]
    pred = get("prevision", cols)
    if pred is None or pred.empty:
        missing_hint("prevision")
        return None
    return pred.iloc[0]

st.session_state.setdefault("fi_grafico_preferido", "Columnas")
st.session_state.setdefault("fi_top_preferido", 10)

with st.sidebar:
    st.markdown("### 📈 Financial Intelligence")
    st.caption("Finanzas y Control de Gestión · v4.2 (en pruebas)")
    st.divider()
    st.caption("GESTIÓN FINANCIERA")
    st.session_state.setdefault("fi_navegacion_facil_v42", "Inicio")
    page = st.radio("¿A dónde quieres ir?", NAV_FINANZAS,
                    key="fi_navegacion_facil_v42")
    st.divider()
    st.caption("**Fuentes de datos**")
    available = [fname for fname in FILES.values() if (DATA_DIR / fname).is_file()]
    st.progress(len(available) / len(FILES))
    st.caption(f"{len(available)} de {len(FILES)} archivos de análisis disponibles")
    if len(available) < len(FILES):
        missing = [f for f in FILES.values() if f not in available]
        with st.expander("Ver archivos pendientes"):
            for fname in missing:
                st.caption(f"• {fname}")
    st.divider()
    st.caption("Histórico 2010–2011 · GBP (£) · Empresa ficticia")
    st.caption("Prototipo exploratorio; no está conectado a datos de ventas actuales.")


if page == "Inicio":
    from inicio_facil import mostrar_inicio_facil
    mostrar_inicio_facil(get, gbp, number)


if page == "⚙️ Ajustes":
    header("Ajustes", "Preferencias de visualización y herramientas de predicción del TFM.")
    st.caption("Estas preferencias cambian únicamente cómo se muestran los gráficos y rankings.")
    izquierda, derecha = st.columns(2)

    def _guardar_grafico():
        st.session_state["fi_grafico_preferido"] = st.session_state["fi_grafico_widget"]

    def _guardar_top():
        st.session_state["fi_top_preferido"] = st.session_state["fi_top_widget"]

    with izquierda:
        preferencia = st.session_state.get("fi_grafico_preferido", "Columnas")
        st.selectbox("Gráfico de ingresos predeterminado", ["Columnas", "Línea"],
                     index=0 if preferencia == "Columnas" else 1,
                     key="fi_grafico_widget", on_change=_guardar_grafico)
    with derecha:
        preferencia_top = st.session_state.get("fi_top_preferido", 10)
        st.selectbox("Cantidad predeterminada en rankings", [5, 10, 15, 20],
                     index=[5, 10, 15, 20].index(preferencia_top)
                     if preferencia_top in (5, 10, 15, 20) else 1,
                     key="fi_top_widget", on_change=_guardar_top)

    st.divider()
    st.subheader("Previsiones y diagnóstico del modelo")
    st.caption("Accede a las herramientas originales sin alterar sus métricas académicas.")
    page = st.selectbox("Selecciona la herramienta", NAV_TECNICA,
                        key="fi_herramienta_v41")
    st.divider()


if page == "Resumen financiero":
    from vistas_finanzas import mostrar_resumen_financiero
    mostrar_resumen_financiero(header, gbp, number, plot_style, get, conclusiones_comerciales)


elif page == "Análisis de ingresos":
    from vistas_finanzas import mostrar_analisis_ingresos
    mostrar_analisis_ingresos(header, gbp, number, plot_style, get)


elif page == "Previsión financiera":
    header("Previsión financiera", "Pronóstico de la siguiente jornada operativa y evaluación histórica.")
    row = prevision_actual()
    if row is not None:
        day_label = row["FechaPrevision"].strftime("%d/%m/%Y") if pd.notna(row["FechaPrevision"]) else "Fecha no disponible"
        a,b,c,d = st.columns(4)
        a.metric(f"Ingreso estimado · {day_label}", gbp(row["IngresoPrevisto"]))
        b.metric("MAE · TEST retrospectivo", gbp(row["MAE_TestHistorico"]))
        c.metric("RMSE · TEST retrospectivo", gbp(row["RMSE_TestHistorico"]))
        d.metric("WAPE · TEST retrospectivo", pct(row["WAPE_TestHistorico"]))
        last = row["UltimaFechaConocida"]
        st.caption(f"Modelo: {row['Modelo']} · Histórico hasta {last:%d/%m/%Y} · Simulación retrospectiva. La última jornada se excluyó por posible registro incompleto.")
        c1,c2 = st.columns([1.2,1])
        with c1:
            st.subheader("Comparación de estimaciones")
            forecasts = pd.DataFrame({"Método":[RF,MEDIA],"Ingresos (£)":[row["IngresoPrevisto"],row["Media7"]]})
            fig = px.bar(forecasts,x="Método",y="Ingresos (£)",text="Ingresos (£)",color="Método",color_discrete_map={RF:C_BLUE,MEDIA:C_TEAL})
            fig.update_traces(texttemplate="%{text:,.0f} £",textposition="outside",cliponaxis=False)
            fig.update_layout(showlegend=False)
            st.plotly_chart(plot_style(fig,350),use_container_width=True)
            st.caption("Ambas estimaciones proceden del CSV de previsión, no de cifras fijas en la interfaz.")
        with c2:
            st.subheader("Lectura para Finanzas")
            gap = row["IngresoPrevisto"] - row["UmbralAdaptativo"]
            st.metric("Umbral adaptativo",gbp(row["UmbralAdaptativo"]))
            st.metric("Desviación prevista respecto al umbral",gbp(gap))
            if gap < 0:
                st.warning("Alerta adaptativa: revisar la previsión y las causas comerciales de una posible caída.")
            else:
                st.success("Sin alerta adaptativa. Mantener seguimiento; no garantiza los ingresos reales.")
            st.markdown("**Objetivo:** anticipar ingresos para revisar la planificación financiera. Los ingresos no equivalen a beneficio, margen ni caja.")
        st.divider()
        st.subheader("Fiabilidad histórica")
        hist = seguimiento()
        if not hist.empty:
            test = hist[hist["Periodo"] == "Test retrospectivo"]
            if not test.empty:
                dif = test["DesviacionCalculada"]
                m = calcular_alertas(test,"IngresoPrevisto",test["Umbral adaptativo"])
                a,b,c,d = st.columns(4)
                a.metric("Jornadas evaluadas",number(len(test)))
                b.metric("Infraestimaciones",pct((dif>0).mean()*100))
                c.metric("Sesgo medio",gbp(dif.mean()))
                d.metric("Sensibilidad adaptativa",pct(m["sensibilidad"]))
                st.caption(f"Detectadas {m['vp']} de {m['vp']+m['fn']} jornadas de ingresos bajos. Muestra reducida.")
        st.info("Evaluación retrospectiva exploratoria: TEST se consultó durante el desarrollo. Se requiere validación con datos nuevos antes de una implantación real.")

elif page == "Seguimiento de ingresos":
    header("Seguimiento de ingresos", "Compara ingresos reales y previstos, identifica desviaciones y periodos difíciles.")
    historico = seguimiento()
    sources = {}
    if not historico.empty:
        for label, periodo in [("Validación", "Validacion"), ("TEST retrospectivo", "Test retrospectivo")]:
            subset = historico.loc[historico["Periodo"] == periodo].copy()
            if not subset.empty:
                sources[label] = subset
    if not sources:
        st.warning("Para ver este panel, incorpora seguimiento_financiero_v2.csv a data/.")
    else:
        selection = st.selectbox("Periodo de evaluación", list(sources), index=len(sources)-1)
        df = sources[selection].sort_values("Fecha").copy()
        df["IngresoReal"] = pd.to_numeric(df["IngresoReal"], errors="coerce")
        df["IngresoPrevisto"] = pd.to_numeric(df["IngresoPrevisto"], errors="coerce")
        df = df.dropna(subset=["Fecha", "IngresoReal", "IngresoPrevisto"])
        if df.empty:
            st.warning("No hay observaciones válidas en el periodo seleccionado.")
        else:
            min_day, max_day = df["Fecha"].min().date(), df["Fecha"].max().date()
            date_range = st.date_input("Filtrar fechas", (min_day, max_day), min_value=min_day, max_value=max_day)
            if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
                df = df.loc[df["Fecha"].dt.date.between(date_range[0], date_range[1])].copy()
            if df.empty:
                st.info("No hay jornadas para el filtro seleccionado.")
            else:
                df["DesviacionCalculada"] = df["IngresoReal"] - df["IngresoPrevisto"]
                a, b, c, d = st.columns(4)
                a.metric("Jornadas", number(len(df)))
                b.metric("MAE del periodo", gbp(df["DesviacionCalculada"].abs().mean()))
                c.metric("Sesgo medio", gbp(df["DesviacionCalculada"].mean()))
                d.metric("Jornadas infraestimadas", f"{(df['DesviacionCalculada'] > 0).mean()*100:.1f} %".replace(".", ","))

                # Conclusiones recalculadas exclusivamente con el periodo y las fechas filtradas.
                st.subheader("Lectura automática para Finanzas")
                lectura, advertencia = conclusiones_financieras(df, selection)
                st.markdown(lectura)
                st.caption(advertencia)

                st.subheader("Ingresos reales frente a previstos")
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=df["Fecha"], y=df["IngresoReal"], name="Ingresos reales", mode="lines+markers", line=dict(color=C_BLUE, width=2.6), marker=dict(size=5)))
                fig.add_trace(go.Scatter(x=df["Fecha"], y=df["IngresoPrevisto"], name="Ingresos previstos", mode="lines+markers", line=dict(color=C_TEAL, width=2.5), marker=dict(size=5)))
                fig.add_trace(go.Scatter(x=df["Fecha"], y=df["Umbral adaptativo"], name="Umbral adaptativo", line=dict(color="#C28A26", dash="dash")))
                fig.update_layout(yaxis_title="Ingresos comerciales (£)")
                st.plotly_chart(plot_style(fig, 440), use_container_width=True)
                st.subheader("Desviación por jornada")
                bar_color = [C_RED if x > 0 else C_BLUE for x in df["DesviacionCalculada"]]
                fig = go.Figure(go.Bar(x=df["Fecha"], y=df["DesviacionCalculada"], marker_color=bar_color, name="Desviación"))
                fig.add_hline(y=0, line_color="#8CA0B4", line_width=1)
                fig.update_layout(yaxis_title="Ingreso real − previsto (£)")
                st.plotly_chart(plot_style(fig, 360), use_container_width=True)
                st.caption("Coral: ingresos superiores a la previsión (infraestimación). Azul: ingresos inferiores (sobreestimación). El filtro modifica las métricas mostradas.")
                with st.expander("Consultar datos de las jornadas"):
                    # Mostrar fechas y columnas financieras con etiquetas claras.
                    # Los datos originales siguen intactos para filtrar y descargar.
                    st.dataframe(
                        df[["Fecha", "IngresoReal", "IngresoPrevisto", "Umbral adaptativo", "DesviacionCalculada", "ResultadoAlerta"]],
                        column_config={
                            "Fecha": st.column_config.DatetimeColumn("Fecha", format="DD/MM/YYYY"),
                            "IngresoReal": st.column_config.NumberColumn("Ingreso real (£)", format="%.2f"),
                            "IngresoPrevisto": st.column_config.NumberColumn("Ingreso previsto (£)", format="%.2f"),
                            "DesviacionCalculada": st.column_config.NumberColumn("Desviación (£)", format="%.2f"),
                        },
                        width="stretch",
                        hide_index=True,
                    )
                    st.download_button("Descargar periodo filtrado", data=df.to_csv(index=False).encode("utf-8-sig"), file_name="seguimiento_filtrado.csv", mime="text/csv")
    st.caption("No se mezclan validación y TEST en una misma métrica. Modelo expansivo: se reentrena con las jornadas anteriores a cada predicción. Resultados históricos, no en directo.")

elif page == "Análisis comercial":
    vista_comercial = st.radio("Vista comercial", ["Por mes y país", "Acumulada original"], horizontal=True, key="vista_comercial_v31")
    if vista_comercial == "Por mes y país":
        from analisis_comercial import mostrar_analisis_comercial
        mostrar_analisis_comercial(header, gbp, number, plot_style)
    else:
        header("Análisis comercial", "¿De dónde proceden los ingresos? Mercados, artículos, clientes y documentos.")
        paises = get("paises", ["Country", "Ingresos (£)", "Porcentaje (%)"])
        productos = get("productos", ["Description", "Ingresos"])
        facturas = get("facturas", ["InvoiceNo", "Ingresos"])
        clientes = get("clientes", ["CustomerID", "IngresoComercial"])
        a, b, c = st.columns(3)
        total_income = float(paises["Ingresos (£)"].sum()) if paises is not None else float("nan")
        a.metric("Ingresos comerciales netos", gbp(total_income))
        b.metric("Documentos de factura", number(len(facturas)) if facturas is not None else "—")
        c.metric("Clientes identificados", number(len(clientes)) if clientes is not None else "—")
        st.caption("Ingresos netos tras devoluciones y ajustes permitidos. No equivalen a beneficios ni a cobros efectivos. El recuento de facturas incluye documentos de cancelación.")

        # Conclusiones basadas exclusivamente en los CSV comerciales disponibles.
        # Este bloque no modifica datos, métricas ni gráficos existentes.
        lecturas_comerciales = conclusiones_comerciales(paises, productos, facturas, clientes)
        if lecturas_comerciales:
            st.subheader("Lectura automática para Finanzas")
            for lectura_comercial in lecturas_comerciales:
                st.markdown(lectura_comercial)
            st.caption(
                "Interpretación descriptiva de datos históricos de 2010–2011. "
                "No equivale a márgenes, beneficios ni previsiones futuras."
            )

        col1, col2 = st.columns([1.1, 1])
        with col1:
            st.subheader("Mercados con mayores ingresos")
            if paises is not None and not paises.empty:
                top = paises.nlargest(10, "Ingresos (£)").sort_values("Ingresos (£)")
                fig = px.bar(top, x="Ingresos (£)", y="Country", orientation="h", text="Porcentaje (%)", color_discrete_sequence=[C_BLUE])
                fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside", cliponaxis=False)
                st.plotly_chart(plot_style(fig, 430), use_container_width=True)
                uk = paises.loc[paises["Country"] == "United Kingdom", "Porcentaje (%)"]
                if not uk.empty:
                    st.caption(f"Reino Unido concentra el {number(float(uk.iloc[0]), 2)} % del ingreso comercial.")
            else:
                missing_hint("paises")
        with col2:
            st.subheader("Productos con más ingresos")
            if productos is not None and not productos.empty:
                top = productos.nlargest(10, "Ingresos").sort_values("Ingresos")
                fig = px.bar(top, x="Ingresos", y="Description", orientation="h", color_discrete_sequence=[C_TEAL])
                fig.update_layout(yaxis_title="", xaxis_title="Ingresos comerciales (£)")
                fig.update_xaxes(range=[0, float(top["Ingresos"].max()) * 1.12], autorange=False)
                fig.update_yaxes(tickfont=dict(size=10), autorange=True, type="category")
                st.plotly_chart(plot_style(fig, 430), use_container_width=True)
                st.caption("Top 10 de productos físicos según el análisis del TFM; se excluyeron conceptos de portes únicamente del ranking.")
            else:
                missing_hint("productos")

        col3, col4 = st.columns([1, 1])
        with col3:
            st.subheader("Clientes identificados con más ingresos")
            if clientes is not None and not clientes.empty:
                top = clientes.nlargest(12, "IngresoComercial").copy().sort_values("IngresoComercial")
                top["Cliente"] = top["CustomerID"].astype("Int64").astype(str)
                fig = px.bar(top, x="IngresoComercial", y="Cliente", orientation="h", color_discrete_sequence=[C_BLUE])
                fig.update_layout(xaxis_title="Ingresos comerciales (£)", yaxis_title="ID de cliente")
                st.plotly_chart(plot_style(fig, 390), use_container_width=True)
                st.caption("Solo clientes con identificador disponible. Parte del ingreso no tiene CustomerID; no se atribuye a estos clientes.")
            else:
                missing_hint("clientes")
        with col4:
            st.subheader("Distribución de ingresos por documento")
            if facturas is not None and not facturas.empty:
                inv = pd.to_numeric(facturas["Ingresos"], errors="coerce").dropna()
                # Percentil de visualización para que importes excepcionales no oculten la distribución.
                low, high = inv.quantile([0.02, 0.98])
                chart_values = inv[(inv >= low) & (inv <= high)]
                fig = px.histogram(x=chart_values, nbins=40, color_discrete_sequence=[C_TEAL])
                fig.update_layout(xaxis_title="Ingresos netos por documento (£)", yaxis_title="Número de documentos")
                st.plotly_chart(plot_style(fig, 390), use_container_width=True)
                st.caption("Se visualiza el intervalo entre percentiles 2 y 98 para facilitar la lectura; las cifras globales no excluyen esos extremos.")
            else:
                missing_hint("facturas")

elif page == "Alertas financieras":
    header("Alertas financieras", "Detecta posibles ingresos bajos y distingue objetivos de comportamiento histórico.")
    hist = seguimiento()
    if not hist.empty:
        df = seleccionar_periodo(hist,"alertas_periodo")
        if not df.empty:
            threshold = elegir_umbral(df,"alertas")
            m = calcular_alertas(df,"IngresoPrevisto",threshold)
            a,b,c,d = st.columns(4)
            a.metric("Alertas correctas",number(m["vp"]))
            b.metric("Falsas alarmas",number(m["fp"]))
            c.metric("Riesgos no detectados",number(m["fn"]))
            d.metric("Jornadas normales",number(m["vn"]))
            a,b,c = st.columns(3)
            a.metric("Precisión",pct(m["precision"]))
            b.metric("Sensibilidad",pct(m["sensibilidad"]))
            c.metric("F1", "—" if m["f1"] is None else number(m["f1"],2))
            grafico_seguimiento(df,threshold)
            st.markdown(f"**Lectura para Finanzas:** se detectaron {m['vp']} de {m['vp']+m['fn']} jornadas de ingresos bajos, con {m['fp']} falsas alarmas. Una alerta requiere revisar las causas y la planificación, no recortar gastos automáticamente.")
            tabla = df[["Fecha","IngresoReal","IngresoPrevisto"]].copy()
            tabla["Umbral (£)"] = threshold
            real = tabla["IngresoReal"] < threshold
            alerta = tabla["IngresoPrevisto"] < threshold
            tabla["Resultado"] = "Jornada normal"
            tabla.loc[real & alerta,"Resultado"] = "Alerta correcta"
            tabla.loc[~real & alerta,"Resultado"] = "Falsa alarma"
            tabla.loc[real & ~alerta,"Resultado"] = "Riesgo no detectado"
            st.dataframe(tabla,hide_index=True,use_container_width=True)
            st.caption("Un indicador indefinido aparece como —. Las métricas se recalculan con el periodo y umbral elegidos. No equivalen a probabilidades futuras.")
    st.divider()
    st.subheader("Alerta de la jornada prevista")
    row = prevision_actual()
    if row is not None:
        goal = st.number_input("Objetivo financiero de la jornada prevista (£)", min_value=0.0, value=30000.0, step=1000.0, key="goal_next")
        a,b,c = st.columns(3)
        a.metric("Previsión",gbp(row["IngresoPrevisto"]))
        b.metric("Objetivo simulado",gbp(goal))
        c.metric("Umbral adaptativo",gbp(row["UmbralAdaptativo"]))
        for name, limit in [("Objetivo financiero",goal),("Umbral adaptativo",row["UmbralAdaptativo"])]:
            gap = row["IngresoPrevisto"] - limit
            msg = f"{name}: desviación prevista {gbp(gap)}."
            if gap < 0:
                st.warning(msg + " Revisar la planificación.")
            else:
                st.success(msg + " Sin alerta por este criterio.")
        st.caption("Simulación del 09/12/2011, sin resultado completo confirmado.")

elif page == "Simulador económico":
    header("Simulador económico", "Compara el coste hipotético de las alertas incorrectas y los riesgos no detectados.")
    hist = seguimiento()
    if not hist.empty:
        df = seleccionar_periodo(hist,"sim_periodo")
        if not df.empty:
            threshold = elegir_umbral(df,"sim")
            a,b = st.columns(2)
            with a:
                cost_fp = st.number_input("Coste de una falsa alarma (£)",min_value=0.0,value=200.0,step=50.0)
            with b:
                cost_fn = st.number_input("Coste de un riesgo no detectado (£)",min_value=0.0,value=1000.0,step=100.0)
            records = []
            for name,col in [(MEDIA,MEDIA),(RF,"IngresoPrevisto")]:
                m = calcular_alertas(df,col,threshold)
                records.append({"Modelo":name,"Falsas alarmas":m["fp"],"Riesgos no detectados":m["fn"],"Coste simulado (£)":m["fp"]*cost_fp+m["fn"]*cost_fn})
            result = pd.DataFrame(records)
            base, rf = result["Coste simulado (£)"].tolist()
            a,b,c = st.columns(3)
            a.metric("Media de 7 jornadas",gbp(base))
            b.metric("RF expansivo",gbp(rf))
            c.metric("Reducción de coste simulada",gbp(base-rf),pct(100*(base-rf)/base) if base else None)
            fig = px.bar(result,x="Modelo",y="Coste simulado (£)",color="Modelo",color_discrete_map={MEDIA:C_GREY,RF:C_TEAL})
            fig.update_layout(showlegend=False)
            st.plotly_chart(plot_style(fig,350),use_container_width=True)
            st.dataframe(result,hide_index=True,use_container_width=True)
            st.markdown("**Decisión empresarial:** comparar el coste potencial de las revisiones innecesarias con el de los riesgos no detectados antes de implantar una política de alertas.")
            st.warning("Los importes son supuestos editables. No representan pérdidas o ahorros reales demostrados ni un análisis de rentabilidad.")

elif page == "Monitorización del modelo":
    header("Monitorización del modelo", "Revisa el error, el sesgo y los cambios en el comportamiento comercial.")
    hist = seguimiento()
    if not hist.empty:
        df = seleccionar_periodo(hist,"monitor_periodo")
        if not df.empty:
            err = df["DesviacionCalculada"]
            denom = df["IngresoReal"].abs().sum()
            a,b,c,d = st.columns(4)
            a.metric("MAE",gbp(err.abs().mean()))
            b.metric("RMSE",gbp((err.pow(2).mean())**0.5))
            c.metric("WAPE",pct(100*err.abs().sum()/denom if denom else None))
            d.metric("Sesgo medio",gbp(err.mean()))
            window = st.slider("Ventana de seguimiento (jornadas)",min_value=2,max_value=min(30,len(df)),value=min(7,len(df)),key="monitor_window") if len(df)>1 else 1
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=df["Fecha"],y=err.abs().rolling(window).mean(),name="MAE móvil",line=dict(color=C_BLUE)))
            fig.add_trace(go.Scatter(x=df["Fecha"],y=err.rolling(window).mean(),name="Sesgo móvil (real − previsto)",line=dict(color=C_TEAL)))
            fig.add_hline(y=0,line_color=C_GREY)
            fig.update_layout(yaxis_title="Error (£)")
            st.plotly_chart(plot_style(fig),use_container_width=True)
            st.caption("Las primeras jornadas no se muestran hasta completar la ventana. Sesgo positivo significa infraestimación.")
            tolerance = st.number_input("Tolerancia de WAPE del periodo (%), simulada",min_value=0.0,value=25.0,step=1.0)
            wape = 100*err.abs().sum()/denom if denom else None
            if wape is not None and wape > tolerance:
                st.warning("La desviación supera la tolerancia indicada: revisar calidad de datos, cambios de comportamiento y modelo.")
            elif wape is not None:
                st.info("WAPE dentro de la tolerancia simulada. No implica que el modelo esté validado para producción.")
    st.subheader("Cambio de distribución de ingresos")
    p = get("periodos",["Periodo","Ingreso medio (£)","Percentil 25 (£)","Mediana (£)"])
    if p is not None and not p.empty:
        fig = px.bar(p,x="Periodo",y="Ingreso medio (£)",color_discrete_sequence=[C_BLUE])
        st.plotly_chart(plot_style(fig,340),use_container_width=True)
        st.dataframe(p.round(2),hide_index=True,use_container_width=True)
        st.caption("El cambio de distribución es observable, pero no demuestra causalidad ni estacionalidad anual con este histórico limitado.")
    st.subheader("Comparación de modelos")
    models = get("modelos",["Periodo","Modelo","MAE (£)","RMSE (£)","WAPE (%)","Sesgo medio (£)"])
    if models is not None and not models.empty:
        fig = px.bar(models,x="Periodo",y="MAE (£)",color="Modelo",barmode="group")
        st.plotly_chart(plot_style(fig,360),use_container_width=True)
        st.dataframe(models[["Periodo","Modelo","MAE (£)","RMSE (£)","WAPE (%)","Sesgo medio (£)"]].round(2),hide_index=True,use_container_width=True)
        st.caption("Las métricas de alertas del archivo de modelos corresponden al umbral fijo original; las adaptativas se muestran por separado.")
    with st.expander("Resultados experimentales y evaluación de alertas adaptativas"):
        adapt = get("adaptativos")
        alerts = get("alertas")
        if adapt is not None:
            st.markdown("**Experimentos con modelos adaptativos**")
            st.dataframe(adapt.round(2),hide_index=True,use_container_width=True)
        if alerts is not None:
            st.markdown("**Alertas con umbral adaptativo de 30 jornadas**")
            st.dataframe(alerts.round(2),hide_index=True,use_container_width=True)
    st.info("Seguimiento histórico, no monitorización en tiempo real. La evaluación TEST es retrospectiva y exploratoria; se necesita un histórico nuevo para validar el uso operativo.")


elif page == "Generador de previsiones":
    try:
        from generador_ui import mostrar_generador
    except ImportError as exc:
        st.error(f"Faltan módulos del generador: {exc}. Instala las dependencias indicadas en el archivo LEEME_V3.txt.")
    else:
        mostrar_generador(header, gbp)

st.divider()
st.caption("Financial Intelligence · TFM Data Science con IA · Prototipo exploratorio · Histórico UCI Online Retail (2010–2011) · No utilizar para decisiones financieras reales.")
