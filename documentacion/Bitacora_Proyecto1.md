# Bitácora de desarrollo — Proyecto 1: Financial Intelligence

**TFM de Data Science con IA · The Big School**  
**Autor:** Yerai Marín Segura  
**Corte de documentación:** 25 de noviembre de 2026

Registro retrospectivo por bloques a partir del trabajo, las ejecuciones comunicadas y las pruebas funcionales. No se asignan fechas individuales a decisiones que no están fechadas de forma verificable. Las cifras corresponden a la versión consolidada salvo indicación expresa.

## 1. Definición y preparación

| Bloque | Decisión y justificación | Resultado / evidencia |
|---|---|---|
| Objetivo | Orientar la previsión de ingresos a Finanzas y Control de Gestión, con revisión preventiva de desviaciones. | Prototipo de apoyo a decisiones; no calcula beneficios, márgenes ni caja. |
| Fuente | UCI Online Retail: ocho variables y 541.909 líneas. | Histórico 2010–2011 en GBP; fuente pública referenciada en README. |
| Auditoría y duplicados | Revisar operaciones, nulos y duplicados exactos. Se eliminaron 5.268 duplicados como hipótesis de limpieza. | 536.641 líneas tras deduplicar. No se puede confirmar la naturaleza de todos los duplicados. |
| Reglas comerciales | Conservar devoluciones y descuentos con signo, precios positivos y clientes no identificados; excluir AMAZONFEE, BANK CHARGES y CRUK. | 534.042 registros; ingresos netos históricos 9.984.760,64 £. |
| Serie temporal | Agregar por jornada registrada sin imputar cero en fechas ausentes; excluir 09/12/2011 del modelado por posible incompletitud. | 305 jornadas registradas, 304 para construir variables y 297 observaciones completas de modelado. |
| Ingeniería de variables | Crear calendario, desfases 1, 2 y 7, y media previa de siete jornadas mediante shift(1). | Seis variables del modelo final. Las primeras siete jornadas proporcionan contexto. |

## 2. Investigación predictiva y revisión metodológica

| Bloque | Decisión y justificación | Resultado / evidencia |
|---|---|---|
| División temporal | Reservar 207 jornadas para entrenamiento, 45 para validación y 45 para TEST. | No se mezclan aleatoriamente las fechas. TEST se consultó durante el desarrollo: evaluación retrospectiva, no independiente. |
| Comparación inicial | Última jornada, media de siete jornadas, regresión lineal, Random Forest y MLP. | RF inicial: MAE de validación 11.411,18 £; MLP no superó las alternativas sencillas. |
| Variables comerciales | Investigar Country y otros indicadores históricos de actividad mediante un RF de 18 variables. | MAE de validación 11.900,37 £; se conservan los seis predictores iniciales sin afirmar que las variables adicionales sean individualmente inútiles. |
| Hiperparámetros | GridSearchCV con TimeSeriesSplit de cuatro particiones, 18 configuraciones por conjunto de variables. | 144 ajustes de validación cruzada, más reajustes; las configuraciones seleccionadas no mejoraron el MAE externo. |
| Diagnóstico | El RF estático inicial empeoró en TEST. Comparar medias, cuartiles y distribución. | Ingreso medio: 26.374,29 £ en entrenamiento y 53.699,44 £ en TEST. Cambio de distribución observado, sin atribuirlo causalmente a Navidad. |
| Modelos adaptativos | Comparar RF expansivo, móvil de 90 jornadas e híbrido de residuos. Simular predicción y actualización en orden temporal. | RF expansivo: MAE 11.104,72 £ en validación y 12.508,05 £ en TEST retrospectivo. |
| Comparador actualizado | Entrenar RF estático con entrenamiento y validación al inicio de TEST. | MAE 14.245,70 £ frente a 12.508,05 £ del expansivo; mejora observada del 12,20 %. |

## 3. Valor empresarial y explicabilidad

