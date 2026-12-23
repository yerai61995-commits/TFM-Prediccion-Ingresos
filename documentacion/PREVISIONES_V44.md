# Financial Intelligence v4.4 — previsiones visibles y sencillas

## Objetivo del cambio

El encargo central del proyecto es **predecir los ingresos comerciales de la siguiente jornada operativa**. Por ello, «Previsiones» vuelve a ser una opción visible del menú principal, no una función escondida dentro de «Ajustes».

## Página «Previsiones»

- Elige entre **consultar una previsión de ejemplo** (datos históricos de 2010–2011) y **calcular una nueva previsión** con un archivo de ventas.
- El ejemplo presenta un ingreso previsto, objetivo modificable, alerta visible cuando la previsión queda por debajo del objetivo y un gráfico comparativo.
- La previsión histórica incluye métricas de error en un apartado secundario, explicadas en lenguaje sencillo.
- Para calcular una nueva previsión se carga un archivo Excel/CSV con transacciones Online Retail o con columnas `Fecha` e `IngresoComercial`. El sistema valida los datos, permite seleccionar cierre y siguiente jornada operativa y exige confirmar que el histórico está completo.
- El botón de cálculo utiliza el **motor de Random Forest original** de `motor_previsiones.py`, sin editarlo, y permite descargar el resultado.
- La portada «Inicio» tiene acceso directo a la página de previsiones.
- «Ajustes» conserva la vista técnica original para fines académicos y revisión avanzada.

## Alcance

La previsión de ejemplo corresponde al 09/12/2011. No es una estimación actual.
Las nuevas predicciones son exploratorias y solo se generan con datos aportados, no hay conexión a un sistema empresarial ni garantía de precisión. El objetivo es simulado y no debe confundirse con presupuesto aprobado.

## Comprobaciones pendientes

1. Abrir la app y comprobar que «Previsiones» aparece directamente en el menú.
2. Probar los dos modos de la página de Previsiones.
3. En el modo de ejemplo, modificar el objetivo y confirmar el cambio del aviso.
4. Subir `Online Retail.xlsx` y obtener una previsión histórica de prueba.
5. Contrastar el resultado generado con la versión anterior del generador.
6. Verificar que «Alertas financieras», «Ajustes» y el resto de páginas funcionan.
7. Probar legibilidad y botones en navegador de escritorio y móvil.

Código guardado en rama de desarrollo; no se ha verificado todavía con una prueba de navegador.
