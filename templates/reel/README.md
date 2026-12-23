# Plantilla de Reel (sin cara)

Reel vertical 1080x1920, ~19 s, 25 fps, con audio silencioso (requerido por algunas redes).

Escenas: 1) gancho (0-3,5 s) · 2) chat animado "Chat con tu IA" con el prompt tipeándose y la respuesta línea por línea, marcado "Ejemplo" (3,5-15,5 s) · 3) cierre con oferta y neuronda.com.ar (15,5-19 s).

Para un Reel nuevo: copiar reel_ejemplo.html, cambiar textos del gancho, la constante Q (prompt), el array A (respuesta de ejemplo, máx. 6 líneas) y el cierre. Las rutas de fuentes apuntan a woff2 locales (Sora 700, Figtree 400/600/700 de @fontsource): ajustarlas.

Render: `python3 render.py /ruta/reel.html /ruta/salida.mp4 19` (necesita playwright + Chrome + ffmpeg).
No usar logos ni la interfaz de ChatGPT/Claude/Gemini: la interfaz es genérica ("Chat con tu IA").

## Variante "Oficina de agentes"
oficina_agentes.html: oficina con 6 agentes (caja, cobranzas, facturación, costos, presupuesto, reportes) con globos de estado y cierre a Neuronda Controlling. Para variar: cambiar agentes, mensajes (array A) y cierre. Usarla como formato recurrente, sin repetir los mismos mensajes.

## Música
render.py genera una pista original con music.py (sin samples de terceros) y la mezcla. Estilo por defecto: "energia" (elegido el 23/12/2026; 116 bpm, ritmo tipo publicidad). Uso: python3 render.py <html> <mp4> 19 <semilla>. Cambiá la semilla (1, 2, 3…) para variar la progresión entre Reels. Otros estilos disponibles en music.py: piano, minimal.