| Bloque | Decisión y justificación | Resultado / evidencia |
|---|---|---|
| Métricas financieras | Añadir WAPE y sesgo (real menos previsto), además de MAE y RMSE. | RF expansivo, TEST: MAE 12.508,05 £, RMSE 16.993,68 £, WAPE 23,29 %, sesgo +6.107,46 £. |
| Alertas | Comparar umbral fijo (19.131,06 £) con percentil 25 de las 30 jornadas previas. Separar objetivo empresarial configurable de umbral histórico. | TEST adaptativo: 6 alertas correctas, 1 falsa alarma, 1 riesgo no detectado y 37 jornadas normales identificadas. |
| Costes | Simular el coste de una falsa alarma y de una omisión. | Con 200 £ y 1.000 £ respectivamente: 7.000 £ frente a 1.200 £; reducción hipotética de 82,86 %. No son ahorros reales. |
| Explicabilidad | Importancia interna, permutación y SHAP; añadir explicación del ajuste final con 297 observaciones. | MediaAnterior7 (36,83 %), DiaSemana (25,08 %) y Mes (16,31 %) dominan la importancia interna. SHAP para 09/12/2011: contribución de MediaAnterior7 +15.548,83 £. No implica causalidad. |
| Previsión demostrativa | Ajustar con información disponible hasta 08/12/2011. | Previsión 09/12/2011: 56.911,66 £; umbral 48.880,65 £; sin alerta adaptativa. Ingreso real completo no confirmado. |

## 4. Aplicación y comprobaciones

| Bloque | Decisión y justificación | Resultado / evidencia |
|---|---|---|
| Financial Intelligence 2.0 | Actualizar previsión y seguimiento; mantener análisis comercial; añadir alertas, simulador económico y monitorización histórica. | Seis secciones y diez CSV activos reconocidos en pantalla. |
| Pruebas v2 | Cambiar objetivo, costes, tolerancia WAPE y periodo de evaluación. | El usuario confirmó las cuatro pruebas funcionales. |
| Financial Intelligence 3.0 | Añadir generador bajo demanda con Excel/CSV, validación del histórico y fecha de cierre; preservar las secciones previas. | Siete secciones; no existe ingesta en directo ni reentrenamiento automático. |
| Prueba v3, 09/12/2011 | Cierre 08/12/2011, objetivo simulado 30.000 £. | Coincide con Colab: 304 jornadas completas, 297 observaciones y 56.911,66 £. |
| Prueba v3, 08/12/2011 | Cierre 07/12/2011, objetivo simulado 100.000 £. | 303 jornadas completas, 296 observaciones, previsión 61.869,85 £; alerta de incumplimiento del objetivo. Real: 81.294,33 £; error absoluto 19.424,48 £. |
| Consolidación | Retirar bloques obsoletos, distinguir experimentos, añadir explicabilidad final y comprobaciones. | El usuario ejecutó el notebook consolidado y obtuvo «Controles superados», con 45 jornadas por periodo y los MAE esperados. |

## 5. Cierre y alcance

La versión consolidada y el README recogen las correcciones de orientación empresarial, evaluación temporal, explicación de variables, métricas y valor potencial. El despliegue real se describe de forma conceptual: ingesta batch al cierre, reentrenamiento tras confirmar nuevos ingresos, registro de predicciones y versiones, monitorización de errores y cambios de distribución, revisión humana y evaluación independiente antes de actualizar modelos.

**Limitaciones abiertas:** histórico de aproximadamente un año, datos antiguos, posible incertidumbre de duplicados y cierre, calendario operativo incompleto, falta de promociones y costes reales, sesgo de infraestimación, pocas jornadas de riesgo, TEST consultado previamente y ausencia de validación prospectiva. Las pruebas funcionales acreditan los casos históricos comprobados; no prueban la fiabilidad en otra empresa.

**Pendiente administrativo al cierre de esta bitácora:** reunir archivos definitivos del entorno del usuario, comprobar las rutas, publicar el repositorio y entregar su enlace en el campus. No se afirma que la publicación se haya realizado.
