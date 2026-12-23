"""Centro de alertas financieras interactivo del prototipo académico.

Usa el histórico y las previsiones que ya existen: no altera ni reentrena modelos.
No envía avisos a móviles, email ni otros servicios. La alerta visual representa
una comparación, no un monitor de una empresa conectado en tiempo real.
"""
import math
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


CLAVE_OBJETIVO = "fi_alerta_objetivo_v43"


def _fecha(fecha):
    if pd.isna(fecha):
        return "fecha no disponible"
    try:
        return fecha.strftime("%d/%m/%Y")
    except (AttributeError, ValueError):
        return str(fecha)


def _establecer_objetivo(nuevo):
    st.session_state[CLAVE_OBJETIVO] = float(nuevo)


def _panel_alerta(ingreso, objetivo, gbp, etiqueta_ingreso, simulacion=True):
    """Estado visual inmediato, sin confundir el dato histórico con un dato vivo."""
    diferencia = float(ingreso) - float(objetivo)
    activa = diferencia < 0
    if activa:
        st.error(
            f"**ALERTA ACTIVADA** — {etiqueta_ingreso} "
            f"está {gbp(-diferencia)} por debajo del objetivo elegido."
        )
        st.markdown(
            "**Qué hacer:** revisa los ingresos y sus causas antes de decidir. "
            "No se ejecuta ninguna medida automáticamente."
        )
    else:
        st.success(
            f"**SIN ALERTA** — {etiqueta_ingreso} "
            f"alcanza el objetivo elegido o lo supera en {gbp(diferencia)}."
        )
    if simulacion:
        st.caption(
            "Comprobación de ejemplo. La pantalla reacciona al cambiar el objetivo, "
            "pero no está recibiendo datos financieros en tiempo real."
        )
    return activa


