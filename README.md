# isra9shadow.github.io

Mi portfolio, en pixel art: **https://isra9shadow.github.io**

Sitio estático sin dependencias en el navegador. El contenido está en `contenido/*.json` y dos scripts de Python generan el HTML y los dibujos.

```bash
pip install pillow==12.3.0
python herramientas/generar.py     # contenido -> HTML, sitemap y robots
python herramientas/arte.py        # avatar, gatos e imagen para redes
python herramientas/comprobar.py   # enlaces, encabezados y datos privados
python -m http.server 8000         # verlo en local
```

El PDF del CV sale de imprimir `cv.html` desde Chrome («Guardar como PDF», sin encabezados). Hay que repetirlo si cambia `contenido/cv.json`.

**Añadir un proyecto:** una entrada en `contenido/proyectos.json`. Con el campo `caso` tiene además página propia.
**Añadir una decisión:** una entrada en `contenido/decisiones.json`, con problema, alternativas, decisión, comprobación y límite.

GitHub Pages publica la rama `main` tal cual. Cada cambio se comprueba en GitHub Actions.

## Por qué así

- **HTML generado y guardado en el repositorio**, sin framework: son pocas páginas y cambian poco. Un generador pequeño se entiende entero.
- **Una descarga por página.** El generador mete dentro los dibujos, el script y solo las reglas de `estilo.css` que esa página usa. No hay ficheros sueltos que la caché pueda servir viejos, y `comprobar.py` falla si una página pasa de 14.600 bytes comprimida.
- **Un contorno de 4 px y esquinas de píxel** en todo, con los colores de la escena de portada. Los temas claro y oscuro siguen al sistema.
- **Las animaciones no paran**, salvo si el visitante ha pedido menos movimiento en su dispositivo.
