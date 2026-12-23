# Financial Intelligence | TFM de Data Science con IA

**Proyecto 1 — Modelización Predictiva y Métricas de Negocio**

**Centro de formación:** The Big School  
**Autor:** Yerai Marín Segura  
**Tecnologías:** Python · Pandas · NumPy · Scikit-learn · SHAP · Matplotlib · Plotly · Google Colab · Streamlit · GitHub

Este proyecto nació de una pregunta práctica: si estuviera trabajando para el departamento financiero de una empresa, ¿cómo podría utilizar sus ventas anteriores para estimar los ingresos de la próxima jornada? Mi respuesta fue construir un modelo predictivo y una aplicación que permitiera consultar sus resultados y revisar posibles alertas. Trabajo con datos históricos de comercio electrónico (2010–2011), en libras esterlinas; no es una herramienta conectada a ventas actuales ni un sistema validado para producción.

---

## 1. Problema empresarial y finalidad

Planteé el proyecto como un encargo de una empresa ficticia a su departamento financiero. No quería limitarme a entrenar un algoritmo y presentar un número: la previsión debía servir para anticipar jornadas de ingresos bajos y ayudar a decidir qué revisar. Por eso también incorporé el seguimiento de errores, el análisis comercial y las alertas.

Mi pregunta principal es **cuánto podría ingresar la empresa en la siguiente jornada operativa**. A partir de ahí surgen otras: ¿hasta qué punto puedo confiar en esa cifra?, ¿cuándo debería saltar un aviso?, ¿qué información sobre países, productos y clientes ayuda a comprender los ingresos? La decisión siempre sería de la persona responsable de Finanzas. El histórico no contiene los gastos ni los cobros reales, así que aquí no intento predecir beneficios, márgenes o tesorería.

---

## 2. Datos, auditoría y preparación

Para poder comparar alternativas necesitaba transacciones reales, no números inventados. Elegí [Online Retail, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online+retail). Su archivo `Online Retail.xlsx` tiene **541.909 registros** y ocho campos: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID y Country. Con fecha, cantidades y precios construí los ingresos por jornada. Utilicé las demás columnas para revisar la actividad comercial y estudiar si aportaban información adicional.

La primera dificultad fue decidir qué significaba realmente «ingreso comercial» en estos datos. Revisé nulos, duplicados, devoluciones, cancelaciones y conceptos que no eran ventas habituales. Retiré **5.268 duplicados exactos**, sabiendo que eliminar filas idénticas es una decisión de limpieza, no una prueba de que todas fueran errores. Conservé las cantidades negativas, los descuentos y las devoluciones, porque también afectan al ingreso neto. Mantuve las operaciones sin CustomerID y excluí los códigos AMAZONFEE, BANK CHARGES y CRUK, además de precios no positivos. Solo retiré los portes del ranking de productos, no del total. Para cada línea calculé `Quantity × UnitPrice` y después sumé por jornada.

| Etapa | Registros |
|---|---:|
| Líneas originales | 541.909 |
| Tras deduplicar | 536.641 |
| Líneas comerciales seleccionadas | 534.042 |
| Jornadas comerciales registradas | 305 |
| Jornadas tras excluir el último día potencialmente incompleto | 304 |
| Observaciones con variables históricas disponibles | 297 |

También tomé una decisión importante sobre el calendario. El **09/12/2011** parece incompleto porque el registro termina aproximadamente al mediodía; por prudencia lo excluí de la serie usada para entrenar y evaluar, aunque permanece en el análisis comercial global. Tampoco convertí los días sin registros en ceros: no puedo asegurar que fueran jornadas de actividad sin ingresos. Las primeras siete jornadas sirven para construir variables históricas, por eso no todas las fechas disponibles pueden utilizarse para entrenar.