def mostrar_alertas_interactivas(
    header, seguimiento, seleccionar_periodo, elegir_umbral,
    calcular_alertas, grafico_seguimiento, prevision_actual,
    gbp, number, pct,
):
    header(
        "Centro de alertas financieras",
        "Comprueba los ingresos esperados, prueba objetivos y revisa alertas del histórico.",
    )
    st.info(
        "Demostración con información de 2010–2011. "
        "Las alertas se muestran en esta pantalla; no se envían notificaciones externas."
    )

    row = prevision_actual()
    if row is not None:
        previsto = float(row["IngresoPrevisto"])
        fecha = _fecha(row["FechaPrevision"])
        if not math.isfinite(previsto):
            st.warning("No hay un ingreso previsto válido para comprobar el objetivo.")
        else:
            st.subheader("1. Prueba cuándo se activa una alerta")
            st.write(
                f"El ejemplo utiliza una previsión de **{gbp(previsto)}** "
                f"para la jornada histórica **{fecha}**."
            )
            st.session_state.setdefault(CLAVE_OBJETIVO, 50000.0)
            disparar = max(0, math.ceil((previsto + 10000) / 1000) * 1000)
            no_disparar = max(0, math.floor((previsto - 10000) / 1000) * 1000)

            a, b = st.columns(2, gap="medium")
            with a:
                st.button(
                    "Probar alerta activada",
                    on_click=_establecer_objetivo,
                    args=(disparar,),
                    use_container_width=True,
                    key="fi_alerta_demo_activada",
                    type="primary",
                )
            with b:
                st.button(
                    "Probar sin alerta",
                    on_click=_establecer_objetivo,
                    args=(no_disparar,),
                    use_container_width=True,
                    key="fi_alerta_demo_sin_alerta",
                )
            objetivo = st.number_input(
                "Objetivo mínimo de ingresos para la jornada (£)",
                min_value=0.0,
                max_value=1000000000.0,
                step=1000.0,
                key=CLAVE_OBJETIVO,
                help="Cambia este importe para ver cómo se activa o desactiva la alerta.",
            )
            _panel_alerta(
                previsto, objetivo, gbp,
                "La previsión histórica",
            )
            a, b, c = st.columns(3)
            a.metric("Ingreso previsto", gbp(previsto))
            b.metric("Objetivo elegido", gbp(objetivo))
            c.metric("Diferencia", gbp(previsto - objetivo))
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Ingreso previsto", "Objetivo"],
                y=[previsto, objetivo],
                marker_color=["#2868A1", "#16857D"],
                text=[gbp(previsto), gbp(objetivo)],
                textposition="auto",
                hovertemplate="%{x}<br>%{y:,.2f} £<extra></extra>",
            ))
            fig.update_layout(
                height=300,
                margin=dict(t=25, b=20, l=20, r=20),
                paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                showlegend=False, yaxis_title="Libras (£)",
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption(
                "El ingreso previsto procede de un experimento histórico. "
                "Modificar el objetivo no cambia el modelo ni genera nuevas predicciones."
            )
            st.divider()

    st.subheader("2. Revisa qué alertas saltaron en el histórico")
    historial = seguimiento()
    if historial.empty:
        st.info("No están disponibles los datos de seguimiento histórico.")
        return

    df = seleccionar_periodo(historial, "alertas_periodo")
    if df.empty:
        st.info("No hay jornadas registradas para ese periodo.")
        return
    umbral = elegir_umbral(df, "alertas")
    if not isinstance(umbral, pd.Series):
        umbral = pd.Series(umbral, index=df.index, dtype=float)
    umbral = pd.to_numeric(umbral, errors="coerce")
    previstos = pd.to_numeric(df["IngresoPrevisto"], errors="coerce")
    reales = pd.to_numeric(df["IngresoReal"], errors="coerce")
    elegible = umbral.notna() & previstos.notna() & reales.notna()
    df = df.loc[elegible].copy()
    umbral = umbral.loc[elegible]
    if df.empty:
        st.warning("No hay registros comparables con el umbral elegido.")
        return
    m = calcular_alertas(df, "IngresoPrevisto", umbral)
    activadas = previstos.loc[df.index] < umbral
    cantidad = int(activadas.sum())
    if cantidad:
        st.warning(
            f"**{cantidad} alertas históricas activadas** "
            f"en las {len(df)} jornadas del periodo seleccionado. "
            "Selecciona una para ver lo ocurrido."
        )
    else:
        st.success(
            f"**Ninguna alerta histórica activada** "
            f"en las {len(df)} jornadas del periodo seleccionado."
        )
    a, b, c, d = st.columns(4)
    a.metric("Alertas correctas", number(m["vp"]))
    b.metric("Falsas alarmas", number(m["fp"]))
    c.metric("Riesgos no detectados", number(m["fn"]))
    d.metric("Jornadas normales", number(m["vn"]))
    with st.expander("Cómo se han comportado las alertas"):
        a, b, c = st.columns(3)
        a.metric("Precisión", pct(m["precision"]))
        b.metric("Sensibilidad", pct(m["sensibilidad"]))
        c.metric("F1", "—" if m["f1"] is None else number(m["f1"], 2))
        st.caption("Son métricas históricas de validación, no probabilidades de éxito futuro.")

    tabla = df[["Fecha", "IngresoReal", "IngresoPrevisto"]].copy()
    tabla["Umbral (£)"] = umbral
    real_bajo = tabla["IngresoReal"] < tabla["Umbral (£)"]
    alerta = tabla["IngresoPrevisto"] < tabla["Umbral (£)"]
    tabla["Resultado"] = "Sin alerta"
    tabla.loc[real_bajo & alerta, "Resultado"] = "Alerta correcta"
    tabla.loc[~real_bajo & alerta, "Resultado"] = "Falsa alarma"
    tabla.loc[real_bajo & ~alerta, "Resultado"] = "Riesgo no detectado"
    tabla["Alerta activada"] = alerta.map({True: "Sí", False: "No"})

    st.subheader("Explora una alerta")
    alertas_lista = tabla.loc[alerta].reset_index(drop=True)
    if alertas_lista.empty:
        st.info("No hay alertas activadas para seleccionar con estos filtros.")
    else:
        opciones = list(range(len(alertas_lista)))
        seleccion = st.selectbox(
            "Elige la jornada que quieras consultar",
            options=opciones,
            format_func=lambda i: (
                f"{_fecha(alertas_lista.iloc[i]['Fecha'])} — "
                f"{alertas_lista.iloc[i]['Resultado']}"
            ),
            key="fi_alerta_jornada_detalle_v43",
        )
        seleccionado = alertas_lista.iloc[seleccion]
        _panel_alerta(
            seleccionado["IngresoPrevisto"], seleccionado["Umbral (£)"], gbp,
            f"La previsión del {_fecha(seleccionado['Fecha'])}",
            simulacion=False,
        )
        st.write(
            f"**Ingreso real registrado:** {gbp(seleccionado['IngresoReal'])}. "
            f"**Resultado de la alerta:** {seleccionado['Resultado'].lower()}. "
            "Es información retrospectiva."
        )

    with st.expander("Ver gráfico y tabla completos del periodo"):
        grafico_seguimiento(df, umbral)
        st.dataframe(
            tabla.rename(columns={
                "IngresoReal": "Ingreso real (£)",
                "IngresoPrevisto": "Ingreso previsto (£)",
            }),
            hide_index=True,
            use_container_width=True,
        )
        st.caption(
            "Los cálculos se actualizan con el periodo y el criterio de alerta. "
            "Un umbral adaptativo es estadístico y no equivale a un presupuesto real."
        )
