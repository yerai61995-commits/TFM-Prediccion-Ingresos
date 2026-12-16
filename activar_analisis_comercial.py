"""Activación localizada; conserva la vista acumulada y el motor de previsión."""
from pathlib import Path
import shutil
raiz=Path(__file__).resolve().parent
app=raiz/'app.py'
if not app.is_file() or not (raiz/'analisis_comercial.py').is_file():
    raise SystemExit('Extrae los archivos junto a app.py.')
s=app.read_text(encoding='utf-8-sig')
a='elif page == NAV[2]:'; b='elif page == NAV[3]:'
if 'from analisis_comercial import mostrar_analisis_comercial' in s:
    print('La vista comercial ya está activada.')
else:
    if s.count(a)!=1 or s.count(b)!=1: raise SystemExit('Estructura distinta: no se modificó app.py.')
    i=s.index(a)+len(a); j=s.index(b,i); cuerpo=s[i:j].strip('\n')
    if not cuerpo.startswith('    header("Análisis comercial"'): raise SystemExit('Sección distinta: no se modificó app.py.')
    nuevo='''
    vista_comercial = st.radio("Vista comercial", ["Por mes y país", "Acumulada original"], horizontal=True, key="vista_comercial_v31")
    if vista_comercial == "Por mes y país":
        from analisis_comercial import mostrar_analisis_comercial
        mostrar_analisis_comercial(header, gbp, number, plot_style)
    else:
'''+ '\n'.join('    '+l if l.strip() else '' for l in cuerpo.splitlines())+'\n\n'
    actualizado=s[:i]+nuevo+s[j:]
    actualizado=actualizado.replace('TFM · Analítica financiera · v3"','TFM · Analítica financiera · v3.1"',1)
    compile(actualizado,str(app),'exec')
    respaldo=raiz/'app_backup_v31.py'
    if not respaldo.exists(): shutil.copy2(app,respaldo)
    app.write_text(actualizado,encoding='utf-8')
    print('Vista comercial activada. Respaldo: app_backup_v31.py')
print('Arranca con: python -m streamlit run app.py')