Después de la limpieza, el análisis descriptivo de todo el histórico comercial sumó **9.984.760,64 £**, con **23.710 documentos de factura** (incluidas cancelaciones) y **4.371 clientes identificados**. Me llamó la atención la concentración en Reino Unido: representa el **84,39 %** del ingreso. Es útil para plantear preguntas de negocio, aunque por sí solo no demuestra un riesgo ni explica sus causas.

---

## 3. Modelización y estrategia de evaluación

Como quiero estimar una cantidad de dinero, enfoqué el problema como una **regresión sobre datos ordenados en el tiempo**. Usé seis variables que se conocen antes de la jornada: día de la semana, mes, ingreso de las jornadas anteriores 1, 2 y 7, y media de las siete jornadas anteriores. Preparé estas últimas con desplazamientos como `shift(1)`, para no introducir por error información del día que estaba intentando predecir. Aquí «jornada» significa día con registros, no necesariamente un día natural consecutivo.

Separé las fechas en **207 jornadas de entrenamiento, 45 de validación y 45 de TEST**. No las mezclé al azar: quería comprobar qué ocurría cuando el sistema debía pronosticar periodos posteriores a los que había visto. En cada predicción de un paso se incorporaban los ingresos anteriores cuando ya eran conocidos. Debo reconocer una limitación: durante la investigación consulté TEST y utilicé lo aprendido para seguir mejorando el sistema. Por eso lo presento como una evaluación retrospectiva exploratoria, no como una prueba independiente intacta.

No empecé directamente con Random Forest. Primero establecí referencias sencillas —la última jornada y la media de siete jornadas— y después probé regresión lineal, Random Forest y una red neuronal MLP con escalado. Compararlos tenía sentido: si un algoritmo complejo no consigue mejorar una media reciente, no aporta valor solo por ser más sofisticado.

| Modelo inicial | MAE en validación (£) |
|---|---:|
| Última jornada | 19.185,50 |
| Media de siete jornadas | 13.772,16 |
| Regresión lineal | 12.944,99 |
| Random Forest (6 variables) | 11.411,18 |
| MLP | 16.934,46 |
| Random Forest comercial (18 variables) | 11.900,37 |

También probé ampliar el modelo con **doce variables comerciales**: información anterior y medias de siete jornadas sobre facturas, productos distintos, unidades netas, clientes identificados e ingresos de Reino Unido frente a otros países. En las configuraciones ensayadas, estas variables no mejoraron el MAE. Decidí no incorporarlas al modelo principal. Esto no significa que `Country` o las demás variables no sirvan para otros análisis; de hecho, las aprovecho para describir la actividad comercial.

Para comprobar si la diferencia se debía a los parámetros realicé una búsqueda con `GridSearchCV` y cuatro divisiones `TimeSeriesSplit` dentro del entrenamiento: profundidad máxima de 3, 5 o sin límite; mínimo de 2, 3 o 5 muestras por hoja; y proporción de variables de 1,0 o 0,7, con 100 árboles. Fueron **18 configuraciones por conjunto y 144 ajustes** de validación cruzada, además de los reajustes finales. El RF original optimizado obtuvo **11.485,42 £ de MAE** y el comercial optimizado **12.572,62 £** en validación externa: ninguno mejoró su configuración inicial. Conservé 100 árboles, profundidad 5, mínimo 3 muestras por hoja, `max_features=1,0` y `random_state=42`.

---

## 4. Diagnóstico y adaptación temporal

Aquí apareció el problema que más cambió el proyecto. El Random Forest inicial parecía competitivo en validación, pero en TEST su MAE subió a **18.881,76 £**, mientras que la media de siete jornadas se quedaba en **14.039,75 £**. Revisé los periodos y observé que el ingreso medio había pasado de **26.374,29 £** en entrenamiento a **38.080,00 £** en validación y **53.699,44 £** en TEST. Había un cambio de distribución que dificultaba las predicciones. Los árboles no extrapolan fácilmente a importes alejados de lo que han aprendido. Con un histórico de aproximadamente un año no puedo atribuir ese cambio a una estacionalidad anual ni asegurar su causa.

