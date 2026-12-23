# Financial Intelligence | TFM de Data Science con IA

> **Versión de la aplicación:** este README de la rama principal documenta el prototipo original y conserva capturas de la versión 3. La interfaz simplificada **Financial Intelligence 5.0** (Inicio, Previsiones, Análisis financiero y Alertas financieras) y su documentación actualizada están disponibles en [la rama 5.0](https://github.com/yerai61995-commits/TFM-Prediccion-Ingresos/blob/mejora-finanzas-v50-simplificada-20261222/README.md). Las capturas actuales aún están pendientes de incorporarse al repositorio. No confundir las dos versiones.

**Proyecto 1 — Modelización Predictiva y Métricas de Negocio**

**Centro de formación:** The Big School  
**Autor:** Yerai Marín Segura  
**Tecnologías:** Python · Pandas · NumPy · Scikit-learn · SHAP · Matplotlib · Plotly · Google Colab · Streamlit · GitHub

Prototipo de previsión de ingresos comerciales y alerta temprana para Finanzas y Control de Gestión de una empresa de comercio electrónico simulada. Los datos son históricos (2010–2011), están expresados en GBP y los resultados no constituyen asesoramiento financiero ni una validación para producción.

---

## 1. Problema empresarial y finalidad

La variabilidad de los ingresos dificulta la planificación financiera a corto plazo. El objetivo es estimar los ingresos netos comerciales de la siguiente jornada operativa, identificar posibles jornadas de ingresos bajos y facilitar la revisión preventiva de la planificación. El usuario es el responsable financiero, quien mantiene la decisión final. El sistema responde a cinco preguntas: cuánto se espera ingresar, qué error histórico tiene la previsión, qué desviaciones se producen, de dónde proceden los ingresos y qué utilidad potencial tienen las alertas. No se predicen beneficios, márgenes ni caja: no se dispone de gastos ni cobros efectivos.

---

## 2. Datos, auditoría y preparación

La fuente es [Online Retail, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail). El archivo `Online Retail.xlsx` contiene 541.909 líneas de transacciones y ocho campos: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID y Country. Las facturas y los productos permiten identificar actividad comercial; las cantidades y precios construyen los ingresos; la fecha permite agrupar la serie; el cliente y el país sirven para el análisis descriptivo y para ensayar variables históricas adicionales.

Se auditaron nulos, cancelaciones, duplicados y operaciones extraordinarias. Se retiraron 5.268 duplicados exactos (una hipótesis de calidad de datos, no una certeza de que fueran transacciones erróneas). La regla comercial final conserva cantidades con signo y precios positivos, excluye AMAZONFEE, BANK CHARGES y CRUK, mantiene descuentos y devoluciones y no elimina registros por carecer de CustomerID. Los portes se excluyen únicamente del ranking de productos, no del total. El importe de cada línea es Quantity × UnitPrice; la suma por fecha constituye la variable objetivo.

| Etapa | Registros |
|---|---:|
| Líneas originales | 541.909 |
| Tras deduplicar | 536.641 |
| Líneas comerciales seleccionadas | 534.042 |
| Jornadas comerciales registradas | 305 |
| Jornadas tras excluir el último día potencialmente incompleto | 304 |
| Observaciones con variables históricas disponibles | 297 |

La última fecha (09/12/2011) termina aproximadamente al mediodía y se excluye de la serie de entrenamiento por posible falta de cobertura. Los días sin registros no se imputan como ingresos cero porque se desconoce si hubo cierre o falta de información. Las primeras siete jornadas aportan contexto para las variables históricas, pero no son observaciones de entrenamiento con todas las variables disponibles.

El análisis comercial comprende 9.984.760,64 £ de ingresos netos históricos, 23.710 documentos de factura (incluidas cancelaciones) y 4.371 clientes identificados. Reino Unido concentra el 84,39 % del ingreso, un indicador descriptivo de concentración comercial, no de riesgo causal. Estos indicadores descriptivos comprenden el conjunto comercial completo, incluida la última jornada registrada.

---

## 3. Modelización y estrategia de evaluación

Se trata de una regresión sobre una serie temporal: la variable objetivo es un importe numérico diario. Se utilizan seis variables predictoras disponibles antes de la jornada: día de semana, mes, ingresos de las jornadas anteriores 1, 2 y 7 y media de las siete anteriores. Las variables desplazadas y la media con `shift(1)` evitan usar el ingreso de la jornada que se predice. Las jornadas se refieren a registros operativos, no necesariamente a días naturales consecutivos.

La partición es cronológica: 207 observaciones de entrenamiento, 45 de validación y 45 de TEST. No se barajan fechas. Se evalúan predicciones de un paso, utilizando los ingresos anteriores cuando ya se conocen. TEST fue consultado durante el desarrollo y las mejoras posteriores son exploratorias: no es una evaluación independiente intacta.

Los modelos de referencia son la última jornada y la media de siete jornadas. Se comparan con regresión lineal, Random Forest y una red neuronal MLP con escalado en pipeline. La regresión lineal aporta una referencia paramétrica; Random Forest permite captar relaciones no lineales; la MLP explora una alternativa de mayor complejidad con un histórico reducido.

| Modelo inicial | MAE en validación (£) |
|---|---:|
| Última jornada | 19.185,50 |
| Media de siete jornadas | 13.772,16 |
| Regresión lineal | 12.944,99 |
| Random Forest (6 variables) | 11.411,18 |
| MLP | 16.934,46 |
| Random Forest comercial (18 variables) | 11.900,37 |

Se investigaron doce variables comerciales adicionales: valores previos y medias de siete jornadas para número de facturas, productos distintos, unidades netas, clientes identificados e ingresos de Reino Unido y otros países. El modelo ampliado no mejoró el MAE con las configuraciones ensayadas. Country se mantiene para el análisis comercial; este experimento no demuestra que el país o cada variable adicional sean inútiles por separado.

Se realizó GridSearchCV con cuatro divisiones TimeSeriesSplit dentro de entrenamiento, explorando profundidad máxima (3, 5, sin límite), mínimo de muestras por hoja (2, 3, 5) y proporción de variables candidatas (1,0 y 0,7), con 100 árboles: 18 configuraciones por conjunto y 144 ajustes de validación cruzada en total, además de los reajustes finales. El RF original optimizado obtuvo un MAE de 11.485,42 £ y el comercial optimizado 12.572,62 £ en validación externa. No mejoraron las configuraciones iniciales. Se conserva RF con 100 árboles, profundidad 5, mínimo de 3 muestras por hoja, max_features=1,0 y random_state=42.

---

## 4. Diagnóstico y adaptación temporal

En TEST el RF inicial elevó su MAE hasta 18.881,76 £ frente a 14.039,75 £ de la media de siete jornadas. Los ingresos medios aumentaron de 26.374,29 £ en entrenamiento a 38.080,00 £ en validación y 53.699,44 £ en TEST. Se observa un cambio de distribución del objetivo; no se puede demostrar estacionalidad anual ni su causa con este histórico. Los árboles tienen dificultades para extrapolar fuera del rango aprendido.

Se compararon tres estrategias adaptativas mediante simulación walk-forward: ventana expansiva, ventana móvil de 90 jornadas y modelo híbrido que aprende residuos respecto a la media de siete jornadas. La ventana expansiva incorpora cada observación después de predecirla y conocer su resultado real. La móvil restringe el entrenamiento al histórico reciente; la híbrida aprende ajustes a la referencia. Los valores de las ventanas son elecciones experimentales.

| Modelo | MAE validación (£) | RMSE validación (£) |
|---|---:|---:|
| Media de siete jornadas | 13.772,16 | 18.901,28 |
| RF expansivo | 11.104,72 | 16.828,36 |
| RF móvil | 12.173,05 | 17.660,59 |
| RF híbrido | 13.900,88 | 18.632,90 |

Se seleccionó el RF expansivo como candidato del prototipo por su menor MAE y RMSE en validación entre estas alternativas. La decisión y la posterior evaluación son exploratorias porque se conocía el comportamiento de TEST.

---

## 5. Resultados predictivos y métricas financieras

| Modelo | MAE TEST (£) | RMSE TEST (£) | WAPE TEST | Sesgo medio (£) |
|---|---:|---:|---:|---:|
| Media de siete jornadas | 14.039,75 | 18.763,70 | 26,15 % | 2.802,70 |
| RF inicial | 18.881,76 | 23.730,22 | 35,16 % | 18.352,90 |
| RF estático actualizado al inicio de TEST | 14.245,70 | 18.590,05 | 26,53 % | 11.039,68 |
| RF expansivo | 12.508,05 | 16.993,68 | 23,29 % | 6.107,46 |

MAE mide el error absoluto medio en libras; RMSE penaliza más los errores grandes; WAPE divide la suma de errores absolutos por la suma de ingresos reales absolutos; el sesgo medio es ingreso real menos previsto y revela infraestimación cuando es positivo. El RF expansivo reduce el MAE un 10,91 % frente a la media de siete jornadas y un 12,20 % frente al RF estático actualizado en TEST retrospectivo. El sesgo permanece positivo y la desviación acumulada alcanza 274.835,68 £: la herramienta no debe interpretarse como una garantía de ingresos ni como una estimación contable. La reducción del error no constituye un ahorro monetario demostrado.

---

## 6. Explicabilidad

Se aplican importancia interna de Random Forest, importancia por permutación en validación y SHAP. En el RF inicial, DiaSemana fue la variable con mayor importancia interna (44,21 %); la permutación de esta variable incrementó el MAE aproximadamente 3.965,72 £, y la de MediaAnterior7, 1.151,33 £. Las dos técnicas reflejan dependencia predictiva y pueden verse afectadas por variables correlacionadas: no identifican relaciones causales. Los desfases históricos representan información disponible antes de predecir.

El notebook consolidado incorpora además la importancia interna del RF final entrenado con 297 observaciones y una explicación SHAP de la previsión del 09/12/2011. SHAP descompone la estimación en un valor base y contribuciones con signo, en GBP; el notebook comprueba que su suma reproduce el pronóstico. La explicación se refiere a esa jornada, no a todos los días ni a todos los modelos entrenados durante la simulación expansiva.

### Importancia interna del modelo definitivo

| Variable | Importancia relativa |
|---|---:|
| `MediaAnterior7` | 36,83 % |
| `DiaSemana` | 25,08 % |
| `Mes` | 16,31 % |
| `IngresoAnterior2` | 8,96 % |
| `IngresoAnterior7` | 7,73 % |
| `IngresoAnterior1` | 5,08 % |

La media de las siete jornadas anteriores es la variable de mayor importancia interna del modelo final, seguida del día de la semana y del mes. Las tres reúnen aproximadamente el 78,22 % de la importancia relativa. El cambio respecto al ranking del modelo inicial refleja que se trata de un ajuste distinto, con un histórico más amplio. No significa que estas variables causen ese porcentaje de los ingresos ni que tengan la misma importancia en otras empresas. Los porcentajes pueden no sumar exactamente 100 % debido al redondeo.

### Explicación SHAP de la previsión del 09/12/2011

| Variable | Valor de entrada | Contribución SHAP (£) |
|---|---:|---:|
| `DiaSemana` | 4 (viernes) | +1.319,53 |
| `Mes` | 12 (diciembre) | +6.501,80 |
| `IngresoAnterior1` | 81.294,33 | +674,18 |
| `IngresoAnterior2` | 74.937,61 | +972,06 |
| `IngresoAnterior7` | 51.282,33 | −512,86 |
| `MediaAnterior7` | 61.585,36 | +15.548,83 |

La media reciente es también la mayor contribución positiva en esta predicción individual. El mes de diciembre aporta 6.501,80 £ respecto al valor de referencia de SHAP; ello no demuestra un efecto causal de la campaña navideña. El ingreso de siete jornadas atrás aporta una corrección negativa de 512,86 £. Los otros desfases y el día de la semana contribuyen positivamente.

Con los valores redondeados mostrados, la suma de las contribuciones es de aproximadamente 24.503,54 £ y el valor base implícito es de aproximadamente 32.408,12 £. Su suma reproduce los 56.911,66 £ de la previsión. El notebook verifica esta identidad con los valores sin redondear.

**Lectura para Finanzas:** la previsión está especialmente influida por los ingresos recientes y por el calendario. Ante cambios bruscos de actividad, conviene revisar la calidad del histórico y contrastar la estimación con información sobre campañas, cierres y acontecimientos excepcionales que el modelo no conoce.

El notebook genera las siguientes figuras y sus respectivos CSV.

![Importancia interna del modelo final](figuras_finales/importancia_modelo_final.png)

![Explicación SHAP de la previsión](figuras_finales/shap_prevision_final.png)

---

## 7. Alertas y valor empresarial

El umbral inicial de 19.131,06 £ (percentil 25 de entrenamiento) se volvió poco representativo del crecimiento de los ingresos. Se distingue entre un objetivo financiero configurable, decidido por el usuario, y una alerta adaptativa que utiliza el percentil 25 de las 30 jornadas anteriores, excluida la actual. La segunda identifica ingresos bajos relativos al histórico; no representa un objetivo presupuestario ni un umbral de liquidez.

| RF expansivo con umbral adaptativo | Validación | TEST retrospectivo |
|---|---:|---:|
| Jornadas de ingresos bajos | 7 | 7 |
| Alertas correctas | 6 | 6 |
| Falsas alarmas | 2 | 1 |
| Riesgos no detectados | 1 | 1 |
| Precisión | 75,00 % | 85,71 % |
| Sensibilidad | 85,71 % | 85,71 % |
| F1 | 0,80 | 0,86 |

La precisión mide la proporción de alertas correctas entre las emitidas; la sensibilidad, la proporción de riesgos reales detectados; F1 combina ambas. La media de siete jornadas no emite alertas con este criterio en los dos periodos, por lo que su precisión es matemáticamente indefinida (el notebook usa cero por convención). Se detectaron seis de siete riesgos en TEST frente a cero del método de referencia. La muestra positiva es reducida y no permite extrapolar estos porcentajes a futuros periodos.

Se simula el coste mediante falsas alarmas × coste de revisión innecesaria + riesgos no detectados × coste de omisión. Con una falsa alarma valorada hipotéticamente en 200 £ y una omisión en 1.000 £, el coste en TEST sería 7.000 £ para la media y 1.200 £ para RF expansivo, una reducción simulada de 5.800 £ (82,86 %). No son costes ni ahorros reales observados; no se incluyen costes de implantación o mantenimiento. Ante una alerta, Finanzas revisaría el histórico, las causas y la planificación antes de actuar; no se propone recortar gastos automáticamente.

---

## 8. Prototipo y previsión demostrativa

Financial Intelligence 3.0 es una aplicación Streamlit con previsión, seguimiento, análisis comercial, alertas, simulador económico, monitorización histórica y generador de previsiones bajo demanda. Usa pandas y NumPy para procesamiento, scikit-learn para modelado, SHAP para explicación y Matplotlib/Plotly para visualización. El generador acepta transacciones con la estructura Online Retail o ingresos diarios (`Fecha`, `IngresoComercial`), valida el histórico, calcula variables y entrena el modelo al solicitar una predicción. Requiere al menos 37 jornadas completas por criterio técnico, no como garantía de precisión. El usuario debe confirmar el cierre y especificar la siguiente jornada operativa. No existe ingesta automática ni integración con sistemas de ventas.

Con datos hasta 08/12/2011, el ajuste final usa las 297 observaciones y estima 56.911,66 £ para el 09/12/2011, frente a 61.585,36 £ de la media de siete jornadas. El umbral adaptativo es 48.880,65 £ y la desviación prevista respecto al umbral es +8.031,01 £, sin alerta por ese criterio. El resultado real completo de esa jornada no está confirmado. No se trata de una predicción actual.

Pruebas funcionales en Streamlit: los filtros, objetivos y costes simulados responden a cambios; el generador reprodujo las cifras de Colab para 09/12/2011 y, al cambiar el cierre al 07/12/2011, produjo 61.869,85 £ para 08/12/2011 con 296 observaciones. El ingreso real de esta última jornada fue 81.294,33 £; el error absoluto es 19.424,48 £. Estas pruebas verifican el comportamiento funcional en casos históricos, no la validez independiente ni la generalización a otra empresa.

### Evidencia de las pruebas funcionales

![Generador de previsiones, versión 3](visualizaciones/generador_v3.png)

![Predicción histórica del 9 de diciembre](visualizaciones/prueba_09_diciembre_v3.png)

![Predicción histórica del 8 de diciembre y alerta por objetivo](visualizaciones/prueba_08_diciembre_v3.png)

---

## 9. Pipeline del sistema

```mermaid
flowchart TD
    A[Online Retail / histórico compatible] --> B[Auditoría, limpieza y agregación por fecha]
    B --> C[Variables de calendario y desfases históricos]
    B --> D[Análisis comercial]
    C --> E[Partición cronológica y modelos de referencia]
    E --> F[Comparación, optimización y diagnóstico]
    F --> G[Random Forest expansivo: simulación walk-forward]
    G --> H[Métricas, SHAP y alertas adaptativas]
    H --> I[CSV y visualizaciones]
    D --> I
    I --> J[Streamlit: seguimiento y simulación]
    A --> K[Generador de previsiones bajo demanda]
    K --> J
    J --> L[Revisión y decisión humana de Finanzas]
```

---

## 10. Reproducibilidad y estructura propuesta del repositorio

```text
Financial_Intelligence_TFM/
├── README.md
├── requirements.txt
├── requirements_generador.txt    # dependencias adicionales si se conserva separado
├── .gitignore
├── Proyecto1_Finanzas_consolidado.ipynb
├── app.py
├── motor_previsiones.py
├── generador_ui.py
├── .streamlit/                   # configuración si está disponible
├── data/                         # 10 CSV activos
├── figuras_finales/              # importancia y SHAP: PNG y CSV
├── visualizaciones/              # capturas y otros gráficos finales
└── documentacion/
    └── Bitacora_Proyecto1.md
```

1. Descargar Online Retail desde UCI y situar `Online Retail.xlsx` junto al notebook. No es obligatorio incluir el Excel en GitHub si se incluye el enlace público.
2. Instalar las dependencias (`python -m pip install -r requirements.txt`). El notebook requiere pandas, numpy, openpyxl, matplotlib, scikit-learn y shap; la aplicación requiere además streamlit y plotly. Si las dependencias adicionales se mantienen separadas, ejecutar también `python -m pip install -r requirements_generador.txt`. Registrar las versiones efectivamente utilizadas.
3. Ejecutar el notebook completo en Colab o Jupyter con el Excel accesible. El último bloque comprueba tamaños de los conjuntos, coherencia de las exportaciones y métricas. En la ejecución comunicada por el usuario se obtuvo `Controles superados`.
4. Copiar los seis CSV de `financial_intelligence_v2/` y los cuatro CSV comerciales (`finanzas_paises.csv`, `finanzas_productos.csv`, `finanzas_facturas.csv`, `finanzas_clientes.csv`) de `resultados_finanzas/` dentro de `data/`.
5. Ejecutar `python -m streamlit run app.py` desde la raíz del proyecto. Para reproducir el caso de prueba, cargar el Excel, seleccionar cierre 08/12/2011 y previsión 09/12/2011.

---

## 11. Despliegue conceptual y mejora futura

En un entorno real se propone un proceso batch al cierre de cada jornada: ingesta desde el sistema comercial, validación de esquema, conciliación de importes, calendario operativo y registro de fecha de corte. Un proceso programado generaría las variables y reentrenaría el RF expansivo diariamente tras confirmar el cierre. Las predicciones, el umbral, la versión y la fecha se guardarían y publicarían en un dashboard. Una API o un contenedor Docker sería opcional para desacoplar servicios. El prototipo bajo demanda no implementa ese despliegue.

Una vez conocidos los resultados se monitorizarían MAE, RMSE, WAPE, sesgo, precisión/sensibilidad de alertas, calidad del dato y cambios de distribución del objetivo y de las variables. Una desviación persistente frente a límites acordados con Finanzas activaría revisión humana. Las nuevas variables o modelos se evaluarían con validación temporal y una prueba prospectiva independiente, registrando versiones de datos, código, configuración y artefactos, con posibilidad de volver a la versión anterior. También se estudiaría la incertidumbre de las previsiones y el valor incremental frente a otros métodos sencillos. La implantación requeriría datos nuevos, objetivos y costes reales acordados con la empresa, seguimiento y aceptación operativa.

---

## 12. Conclusiones y limitaciones

El proyecto muestra un proceso completo de investigación y modelización aplicado a una finalidad empresarial. La estrategia expansiva mejora el MAE frente a los métodos comparados en los periodos retrospectivos presentados y las alertas adaptativas ofrecen una capacidad de detección prometedora. Sin embargo, persiste un error relevante, infraestimación, dificultad para anticipar picos y una muestra reducida de riesgos. La cobertura es de aproximadamente un año y no permite contrastar varios ciclos anuales; las decisiones sobre duplicados, cierre y ventanas son hipótesis justificadas; TEST fue consultado durante la investigación. No se dispone de evaluación prospectiva independiente ni de costes reales. Financial Intelligence es un prototipo funcional académico de apoyo a decisiones, no un sistema financiero certificado.


La [bitácora del proyecto](documentacion/Bitacora_Proyecto1.md) registra las decisiones, dificultades y comprobaciones principales.

---

## 13. Referencias

- Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. [DOI: 10.24432/C5BW33](https://doi.org/10.24432/C5BW33). Licencia CC BY 4.0.
- [Python](https://www.python.org/) · [Pandas](https://pandas.pydata.org/) · [NumPy](https://numpy.org/)
- [Scikit-learn](https://scikit-learn.org/) · [SHAP](https://shap.readthedocs.io/)
- [Matplotlib](https://matplotlib.org/) · [Plotly](https://plotly.com/python/) · [Streamlit](https://docs.streamlit.io/)
- [Google Colab](https://colab.research.google.com/) · [GitHub](https://docs.github.com/)

---

**Proyecto académico — Trabajo Fin de Máster de Data Science con Inteligencia Artificial — The Big School.**
