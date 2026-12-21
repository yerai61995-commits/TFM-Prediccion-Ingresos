# Financial Intelligence 4.0 — mejora de orientación financiera

## Objetivo

La navegación principal se dirige a un responsable de Finanzas y Control de Gestión.
La evidencia de Machine Learning del TFM se conserva, pero sus pantallas pasan a
un apartado secundario de **Configuración y modelos**.

## Cambios de esta rama

- `Resumen financiero`: entrada ejecutiva con ingresos comerciales netos,
  número de documentos, clientes identificados, cuota del mercado principal,
  rankings, interpretaciones y evolución mensual *solo cuando está disponible
  Online Retail.xlsx*.
- `Análisis de ingresos`: filtros por rango de meses y mercado, serie mensual,
  serie de jornadas registradas y tabla trazable. Requiere el Excel original
  disponible en la carpeta del proyecto o cargado en la interfaz.
- Se preservan las pantallas anteriores: análisis comercial, alertas,
  simulador económico, seguimiento de ingresos, previsión financiera,
  monitorización y generador. El motor y el notebook no se modifican.
- El análisis comercial interactivo versión 3.1 sigue siendo accesible.

## Límites

- El prototipo usa Online Retail, 2010–2011, en GBP; no genera información de 2026.
- Ingresos comerciales no equivalen a caja, beneficio, margen ni balance.
- La primera y última mensualidad pueden tener cobertura parcial.
- Los días sin registros no se convierten en ingreso cero.
- Las métricas predictivas y la evaluación retrospectiva se conservan sin cambios.
- Los datos de `data/` son agregados; no permiten reconstruir fielmente la
  evolución temporal diaria. Para esta vista es necesario el Excel original.

## Prueba local (pendiente de validación visual por el autor)

1. Clonar la rama en otra carpeta o, con trabajo local guardado, cambiar a
   `mejora-finanzas-v4-20261221`.
2. Instalar dependencias de `requirements.txt`.
3. Ejecutar `python -m streamlit run app.py`.
4. Comprobar `Resumen financiero` y contrastar el total contra el histórico
   conocido de **9.984.760,64 GBP**.
5. Situar `Online Retail.xlsx` junto a `app.py` (o en `data/`) y revisar
   el gráfico mensual y la página `Análisis de ingresos`.
6. Comprobar que siguen funcionando `Análisis comercial`,
   `Alertas financieras`, `Simulador económico` y las cuatro páginas
   técnicas dentro de `Configuración y modelos`.
7. Registrar cualquier discrepancia antes de fusionar en `main`.

La edición de código se ha realizado sobre la rama de trabajo, pero no se ha
ejecutado una prueba visual de Streamlit ni una reproducción integral del
notebook durante este cambio.
