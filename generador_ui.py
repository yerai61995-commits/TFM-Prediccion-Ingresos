"""Interfaz del generador bajo demanda, separada de las vistas históricas."""
from datetime import timedelta
import hashlib
import pandas as pd
import streamlit as st
from motor_previsiones import leer_archivo, preparar_serie, generar_prevision

@st.cache_data(show_spinner=False)
def preparar_carga(contenido,nombre,tipo,sep,decimal):
    return preparar_serie(leer_archivo(contenido,nombre,sep,decimal),tipo)

def mostrar_generador(header,gbp):
    header('Generador de previsiones','Carga un histórico completo y genera una estimación para la siguiente jornada operativa.')
    st.info('Prototipo bajo demanda: entrena al pulsar Generar. No recibe ventas en directo. Usa importes netos en GBP y una sola empresa por archivo. Las métricas del histórico UCI no certifican el rendimiento en otros datos.')
    formato=st.radio('Formato de datos',['Transacciones Online Retail (8 columnas)','Ingresos diarios (Fecha e IngresoComercial)'],key='gen_tipo')
    tipo='retail' if formato.startswith('Transacciones') else 'diario'
    if tipo=='retail':
        st.caption('Mismas 8 columnas y reglas del TFM: elimina duplicados exactos, excluye precios no positivos y los códigos AMAZONFEE, BANK CHARGES y CRUK. Conserva devoluciones, descuentos con cantidad negativa y clientes sin identificar. No equivale a beneficios ni caja.')
    else:
        st.caption('Una fila por jornada completa, ingresos netos ya calculados. No se imputan días ausentes; los retardos se refieren a jornadas registradas.')
    st.caption('CSV: fechas AAAA-MM-DD (hora opcional); Excel: fechas nativas o formato ISO. Mínimo 37 jornadas completas, un criterio técnico de este prototipo, no una garantía de fiabilidad.')
    st.download_button('Descargar ejemplo de formato diario',data='Fecha;IngresoComercial\n2011-01-03;25000,00\n2011-01-04;30000,00\n'.encode('utf-8-sig'),file_name='ejemplo_formato_diario.csv',mime='text/csv',key='gen_template')
    archivo=st.file_uploader('Subir histórico (.xlsx o .csv)',type=['xlsx','csv'],key='gen_upload')
    if archivo is None: return
    sep,decimal=';',','
    if archivo.name.lower().endswith('.csv'):
        opciones=st.selectbox('Formato CSV',['Punto y coma (;) y decimal coma','Coma (,) y decimal punto','Punto y coma (;) y decimal punto'],key='gen_csv')
        sep,decimal={ 'Punto y coma (;) y decimal coma':(';',','),'Coma (,) y decimal punto':(',','.'),'Punto y coma (;) y decimal punto':(';','.') }[opciones]
    contenido=archivo.getvalue()
    try:
        with st.spinner('Validando y preparando histórico...'):
            serie,audit=preparar_carga(contenido,archivo.name,tipo,sep,decimal)
    except Exception as exc:
        st.error(f'No se pudo preparar el histórico: {exc}'); return
    a,b,c=st.columns(3)
    a.metric('Filas recibidas',f"{audit['Filas originales']:,}".replace(',','.'))
    b.metric('Duplicados exactos retirados',f"{audit['Duplicados exactos retirados']:,}".replace(',','.'))
    c.metric('Jornadas registradas',len(serie))
    st.caption(f"Filas comerciales: {audit['Filas comerciales']:,}. Histórico: {serie.Fecha.min():%d/%m/%Y} – {serie.Fecha.max():%d/%m/%Y}.")
    opciones=serie.Fecha.iloc[36:].dt.date.tolist()
    firma=hashlib.sha256(contenido).hexdigest()[:16]+tipo+sep+decimal
    cierre=st.selectbox('Última jornada completa conocida',opciones,index=max(0,len(opciones)-2),format_func=lambda f:f.strftime('%d/%m/%Y'),key='gen_cierre_'+firma)
    siguientes=serie.loc[serie.Fecha.dt.date>cierre,'Fecha']
    sugerida=siguientes.iloc[0].date() if len(siguientes) else cierre+timedelta(days=1)
    fecha=st.date_input('Fecha de la próxima jornada operativa',value=sugerida,min_value=cierre+timedelta(days=1),key='gen_fecha_'+firma+str(cierre))
    st.caption('Confirma que el cierre es completo y que la fecha corresponde a la siguiente jornada con actividad prevista. Los registros posteriores al cierre se excluyen del entrenamiento. No se realizan previsiones a varios pasos.')
    confirma=st.checkbox('Confirmo que el histórico hasta el cierre está completo y la fecha elegida es la siguiente jornada operativa.',key='gen_confirm_'+firma+str(cierre)+str(fecha))
    objetivo=st.number_input('Objetivo financiero simulado (£)',min_value=0.0,value=30000.0,step=1000.0,key='gen_objetivo')
    identidad=(firma,str(cierre),str(fecha))
    if st.button('Generar nueva previsión',disabled=not confirma,type='primary',key='gen_run'):
        try:
            # Si existen registros posteriores, solo se permite simular la primera jornada siguiente.
            if len(siguientes) and fecha!=sugerida:
                raise ValueError('En este histórico la siguiente jornada registrada es '+sugerida.strftime('%d/%m/%Y')+'. Para la simulación elige esa fecha, o cambia el cierre.')
            with st.spinner('Entrenando Random Forest con las jornadas conocidas...'):
                r=generar_prevision(serie,cierre,fecha)
            st.session_state['gen_result']=(identidad,r)
        except Exception as exc:
            st.session_state.pop('gen_result',None)
            st.error(f'No se pudo generar la previsión: {exc}')
    resultado=st.session_state.get('gen_result')
    if not confirma or resultado is None or resultado[0]!=identidad: return
    r=resultado[1]; previsto=r['IngresoPrevisto']; umbral=r['UmbralAdaptativo']
    st.subheader('Resultado de la nueva previsión')
    a,b,c=st.columns(3)
    a.metric('Ingresos previstos',gbp(previsto)); b.metric('Media de 7 jornadas',gbp(r['Media7'])); c.metric('Umbral adaptativo',gbp(umbral))
    a,b=st.columns(2)
    a.metric('Jornadas completas utilizadas',r['JornadasCompletas']); b.metric('Observaciones de entrenamiento',r['JornadasEntrenamiento'])
    st.caption(f"Cierre: {r['UltimaFechaConocida']} · Previsión: {r['FechaPrevision']} · Random Forest expansivo, 6 variables.")
    for etiqueta,limite in [('Objetivo financiero simulado',objetivo),('Umbral adaptativo',umbral)]:
        dif=previsto-limite
        if dif<0: st.warning(f'{etiqueta}: desviación prevista {gbp(dif)}. Revisar planificación y causas del posible descenso.')
        else: st.success(f'{etiqueta}: desviación prevista {gbp(dif)}. Sin alerta por este criterio; mantener seguimiento.')
    hist=serie.loc[serie.Fecha.dt.date<=cierre].tail(30).set_index('Fecha')
    st.line_chart(hist['IngresoComercial'])
    st.caption('Últimas 30 jornadas conocidas: el umbral es su percentil 25. Una alerta no implica una pérdida ni un recorte automático de gastos.')
    salida=dict(r,ObjetivoSimulado=objetivo,AlertaObjetivo=previsto<objetivo,DesviacionRespectoUmbral=previsto-umbral)
    st.download_button('Descargar nueva previsión',data=pd.DataFrame([salida]).to_csv(index=False,sep=';',decimal=',').encode('utf-8-sig'),file_name='nueva_prevision.csv',mime='text/csv',key='gen_download')
    st.warning('Estimación exploratoria. No se calculan métricas de fiabilidad para el archivo nuevo: requieren un backtest y datos independientes. No usar como única base de decisiones financieras.')
