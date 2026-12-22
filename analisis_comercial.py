"""Vista comercial temporal independiente del modelo predictivo."""
from pathlib import Path
from io import BytesIO
import pandas as pd
import numpy as np

COLUMNAS=['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']
TODOS='Todo el histórico'
PAISES='Todos los países'
MESES='enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()

def limpiar(tabla):
    faltan=set(COLUMNAS)-set(tabla.columns)
    if faltan: raise ValueError('Faltan columnas: '+', '.join(sorted(faltan)))
    df=tabla[COLUMNAS].copy()
    df['InvoiceDate']=pd.to_datetime(df['InvoiceDate'],errors='coerce')
    if df.InvoiceDate.isna().any(): raise ValueError('Fechas inválidas')
    for c in ['Quantity','UnitPrice']:
        df[c]=pd.to_numeric(df[c],errors='coerce')
        if not np.isfinite(df[c].to_numpy(dtype=float)).all(): raise ValueError('Valores inválidos en '+c)
    original=len(df)
    df=df.drop_duplicates(); duplicados=original-len(df)
    df=df.loc[(df.UnitPrice>0)&(~df.StockCode.astype(str).isin(['AMAZONFEE','BANK CHARGES','CRUK']))].copy()
    if df.empty: raise ValueError('No hay transacciones comerciales válidas')
    df['IngresoComercial']=df.Quantity*df.UnitPrice
    df['Mes']=df.InvoiceDate.dt.to_period('M').astype(str)
    df['StockCode']=df.StockCode.astype(str)
    df['Country']=df.Country.fillna('País sin identificar').astype(str)
    df['Description']=df.Description.fillna('Sin descripción').astype(str)
    return df, (original,duplicados,len(df))

def filtrar(df,mes=TODOS,pais=PAISES):
    if mes!=TODOS: df=df.loc[df.Mes.eq(mes)]
    if pais!=PAISES: df=df.loc[df.Country.eq(pais)]
    return df

def resumir(df):
    mercados=df.groupby('Country',as_index=False).IngresoComercial.sum().sort_values('IngresoComercial',ascending=False)
    productos=(df.loc[~df.StockCode.isin(['DOT','POST'])].groupby(['StockCode','Description'],as_index=False)
        .agg(IngresoComercial=('IngresoComercial','sum'),UnidadesNetas=('Quantity','sum')))
    productos=productos.loc[productos.IngresoComercial>0].sort_values('IngresoComercial',ascending=False).copy()
    productos['Producto']=productos.Description+' · '+productos.StockCode
    clientes=df.loc[df.CustomerID.notna()].groupby('CustomerID',as_index=False).IngresoComercial.sum().sort_values('IngresoComercial',ascending=False)
    clientes['Cliente']=clientes.CustomerID.map(lambda x: str(int(x)) if isinstance(x,(int,float,np.number)) and float(x).is_integer() else str(x))
    facturas=df.groupby('InvoiceNo',as_index=False).IngresoComercial.sum()
    return mercados,productos,clientes,facturas

def etiqueta(m):
    return m if m==TODOS else f'{MESES[int(m[5:7])-1].capitalize()} {m[:4]}'

def variacion(df,mes,pais):
    if mes==TODOS: return None,'Selecciona un mes para compararlo con el anterior.'
    meses=sorted(df.Mes.unique()); previo=str(pd.Period(mes,freq='M')-1)
    if previo not in meses: return None,'No hay datos del mes anterior.'
    if mes in (meses[0],meses[-1]) or previo in (meses[0],meses[-1]): return None,'Comparación omitida por posible cobertura parcial de un mes de borde.'
    a,b=filtrar(df,mes,pais),filtrar(df,previo,pais)
    if a.empty or b.empty: return None,'Sin registros en uno de los dos meses para este país.'
    base=b.IngresoComercial.sum()
    if base<=0: return None,'La base anterior no es positiva.'
    return (a.IngresoComercial.sum()/base-1)*100, f'Frente a {etiqueta(previo)}, con el mismo filtro de país.'

