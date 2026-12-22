"""Pantalla inicial de uso sencillo para Finanzas (v4.2).

No realiza nuevos cálculos predictivos: presenta los resultados históricos ya
validados y permite entrar a las secciones habituales con un solo clic.
"""
import pandas as pd
import streamlit as st


def mostrar_inicio_facil(get, gbp, number):
    st.title("Hola, ¿qué quieres consultar hoy?")
    st.write(
        "Esta herramienta ayuda al departamento financiero a entender los "
        "ingresos de la empresa y a revisar posibles problemas."
    )
    st.info(
        "Estás viendo un ejemplo académico con ventas históricas de 2010 a 2011, "
        "expresadas en libras (£). **No son datos actuales ni resultados en directo.**"
    )

    paises = get("paises", ["Country", "Ingresos (£)"])
    previsto = get("prevision", ["FechaPrevision", "IngresoPrevisto"])

    st.subheader("Resumen de un vistazo")
    a, b = st.columns(2)
    if paises is not None and not paises.empty:
        importes = pd.to_numeric(paises["Ingresos (£)"], errors="coerce").dropna()
        with a:
            st.metric("Ingresos netos del histórico", gbp(importes.sum()) if not importes.empty else "—")
            st.caption("Ventas netas tras devoluciones; no son beneficios.")
    else:
        with a:
            st.metric("Ingresos netos del histórico", "Sin datos")
    if previsto is not None and not previsto.empty:
        fila = previsto.iloc[0]
        fecha = fila["FechaPrevision"]
        fecha_texto = fecha.strftime("%d/%m/%Y") if pd.notna(fecha) else "fecha no disponible"
        with b:
            st.metric(f"Previsión histórica · {fecha_texto}", gbp(fila["IngresoPrevisto"]))
            st.caption("Estimación demostrativa, no una previsión de hoy.")
    else:
        with b:
            st.metric("Previsión histórica", "Sin datos")

    if previsto is not None and not previsto.empty:
        fila = previsto.iloc[0]
        ingreso = pd.to_numeric(pd.Series([fila["IngresoPrevisto"]]), errors="coerce").iloc[0]
        umbral = pd.to_numeric(
            pd.Series([fila.get("UmbralAdaptativo")]), errors="coerce"
        ).iloc[0]
        if pd.notna(ingreso) and pd.notna(umbral):
            if ingreso < umbral:
                st.error(
                    "**ALERTA HISTÓRICA** — la previsión está por debajo "
                    "del umbral adaptativo. Entra en «Ver avisos» para revisarla."
                )
            else:
                st.success(
                    "**SIN ALERTA HISTÓRICA** — la previsión está por encima "
                    "del umbral adaptativo. Puedes probar otros objetivos en «Ver avisos»."
                )
            st.caption(
                "Estado del ejemplo histórico, no una alarma de actividad actual. "
                "El objetivo simulado se configura en «Alertas financieras»."
            )

    st.subheader("Tu próxima previsión")
    st.write(
        "Consulta los ingresos previstos de la siguiente jornada del ejemplo "
        "o calcula una estimación con un archivo de ventas."
    )
    st.button(
        "Consultar o calcular previsiones",
        type="primary",
        use_container_width=True,
        key="fi_inicio_ir_previsiones_v44",
        on_click=lambda: st.session_state.update(
            {"fi_navegacion_facil_v42": "Previsiones"}
        ),
    )

    st.divider()
    st.subheader("Elige lo que quieres hacer")
    st.write("Pulsa uno de estos botones. Solo necesitas elegir una opción.")

    def ir_a(pagina, seccion=None):
        st.session_state["fi_navegacion_facil_v42"] = pagina
        if pagina == "Análisis financiero" and seccion is not None:
            st.session_state["fi_finanzas_v5_section"] = seccion
        if pagina == "Alertas financieras" and seccion is not None:
            st.session_state["fi_alertas_v5_section"] = seccion

    izquierda, derecha = st.columns(2, gap="large")
    with izquierda:
        with st.container(border=True):
            st.markdown("#### ¿Cómo van los ingresos?")
            st.write("Consulta las ventas netas y compara periodos.")
            st.button(
                "Ver ingresos", key="inicio_ver_ingresos", type="primary",
                use_container_width=True, on_click=ir_a,
                args=("Análisis financiero", "Evolución y comparaciones")
            )
        with st.container(border=True):
            st.markdown("#### ¿Hay algo que revisar?")
            st.write("Comprueba los avisos sobre ingresos bajos.")
            st.button(
                "Ver avisos", key="inicio_ver_avisos",
                use_container_width=True, on_click=ir_a,
                args=("Alertas financieras", "Comprobar alertas")
            )
    with derecha:
        with st.container(border=True):
            st.markdown("#### ¿De dónde llegan los ingresos?")
            st.write("Descubre qué productos, países y clientes aportan más.")
            st.button(
                "Ver mercados y productos", key="inicio_ver_comercial",
                use_container_width=True, on_click=ir_a,
                args=("Análisis financiero", "Mercados y productos")
            )
        with st.container(border=True):
            st.markdown("#### ¿Qué ocurriría si…?")
            st.write("Prueba objetivos y situaciones hipotéticas.")
            st.button(
                "Abrir simulador", key="inicio_abrir_simulador",
                use_container_width=True, on_click=ir_a,
                args=("Alertas financieras", "Impacto económico")
            )

    with st.expander("Ayuda: ¿qué significan estas palabras?"):
        st.markdown(
            "**Ingresos netos comerciales:** importe vendido, ajustado por "
            "devoluciones, según los datos disponibles.\n\n"
            "**Previsión:** cálculo de lo que podría ingresarse en otra jornada. "
            "Puede equivocarse.\n\n"
            "**Aviso:** señal para revisar una situación, no una orden de actuar.\n\n"
            "**Simulador:** prueba con cifras supuestas, no costes reales."
        )

    st.caption(
        "La aplicación presenta los datos financieros y previsiones sin requerir "
        "conocimientos técnicos. Las métricas de precisión se explican cuando las necesitas."
    )
