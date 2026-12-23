# Financial Intelligence v4.2 — inicio guiado de uso sencillo

## Criterio de producto

La aplicación está dirigida al departamento financiero de una empresa simulada
con usuarios que no necesitan conocimientos de Python, Machine Learning ni
estadística avanzada. La interfaz principal usa preguntas en lenguaje cotidiano,
botones grandes y una navegación de pocos pasos. La fiabilidad de uso por
personas mayores no se da por probada sin pruebas con usuarios reales.

## Qué cambia

- Nueva página inicial «Inicio», con ingresos netos históricos y una previsión
  demostrativa claramente fechada.
- Cuatro botones: «Ver ingresos», «Ver avisos», «Ver mercados y productos»,
  «Abrir simulador». Cambian de página desde la propia pantalla inicial.
- Glosario básico accesible con palabras sencillas.
- Mayor tamaño de botones y lectura de métricas; contraste mejorado en la barra lateral.
- «⚙️ Ajustes» sigue visible y conserva las cuatro herramientas técnicas.
- El análisis de ingresos ofrece un cargador de Excel claramente visible en el
  contenido, y muestra información comercial agregada si falta el histórico.
- No se cambia el modelo, las predicciones históricas ni las cifras del TFM.

## Prueba necesaria antes de fusionar

1. Abrir la app y comprobar que la pantalla inicial es «Inicio».
2. Pulsar cada botón de la portada y confirmar que cambia a la página correcta.
3. Volver a «Inicio» desde el menú.
4. Comprobar tamaños, contraste y legibilidad en PC y móvil.
5. Cargar Online Retail.xlsx y verificar filtros, ingresos y exportaciones.
6. Comprobar que «Ajustes» conserva la previsión y el generador originales.
7. Si se desea afirmar que sirve para usuarios muy mayores sin experiencia,
   hacer una prueba observada con alguien sin experiencia digital, registrar
   tareas, errores y problemas de comprensión, y corregirlos.

El código está en una rama de desarrollo. No se ha ejecutado Streamlit localmente
ni hecho una prueba de usabilidad formal. No se debe afirmar accesibilidad WCAG
certificada sin auditoría.
