# Financial Intelligence v4.3 — alertas interactivas y diseño sobrio

## Funcionalidad

- «Alertas financieras» permite probar dos escenarios con botones visibles:
  «Probar alerta activada» y «Probar sin alerta».
- El usuario puede introducir un objetivo mínimo para la jornada y observar
  inmediatamente «ALERTA ACTIVADA» o «SIN ALERTA», la diferencia en GBP y
  un gráfico de ingresos previstos frente al objetivo.
- La previsión se toma del CSV histórico del TFM; **el usuario únicamente
  cambia el objetivo simulado** y no se modifica ni reentrena el modelo.
- El análisis histórico conserva las alternativas de umbral adaptativo o
  umbral hipotético, y permite inspeccionar qué jornadas generaron alertas,
  cuáles fueron correctas y cuáles falsas.
- La portada «Inicio» muestra el estado de la alerta adaptativa en el
  ejemplo histórico y permite acceder a la página de alertas.
- Se retiraron los emojis decorativos de portada, navegación y título.

## Alcance y seguridad

- La aplicación no recibe ventas en directo ni monitoriza transacciones.
  La reacción en pantalla es inmediata al modificar el objetivo o los filtros,
  pero **no se envían notificaciones externas**.
- El estado histórico no debe presentarse como una alarma de una empresa actual.
- Una alerta es una señal de revisión humana, no una recomendación automática
  de reducir gastos o ajustar decisiones.
- Las métricas se recalculan a partir de los datos seleccionados; no se
  modifican los resultados experimentales originales ni el notebook.

## Pruebas necesarias antes de integrar en main

1. Abrir «Inicio» y comprobar que el estado adaptativo coincide con el CSV.
2. Entrar en «Alertas financieras», pulsar ambos botones y verificar que
   el estado cambia de forma visible junto con la comparación gráfica.
3. Editar el objetivo manualmente y probar igualdad exacta al ingreso previsto:
   con la regla estricta `previsto < objetivo` no salta la alerta.
4. Cambiar periodo y tipo de umbral; comprobar la tabla y los recuentos de
   alertas correctas, falsas y omitidas.
5. Revisar contraste visual, tamaños de control y ausencia de iconos
   decorativos, tanto en ordenador como en móvil.
6. Comprobar que «Ajustes» conserva las cuatro herramientas técnicas.

Esta rama no sustituye a la versión publicada ni ha sido validada todavía
mediante ejecución visual de Streamlit.