En lugar de quedarme con el primer modelo, probé tres maneras de adaptarlo a la evolución temporal: una ventana **expansiva**, otra **móvil de 90 jornadas** y un enfoque **híbrido** que ajusta los errores de la media de siete jornadas. Las comparé mediante una simulación `walk-forward`: predecir una jornada y, cuando ya se conoce su resultado, actualizar la información antes de la siguiente. La ventana móvil usa solo la parte reciente; la expansiva acumula el histórico conocido; la híbrida aprende correcciones a la referencia. Son decisiones experimentales, no configuraciones óptimas universales.

| Modelo | MAE validación (£) | RMSE validación (£) |
|---|---:|---:|
| Media de siete jornadas | 13.772,16 | 18.901,28 |
| RF expansivo | 11.104,72 | 16.828,36 |
| RF móvil | 12.173,05 | 17.660,59 |
| RF híbrido | 13.900,88 | 18.632,90 |

Elegí el **Random Forest expansivo** como candidato final porque fue el que obtuvo menor MAE y RMSE en esa comparación de validación. Es importante explicar el alcance de la decisión: el análisis posterior de TEST ya estaba influido por lo que había observado durante el desarrollo.

---

## 5. Resultados predictivos y métricas financieras

| Modelo | MAE TEST (£) | RMSE TEST (£) | WAPE TEST | Sesgo medio (£) |
|---|---:|---:|---:|---:|
| Media de siete jornadas | 14.039,75 | 18.763,70 | 26,15 % | 2.802,70 |
| RF inicial | 18.881,76 | 23.730,22 | 35,16 % | 18.352,90 |
| RF estático actualizado al inicio de TEST | 14.245,70 | 18.590,05 | 26,53 % | 11.039,68 |
| RF expansivo | 12.508,05 | 16.993,68 | 23,29 % | 6.107,46 |

Para interpretar los resultados no me quedé con una única cifra. **MAE** indica cuánto se equivoca de media la previsión en libras; **RMSE** da más peso a los errores grandes; **WAPE** relaciona los errores absolutos con los ingresos observados; y el **sesgo** indica si, de media, estoy estimando por encima o por debajo de lo real.

En TEST retrospectivo, el modelo expansivo llegó a **12.508,05 £ de MAE** y **23,29 % de WAPE**. Redujo el MAE un **10,91 %** frente a la media de siete jornadas y un **12,20 %** frente al RF estático actualizado al comienzo del periodo. Pero seguía **infraestimando ingresos**: el sesgo fue positivo y la desviación acumulada alcanzó **274.835,68 £**. Esto me impide presentar el sistema como una garantía de ingresos o decir que hemos conseguido un ahorro económico real simplemente por reducir el error.

---

## 6. Explicabilidad

Otra parte que quería entender era **por qué el modelo daba determinadas cifras**. Utilicé importancia interna de Random Forest, importancia por permutación en validación y SHAP. En el modelo inicial, `DiaSemana` concentraba el **44,21 %** de importancia interna; al permutarla, el MAE aumentaba aproximadamente **3.965,72 £**. Al permutar `MediaAnterior7`, aumentaba **1.151,33 £**. Son indicios de dependencia predictiva, no pruebas de causalidad, y pueden verse afectados por variables relacionadas entre sí.

Para la versión final también calculé las importancias del RF entrenado con **297 observaciones** y una explicación SHAP específica de la previsión del **09/12/2011**. SHAP reparte la estimación entre un valor de referencia y contribuciones positivas o negativas en libras. Comprobé en el notebook que, sumándolas sin redondear, se recupera el pronóstico. Esa explicación pertenece a una jornada concreta; no representa todos los modelos reentrenados durante la simulación expansiva.

### Importancia interna del modelo definitivo

| Variable | Importancia relativa |
|---|---:|
| `MediaAnterior7` | 36,83 % |
| `DiaSemana` | 25,08 % |
| `Mes` | 16,31 % |
| `IngresoAnterior2` | 8,96 % |
| `IngresoAnterior7` | 7,73 % |
| `IngresoAnterior1` | 5,08 % |

