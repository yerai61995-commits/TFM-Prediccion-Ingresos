# Financial Intelligence v5.0 — navegación sencilla para Finanzas

## Objetivo del proyecto
Una empresa encarga una herramienta para estimar ingresos de la siguiente jornada operativa, analizar ingresos históricos, visualizar alertas y probar el posible efecto económico de errores de alerta. La persona responsable de Finanzas utiliza la herramienta sin tener que conocer los algoritmos.

## Cuatro áreas principales

1. **Inicio.** Presenta un resumen histórico, previsión demostrativa, situación de alerta y accesos directos.
2. **Previsiones.** Consulta el ejemplo de 09/12/2011 o carga un histórico Excel/CSV para calcular una previsión nueva mediante el Random Forest original.
3. **Análisis financiero.** Tres opciones dentro de la misma sección:
   - Situación general (indicadores y evolución de ingresos).
   - Evolución y comparaciones (filtros temporales y por mercado).
   - Mercados y productos (análisis comercial por mes y país).
4. **Alertas financieras.** Dos opciones en la misma sección:
   - Comprobar alertas (interacción visual y revisión histórica).
   - Impacto económico (simulador de costes hipotéticos de falsas alarmas y riesgos no detectados).

Se elimina **Ajustes** del menú, de acuerdo con la última indicación recibida. Los módulos de generador, modelo y resultados académicos se conservan; no se ha modificado su entrenamiento ni sus métricas. Las vistas técnicas originales siguen en el código histórico y no aparecen en la navegación normal.

## Comportamiento esperado y pruebas antes de la entrega

- En **Inicio**, pulsar los cuatro botones de acceso y verificar que llevan a la opción correspondiente dentro de una de las cuatro áreas.
- En **Previsiones**, comprobar los valores históricos, modificar el objetivo y validar el cambio del aviso. Generar con Online Retail.xlsx y contrastar el resultado con 56.911,66 GBP para la jornada 09/12/2011.
- En **Análisis financiero**, alternar entre las tres opciones, variar fechas y países y verificar que cambian las métricas y gráficos.
- En **Alertas financieras**, probar alerta activada y sin alerta, cambiar el periodo y revisar las siete alertas históricas del TEST; abrir «Impacto económico» y comprobar los costes simulados.
- Confirmar que no aparece «Ajustes» ni iconos decorativos, y que los títulos y controles son legibles.
- Revisar la interfaz en pantallas pequeñas y comprobar que el uso con teclado resulta posible.

## Limitaciones

Prototipo exploratorio con el histórico UCI Online Retail de 2010–2011 y cifras en GBP. Los ingresos comerciales no equivalen a caja, costes ni beneficios. Las alertas interactivas no emiten notificaciones fuera de la aplicación y no responden a un sistema de ventas en tiempo real. TEST se ha utilizado durante el desarrollo y la evaluación es retrospectiva.

Esta rama es una propuesta de interfaz **pendiente de validación visual y funcional local**. No fusionar a `main` hasta completar esas comprobaciones.