def mostrar_analisis_comercial(header,gbp,number,plot_style):
    import streamlit as st
    import plotly.express as px
    @st.cache_data(show_spinner=False)
    def cargar_local(ruta,version):
        return limpiar(pd.read_excel(ruta,engine='openpyxl'))
    @st.cache_data(show_spinner=False)
    def cargar_subido(contenido):
        return limpiar(pd.read_excel(BytesIO(contenido),engine='openpyxl'))
    header('Análisis comercial interactivo','Inteligencia histórica para Finanzas, Marketing y Ventas.')
    raiz=Path(__file__).resolve().parent
    ruta=next((p for p in [raiz/'Online Retail.xlsx',raiz/'data'/'Online Retail.xlsx'] if p.is_file()),None)
    contenido = None
    if ruta is None:
        # El Excel que se sube en una vista queda disponible en las demás
        # durante la misma sesión de Streamlit. No se guarda en GitHub.
        contenido = st.session_state.get('fi_excel_bytes_v42')
        if contenido is None:
            st.info('Carga el Excel original una sola vez, o colócalo junto a app.py para no tener que cargarlo en cada sesión.')
            archivo = st.file_uploader('Online Retail.xlsx', type=['xlsx'], key='comercial_excel')
            if archivo is None:
                return
            contenido = archivo.getvalue()
            st.session_state['fi_excel_bytes_v42'] = contenido
        else:
            st.caption('Se están usando los datos que ya cargaste en esta sesión.')
    try:
        with st.spinner('Preparando datos comerciales…'):
            df,audit=cargar_local(str(ruta),ruta.stat().st_mtime_ns) if ruta is not None else cargar_subido(contenido)
    except Exception as exc:
        st.error(f'No se pudo preparar el histórico: {exc}'); return
    meses=sorted(df.Mes.unique())
    st.caption(f'Histórico: {df.InvoiceDate.min():%d/%m/%Y} – {df.InvoiceDate.max():%d/%m/%Y} · {number(audit[2])} líneas comerciales · {number(audit[1])} duplicados retirados · GBP (£).')
    a,b,c=st.columns([1.2,1.2,.8])
    with a: mes=st.selectbox('Año y mes',[TODOS]+meses,format_func=etiqueta,key='comercial_mes')
    with b: pais=st.selectbox('País',[PAISES]+sorted(df.Country.unique().tolist()),key='comercial_pais')
    with c: topn=st.selectbox('Tamaño del ranking',[5,10,15,20],index=1,key='comercial_top')
    if mes==TODOS or mes in (meses[0],meses[-1]):
        st.warning('Los meses de borde pueden estar incompletos. El histórico original de diciembre de 2011 solo llega al día 9.')
    sub=filtrar(df,mes,pais)
    if sub.empty: st.info('No hay registros para esta selección; no se imputan ceros.'); return
    mercados,productos,clientes,facturas=resumir(sub)
    v,detalle=variacion(df,mes,pais)
    a,b,c,d=st.columns(4)
    a.metric('Ingresos netos',gbp(sub.IngresoComercial.sum()))
    b.metric('Documentos de factura',number(len(facturas)))
    c.metric('Clientes identificados',number(len(clientes)))
    d.metric('Variación mensual','—' if v is None else number(v,2)+' %')
    st.caption(detalle+' Los documentos incluyen cancelaciones. Los clientes sin ID no se cuentan. Ingresos no equivalen a beneficios.')
    st.subheader('Evolución mensual de ingresos')
    mensual=filtrar(df,TODOS,pais).groupby('Mes',as_index=False).IngresoComercial.sum()
    mensual['Periodo']=pd.to_datetime(mensual.Mes+'-01')
    fig=px.bar(mensual,x='Periodo',y='IngresoComercial',labels={'Periodo':'Mes','IngresoComercial':'Ingresos netos (£)'},color_discrete_sequence=['#2868A1'])
    if mes!=TODOS: fig.update_traces(marker_color=['#16857D' if m==mes else '#2868A1' for m in mensual.Mes])
    fig.update_xaxes(dtick='M1',tickformat='%m/%Y')
    st.plotly_chart(plot_style(fig,320),use_container_width=True)
    st.caption('Serie de todo el histórico del país elegido; mes seleccionado destacado. Los rankings sí se limitan al periodo seleccionado.')
    st.subheader('Rankings del periodo seleccionado')
    def ranking(tabla,col,titulo,color):
        st.markdown('**'+titulo+'**')
        if tabla.empty: st.info('Sin resultados.'); return
        top=tabla.head(topn).sort_values('IngresoComercial')
        fig=px.bar(top,x='IngresoComercial',y=col,orientation='h',color_discrete_sequence=[color],labels={'IngresoComercial':'Ingresos netos (£)',col:''})
        fig.update_yaxes(type='category',categoryorder='array',categoryarray=top[col].tolist(),tickfont=dict(size=10))
        st.plotly_chart(plot_style(fig,max(350,topn*29+70)),use_container_width=True)
    a,b=st.columns(2)
    with a:
        ranking(mercados,'Country','Mercados con mayores ingresos','#2868A1')
        if pais!=PAISES: st.caption('Elige Todos los países para comparar mercados.')
    with b:
        ranking(productos,'Producto','Productos con mayores ingresos','#16857D')
        st.caption('Código y descripción; se excluyen DOT/POST solo del ranking y se muestran ingresos positivos. No mide rentabilidad.')
    c,d=st.columns(2)
    with c:
        ranking(clientes,'Cliente','Clientes identificados con mayores ingresos','#2868A1')
        st.caption('Solo clientes con ID; las operaciones sin ID permanecen en el total comercial.')
    with d:
        st.markdown('**Distribución de ingresos por documento**')
        if not facturas.empty:
            x=facturas.IngresoComercial; lo,hi=x.quantile([.02,.98]); fig=px.histogram(x=x[x.between(lo,hi)],nbins=40,color_discrete_sequence=['#16857D'])
            fig.update_layout(xaxis_title='Ingreso neto por documento (£)',yaxis_title='Número de documentos')
            st.plotly_chart(plot_style(fig,390),use_container_width=True)
            st.caption('Percentiles 2–98 solo para visualizar; los extremos se mantienen en el total.')
    st.subheader('Lectura empresarial del periodo')
    for tabla,col,area in [(mercados,'Country','Finanzas · mercado líder'),(productos,'Producto','Marketing · producto líder'),(clientes,'Cliente','Ventas · cliente identificado líder')]:
        if not tabla.empty:
            f=tabla.iloc[0]; st.markdown(f'**{area}:** {f[col]} ({gbp(f.IngresoComercial)}).')
    st.caption('Análisis descriptivo, no previsión de demanda ni análisis de rentabilidad. No se dispone de costes ni márgenes.')
