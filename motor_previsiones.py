"""Motor de previsión basado en la metodología del TFM."""
from io import BytesIO
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

COLUMNAS = ['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','CustomerID','Country']
VARIABLES = ['DiaSemana','Mes','IngresoAnterior1','IngresoAnterior2','IngresoAnterior7','MediaAnterior7']

def leer_archivo(contenido, nombre, separador=';', decimal=','):
    if nombre.lower().endswith('.xlsx'):
        return pd.read_excel(BytesIO(contenido), engine='openpyxl')
    return pd.read_csv(BytesIO(contenido), sep=separador, decimal=decimal, encoding='utf-8-sig')

def fechas(serie):
    if not pd.api.types.is_datetime64_any_dtype(serie):
        serie = serie.astype('string').str.strip()
        if not serie.str.match(r'^\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)?$', na=False).all():
            raise ValueError('Usa fechas AAAA-MM-DD (hora opcional) o fechas nativas de Excel.')
        f = pd.to_datetime(serie, errors='coerce', format='ISO8601') if int(pd.__version__.split('.')[0])>=2 else pd.to_datetime(serie,errors='coerce')
    else:
        f = pd.to_datetime(serie, errors='coerce')
    if f.isna().any(): raise ValueError('Hay fechas vacías o inválidas.')
    return f

def numerica(s,nombre):
    n = pd.to_numeric(s,errors='coerce')
    if not np.isfinite(n.to_numpy(dtype=float,na_value=np.nan)).all(): raise ValueError(f'Valores no válidos en {nombre}.')
    return n

def preparar_serie(tabla,tipo):
    if tabla.empty: raise ValueError('El archivo está vacío.')
    if tipo=='retail':
        faltan = sorted(set(COLUMNAS)-set(tabla.columns))
        if faltan: raise ValueError('Faltan columnas: '+', '.join(faltan))
        df=tabla[COLUMNAS].copy()
        df['InvoiceDate']=fechas(df['InvoiceDate'])
        for col in ['Quantity','UnitPrice']: df[col]=numerica(df[col],col)
        original=len(df)
        df=df.drop_duplicates(keep='first')
        duplicados=original-len(df)
        df=df.loc[(df['UnitPrice']>0)&(~df['StockCode'].astype(str).isin(['AMAZONFEE','BANK CHARGES','CRUK']))].copy()
        df['Fecha']=df['InvoiceDate'].dt.normalize()
        df['IngresoComercial']=df['Quantity']*df['UnitPrice']
        serie=df.groupby('Fecha',as_index=False)['IngresoComercial'].sum()
        audit={'Filas originales':original,'Duplicados exactos retirados':duplicados,'Filas comerciales':len(df)}
    else:
        faltan=sorted({'Fecha','IngresoComercial'}-set(tabla.columns))
        if faltan: raise ValueError('Faltan columnas: '+', '.join(faltan))
        serie=tabla[['Fecha','IngresoComercial']].copy()
        serie['Fecha']=fechas(serie['Fecha']).dt.normalize()
        serie['IngresoComercial']=numerica(serie['IngresoComercial'],'IngresoComercial')
        if serie['Fecha'].duplicated().any(): raise ValueError('El histórico diario requiere una sola fila por fecha.')
        audit={'Filas originales':len(tabla),'Duplicados exactos retirados':0,'Filas comerciales':len(tabla)}
    serie=serie.sort_values('Fecha').reset_index(drop=True)
    if len(serie)<37: raise ValueError('Se requieren al menos 37 jornadas completas: 30 de entrenamiento y 7 de contexto.')
    if not np.isfinite(serie['IngresoComercial']).all(): raise ValueError('Los ingresos agregados no son finitos.')
    return serie,audit

def generar_prevision(serie,fecha_cierre,fecha_prevision):
    cierre=pd.Timestamp(fecha_cierre).normalize(); fecha=pd.Timestamp(fecha_prevision).normalize()
    if fecha<=cierre: raise ValueError('La previsión debe ser posterior al cierre.')
    if cierre not in set(serie['Fecha']): raise ValueError('El cierre debe existir en el histórico.')
    hist=serie.loc[serie['Fecha']<=cierre].sort_values('Fecha').copy().reset_index(drop=True)
    if len(hist)<37: raise ValueError('Se requieren al menos 37 jornadas completas.')
    y=hist['IngresoComercial']
    hist['DiaSemana']=hist['Fecha'].dt.dayofweek; hist['Mes']=hist['Fecha'].dt.month
    for retraso in [1,2,7]: hist[f'IngresoAnterior{retraso}']=y.shift(retraso)
    hist['MediaAnterior7']=y.shift(1).rolling(7).mean()
    datos=hist.dropna(subset=VARIABLES)
    modelo=RandomForestRegressor(n_estimators=100,max_depth=5,min_samples_leaf=3,random_state=42,n_jobs=1)
    modelo.fit(datos[VARIABLES],datos['IngresoComercial'])
    entrada=pd.DataFrame([{'DiaSemana':fecha.dayofweek,'Mes':fecha.month,'IngresoAnterior1':y.iloc[-1],'IngresoAnterior2':y.iloc[-2],'IngresoAnterior7':y.iloc[-7],'MediaAnterior7':y.tail(7).mean()}])[VARIABLES]
    previsto=float(modelo.predict(entrada)[0]); umbral=float(y.tail(30).quantile(.25))
    return {'FechaPrevision':fecha.strftime('%Y-%m-%d'),'UltimaFechaConocida':cierre.strftime('%Y-%m-%d'),'JornadasCompletas':len(hist),'JornadasEntrenamiento':len(datos),'IngresoPrevisto':previsto,'Media7':float(y.tail(7).mean()),'UmbralAdaptativo':umbral,'AlertaAdaptativa':previsto<umbral,'Modelo':'Random Forest expansivo','Tipo':'Previsión exploratoria bajo demanda'}