En el ajuste final, la media de las siete jornadas anteriores aparece como la variable más importante (**36,83 %**), seguida del día de la semana (**25,08 %**) y el mes (**16,31 %**). Juntas suman aproximadamente **78,22 %** de importancia interna. El orden cambia respecto al primer modelo porque también cambia el ajuste y el histórico disponible. No quiere decir que esas variables causen ese porcentaje de los ingresos ni que su efecto vaya a repetirse en otra empresa. Las pequeñas diferencias de suma se deben al redondeo.

### Explicación SHAP de la previsión del 09/12/2011

| Variable | Valor de entrada | Contribución SHAP (£) |
|---|---:|---:|
| `DiaSemana` | 4 (viernes) | +1.319,53 |
| `Mes` | 12 (diciembre) | +6.501,80 |
| `IngresoAnterior1` | 81.294,33 | +674,18 |
| `IngresoAnterior2` | 74.937,61 | +972,06 |
| `IngresoAnterior7` | 51.282,33 | −512,86 |
| `MediaAnterior7` | 61.585,36 | +15.548,83 |

En la jornada analizada con SHAP, la **media reciente** aporta la mayor contribución positiva. El mes de diciembre añade **6.501,80 £** respecto a la referencia explicativa; el ingreso de siete jornadas atrás resta **512,86 £**. No puedo afirmar por eso que una campaña navideña causara exactamente esos importes: el cálculo describe el funcionamiento de este modelo y esta predicción.

Con las contribuciones redondeadas de la tabla, la suma es aproximadamente **24.503,54 £**. Al añadir el valor base de unos **32.408,12 £**, se llega a los **56.911,66 £** previstos. En el notebook la comprobación se hace con los valores completos para evitar errores de redondeo.

**Qué significa para Finanzas:** el modelo depende especialmente de los ingresos recientes y del calendario. Si hay una promoción, un cierre o un cambio brusco de actividad, una persona del departamento debería revisar si el histórico sigue siendo representativo. El algoritmo no conoce por sí solo esos acontecimientos.

El notebook genera las siguientes figuras y sus respectivos CSV.

![Importancia interna del modelo final](figuras_finales/importancia_modelo_final.png)

![Explicación SHAP de la previsión](figuras_finales/shap_prevision_final.png)

---

## 7. Alertas y valor empresarial

Al principio probé una alerta con un límite fijo de **19.131,06 £**, calculado como percentil 25 del entrenamiento. Cuando los ingresos subieron, ese límite dejó de ser muy útil. Por eso distinguí dos formas de avisar: un **objetivo financiero** que introduce el usuario y un **umbral adaptativo** calculado con el percentil 25 de las **30 jornadas anteriores**, sin incluir la jornada a predecir. El segundo sirve para detectar ingresos relativamente bajos frente al histórico; no es un presupuesto aprobado ni un indicador de liquidez.

| RF expansivo con umbral adaptativo | Validación | TEST retrospectivo |
|---|---:|---:|
| Jornadas de ingresos bajos | 7 | 7 |
| Alertas correctas | 6 | 6 |
| Falsas alarmas | 2 | 1 |
| Riesgos no detectados | 1 | 1 |
| Precisión | 75,00 % | 85,71 % |
| Sensibilidad | 85,71 % | 85,71 % |
| F1 | 0,80 | 0,86 |

Aquí tuve que diferenciar entre una alerta útil y una alerta que solo genera trabajo. La **precisión** indica qué parte de las alertas emitidas fue correcta; la **sensibilidad**, qué parte de los casos de ingreso bajo consiguió detectar; y F1 combina ambas. En el TEST retrospectivo, el sistema expansivo detectó **seis de siete** jornadas de ingresos bajos, mientras que la media de siete jornadas no generó alertas con este criterio. Si un método no emite ninguna alerta, su precisión es matemáticamente indefinida (en el notebook figura como cero por convención). Con solo siete casos positivos, no sería riguroso prometer esa misma tasa para otra empresa.

