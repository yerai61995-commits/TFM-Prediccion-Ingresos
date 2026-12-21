# Financial Intelligence v4.1 — panel dinámico y Ajustes

## Revisión sobre v4

La rama `mejora-finanzas-v4-interactiva-20261221` procede de la v4
experimental, sin modificar la rama `main`.

### Cambios reales

- Página inicial «Resumen financiero»: controles por intervalo de meses,
  mercado, cantidad de elementos del ranking y vista mensual/diaria de
  columnas o línea.
- Los mismos filtros recalculan ingresos netos, número de documentos,
  clientes identificados, jornadas, cuota del mercado principal,
  gráficos por mercados y por productos.
- Permite exportar el resumen mensual **filtrado** a CSV, sin publicar
  ni copiar el libro de transacciones.
- «Análisis de ingresos»: comparación de meses del mercado seleccionado,
  series por jornada/mes, gráficos, rankings y exportación.
- «⚙️ Ajustes» es una **página visible** en el menú, no un desplegable.
  Permite ajustar tipo de gráfico y tamaño de los rankings por defecto,
  y acceder desde ella a todas las cuatro herramientas técnicas que
  existían (seguimiento de ingresos, previsión financiera, monitorización
  y generador). No se altera ninguno de sus motores ni resultados.
- Si falta `Online Retail.xlsx`, el resumen ofrece un subconjunto
  interactivo agregado por país, sin falsificar una serie temporal.
- La vista de análisis comercial v3.1 sigue disponible sin cambios.

## Cómo probar

Con el trabajo local guardado y sin sobrescribir `main`, clonar:

```powershell
cd "$env:USERPROFILE\Desktop"
git clone -b mejora-finanzas-v4-interactiva-20261221 https://github.com/yerai61995-commits/TFM-Prediccion-Ingresos.git Financial_Intelligence_V41
cd Financial_Intelligence_V41
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Para el modo completo, colocar una copia **local** de `Online Retail.xlsx`
junto a `app.py` o en `data/`; también se puede cargar mediante la
barra lateral. No subir este archivo por error a GitHub.

Comprobar:

1. «Resumen financiero»: variar periodo, mercado, top y tipo de gráfico.
   Confirmar que KPIs y visualizaciones corresponden al mismo filtro.
2. «Análisis de ingresos»: comparar dos meses, verificar límites para
   meses incompletos y descargar CSV.
3. «Análisis comercial», «Alertas financieras» y «Simulador económico»
   siguen presentes y funcionan.
4. «⚙️ Ajustes»: aparecen claramente gráfico predeterminado y cantidad
   en rankings; elegir «Previsión financiera» y «Generador de previsiones»
   y verificar que siguen funcionando.
5. Con el histórico completo, el ingreso neto esperado es
   **9.984.760,64 GBP**; verificar las reglas de limpieza y el
   comportamiento con devoluciones.

## Precauciones

Son datos históricos 2010–2011, no datos actuales. Los ingresos netos
no son gastos, beneficio, caja ni balance. Las fechas sin registros
no se rellenan con cero. El primer y el último mes pueden ser parciales.
La predicción mantiene limitaciones de evaluación retrospectiva.

Este cambio se ha guardado como código en la rama de desarrollo;
**la ejecución y la validación visual local todavía no están verificadas**.
La versión estable `main` y la evidencia del TFM se mantienen.