Quise traducir las alertas a un ejemplo de impacto empresarial, sin inventar costes observados. Simulé **200 £** de coste por falsa alarma y **1.000 £** por un riesgo no detectado. Bajo esos supuestos, en TEST se obtienen **7.000 £** con la media y **1.200 £** con RF expansivo: una diferencia simulada de **5.800 £ (82,86 %)**. No es un ahorro real, porque tampoco conozco los costes de implantación ni los efectos de las decisiones. La utilidad sería ayudar a Finanzas a revisar los casos antes de actuar, no ordenar recortes automáticos.

---

## 8. La aplicación Financial Intelligence 5.0

Para llevar los resultados al departamento financiero preparé una aplicación en **Streamlit**. Mi objetivo fue que una persona pudiera consultar las previsiones y las alertas sin tener que ejecutar Python ni entender todos los detalles del modelo.

Después de probar una interfaz con demasiadas páginas, la organicé en **cuatro apartados**:

1. **Inicio**: cifras de referencia, previsión histórica y accesos rápidos.
2. **Previsiones**: consultar el ejemplo o cargar un Excel/CSV para calcular una nueva previsión.
3. **Análisis financiero**: situación general, evolución de ingresos, comparativas por periodo y análisis de mercados, productos y clientes.
4. **Alertas financieras**: avisos interactivos, seguimiento de episodios históricos y simulador de impacto económico.

Elegí mantener fuera del menú los controles técnicos que no necesita un empleado para consultar ingresos. El generador permite cargar transacciones en formato Online Retail o una serie de ingresos diarios (`Fecha`, `IngresoComercial`), exige al menos **37 jornadas completas** para preparar las variables y pide confirmar el último cierre. Para explorar todos los filtros comerciales de este ejemplo hay que cargar el Excel original; los indicadores agregados permanecen accesibles sin él.

La demostración más clara utiliza las ventas registradas hasta el **08/12/2011**. El sistema estima **56.911,66 £** para el **09/12/2011**, frente a **61.585,36 £** de la media de siete jornadas. El umbral adaptativo es de **48.880,65 £**, así que la previsión se sitúa **8.031,01 £** por encima y no activa la alerta adaptativa. Es una predicción histórica, no una previsión de hoy.

Durante las pruebas también comprobé los cambios de objetivo y de costes simulados. Al retroceder el cierre al **07/12/2011**, el generador estimó **61.869,85 £** para el **08/12/2011** con **296 observaciones**; el valor real fue **81.294,33 £**, con un error absoluto de **19.424,48 £**. Esto me recuerda que la interfaz puede funcionar correctamente y, aun así, el modelo puede equivocarse de forma importante.

**Dónde consultar la versión de interfaz 5.0:** [rama de Financial Intelligence 5.0](https://github.com/yerai61995-commits/TFM-Prediccion-Ingresos/tree/mejora-finanzas-v50-simplificada-20261222). Es una versión de desarrollo probada visualmente, separada de `main`.

### Capturas de Financial Intelligence 5.0

Estas imágenes corresponden a las pruebas realizadas con la interfaz simplificada de cuatro apartados el 22/12/2026. Se utilizan datos históricos de UCI Online Retail (2010–2011) y no ventas en tiempo real.

**Inicio: resumen financiero y navegación sencilla.**

![Inicio de Financial Intelligence 5.0](visualizaciones/inicio_v50.webp)

**Previsión histórica del 09/12/2011.** El sistema estima 56.911,66 £ usando información conocida hasta el 08/12/2011.

![Previsión histórica de Financial Intelligence 5.0](visualizaciones/prevision_ejemplo_v50.webp)

**Nueva previsión calculada con el archivo histórico.** El objetivo financiero simulado se puede modificar para comprobar si se genera una alerta.

![Nueva previsión en Financial Intelligence 5.0](visualizaciones/prevision_generada_v50.webp)

**Análisis financiero.** Se pueden consultar ingresos, comparaciones y desgloses por mercados, productos y clientes; para todos los filtros comerciales hay que cargar el Excel original.

![Análisis financiero interactivo de Financial Intelligence 5.0](visualizaciones/analisis_financiero_v50.webp)

**Alertas financieras.** Revisión interactiva de avisos y de jornadas históricas de riesgo.

![Exploración de alertas de Financial Intelligence 5.0](visualizaciones/alertas_v50.webp)

**Simulador económico.** Los costes modificables son hipótesis, no ahorros ni pérdidas reales demostradas.

![Simulador económico de Financial Intelligence 5.0](visualizaciones/simulador_v50.webp)

Los gráficos científicos de importancia de variables y SHAP del apartado 6 se conservan como evidencia del modelo predictivo.

---

## 9. Cómo se conectan las partes del sistema

Este esquema resume el recorrido que seguí desde las transacciones originales hasta las previsiones que puede consultar Finanzas. Lo incluyo porque ayuda a ver dónde se limpian los datos, dónde se evalúa el modelo y dónde comienza la interpretación humana.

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

## 10. Cómo reproducir el trabajo

Para que otra persona pueda revisar mis decisiones, dejo el notebook, el código, los archivos de resultados y las figuras organizados por partes. La estructura principal que utilizo es la siguiente:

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

1. Descarga [Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail) de UCI y coloca `Online Retail.xlsx` junto al notebook. No incluyo el Excel en GitHub porque la fuente pública ya está enlazada.

---

## 11. Despliegue conceptual y mejora futura

Si tuviera que desplegar esto en una empresa, no bastaría con abrir Streamlit y pulsar «Predecir». Plantearía un proceso por lotes al terminar cada jornada: extraer los datos comerciales, revisar formatos e importes, confirmar que el cierre está completo y aplicar las mismas reglas de limpieza. Después se calcularían las variables y se reentrenaría el modelo expansivo con el histórico disponible. Guardaría cada previsión con su fecha, umbral y versión para mostrarla en el panel. Una API o un contenedor Docker podrían incorporarse si fuese necesario separar componentes. **El prototipo actual no implementa esa integración.**

Tras cada jornada compararía la previsión con el ingreso real y vigilaría **MAE, RMSE, WAPE, sesgo**, calidad del dato, tasas de alertas y posibles cambios de distribución (`data drift`). Si los errores empeoran de forma persistente, revisaría los datos con Finanzas antes de actualizar nada. Cualquier modelo o variable nueva debería compararse con una prueba temporal independiente y registrarse con versiones de datos, código y artefactos, de modo que fuera posible volver atrás. También estudiaría incorporar intervalos de incertidumbre. Para justificar el uso real necesitaríamos datos recientes, objetivos y costes acordados con la empresa y una validación prospectiva.

---

## 12. Conclusiones y limitaciones

Lo más importante que me llevo de este proyecto es que **entrenar un modelo no basta para resolver un problema de negocio**. El primer Random Forest no generalizó como esperaba al cambiar los ingresos; estudiar ese fallo me llevó a comparar estrategias adaptativas y a comprobar que un método sencillo puede ser una referencia muy exigente. El RF expansivo acabó ofreciendo un MAE retrospectivo menor, y las alertas aportaron una manera concreta de discutir posibles decisiones con Finanzas.

También he visto claramente los límites del trabajo: sigue habiendo errores importantes e infraestimación; el histórico cubre aproximadamente un año; las decisiones sobre duplicados, ventanas y fechas son hipótesis justificadas; TEST se consultó durante la investigación; y no cuento con una validación prospectiva independiente ni con costes reales. Por eso presento Financial Intelligence como **un prototipo académico de apoyo al análisis financiero**, no como una herramienta terminada para dirigir las finanzas de una empresa.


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
