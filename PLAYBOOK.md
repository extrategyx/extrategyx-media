# Playbook viral de Princesa – Extrategyx 🐶

Manual vivo: se actualiza después de cada video y de cada prueba A/B.
Regla de oro: **mantener la fórmula viral y cambiar UNA sola variable por prueba.** Calidad antes que cantidad.

Meta: videos de más de 1.000.000 de vistas y una comunidad que conecte con Princesa, con el aprendizaje de negocios y con Extrategyx.

---

## 1. Fórmula base (no negociable)
1. **Gancho en el primer fotograma:** titular grande y fijo + movimiento (también sirve de portada).
2. **Pregunta cotidiana + respuesta que va contra lo esperado** ("No es casualidad", "No es por los $100").
3. **Giro a la mitad:** "Y lo PEOR…" / "Pero al fondo…".
4. **Explicación visual:** escena nueva cada 2–4 s, cámara siempre en movimiento.
5. **Aplicación para negocios:** "¿Tienes un negocio? Haz esto…".
6. **Cierre de comunidad** (ver sección 3) + "Dato…" que conecte con el inicio (loop).
7. **Subtítulos** en el tercio superior, 2–4 palabras, palabra clave en blanco y en negrita, la del gancho en amarillo.
8. **Duración objetivo:** 35–45 s (en prueba). Guion de ~100–110 palabras.

## 2. Personaje y estilo
- **Princesa:** pitbull gris azulada, pecho y patas blancas, ojitos tiernos color miel, collar rosado con "CEO". Archivos: `princesa_svg.py` → PNG.
- **Sin movimiento de boca** al hablar (distrae). Comportamiento de perrita: parpadeo, cabeza ladeada al "pensar", orejas paradas en el giro, saltito en el cierre.
- **Cola:** se mueve solo a ratos (~1,5 s cada 7 s) y en el cierre. Nunca todo el tiempo.
- **Personaje secundario:** el dueño de Extrategyx (avatar amable, sin look de gánster), solo cuando la historia necesite dos personajes.
- **Paleta base (A):** azul noche #0B1E3F / #1E4FA3, acentos amarillo #FFD23F y rojo #E63946; escenas de tienda en tonos cálidos con sombra superior para el subtítulo.

## 2b. Coherencia de marca en el perfil (grid)
- Fondo SIEMPRE en la paleta azul noche de la marca (nada de fondos beige o claros). Los cálidos solo como acentos.
- **Plantilla única de portada:** fondo azul, titular de 2 líneas (línea 1 amarilla, línea 2 blanca), Princesa abajo a la izquierda y el objeto del tema a la derecha. Todo el texto dentro de la zona central segura, porque el grid recorta las portadas.
- **Ritmo por filas de 3:** cada serie tiene un color de acento (Psicología del consumidor = amarillo, Marcas por dentro = rosado, Errores de negocio = rojo, Trucos = verde), siempre sobre la misma base azul.
- **Las pruebas de color van como reels de prueba** (solo los ven no seguidores), para no ensuciar el grid.

## 2c. Temas basados en búsquedas reales
- Fuente: Answer Socrates (answersocrates.com; gratis, 3 búsquedas al día; usa Google Suggest, People Also Ask y Trends), AlsoAsked, autocompletado de YouTube y "Otras preguntas de los usuarios" de Google. País Colombia, idioma español.
- **Título de YouTube = la pregunta exacta que la gente busca** (por ejemplo "¿Por qué el supermercado pone la leche al fondo?"), y en la descripción, variantes de la pregunta.
- **Instagram:** gancho emocional en la línea 1 + la palabra clave buscada en el texto (Instagram también funciona como buscador).

## 3. Cierre de comunidad (desde el video #3)
Los últimos 3–5 s piden una interacción concreta y repetible:
- **Ritual de marca:** "Si aprendiste algo, comenta 🐾 y Princesa te responde."
- **Pregunta personal:** "¿Cuántas cosas compraste la última vez que fuiste por leche?"
- **Votación de la serie:** "¿Qué analizo mañana: A o B?" (con un comentario fijado que tenga la encuesta).
- **Responder comentarios** como Princesa en las primeras 1–2 horas (el engagement temprano empuja el alcance).

## 4. Voz
| Uso | Voz (ElevenLabs) | voice_id |
|---|---|---|
| Actual (Princesa) | Daniela – Friendly Host | ajOR9IDAaubDK5qtLUqQ |
| Prueba B pendiente | Nathalia (acento colombiano) | tTQzD8U9VSnJgfwC6HbY |
| Prueba C pendiente | Kate 4 – Bright, Friendly | qWWAqFomnJ99VwQLREfT |
| Prueba D pendiente | Valeria (juvenil, reels) | 9oPKasc15pfAbMr7N6Gs |
| Prueba E (#15) | **Princesa (Extrategyx)** – voz diseñada | ujP3SMqizlbLc4bJA3G8 |
Modelo eleven_v4, 1 sola toma (generations_count 1). Números escritos en letras. Si queda lenta, acelerar con ffmpeg `atempo` (gratis) en lugar de regenerar.

## 5. Publicación
- **Alojamiento:** este repositorio → `https://raw.githubusercontent.com/extrategyx/extrategyx-media/main/videos/<archivo>.mp4`
- **Windsor.ai:** Instagram (cuenta 17841437049227790) y YouTube (cuenta 180050). Plan gratis: **1 subida a YouTube por día**.
- **TikTok:** Windsor no acepta enlaces de GitHub (dominio no verificado) → subir a mano o usar Metricool/Buffer.
- **Facebook:** pendiente (cuenta bloqueada).
- **Frecuencia (decisión del dueño):** 2 videos PRINCIPALES al día (mediodía 12:12 p. m. y noche 7:13 p. m.). Publicadora automática + Princesa responde comentarios a la 1:41 p. m. y 9:41 p. m.
- **Cambios de color de fondo:** solo por bloques de 9 videos (una cuadrícula completa) y de forma sutil (por ejemplo azul noche → morado profundo).
- **Horarios iniciales (hipótesis a probar, hora Colombia):** Lun 1–2 p. m. · Mar 8 p. m. · Mié 11 a. m.–1 p. m. · Jue 12–2 p. m. · Vie 7:50–9 p. m. · Sáb tarde · Dom 6–8 p. m. Ajustar con "Horas activas de seguidores" en las estadísticas de Instagram.

- **Buffer** (plan gratis: 3 canales, 10 publicaciones programadas): pensado para TikTok automático y YouTube extra. Pendiente conectar canales.

## 6. Registro de videos
| # | Tema | Duración | Voz | Fondo | Publicado | Vistas | % visto | Compartidos | Guardados | Notas |
|---|---|---|---|---|---|---|---|---|---|---|
| 001 | ¿Por qué $9.900? | 54 s | Daniela | Azul | 10 dic, 3:20 p. m. (IG + YT) | | | | | Primer video, portada sin titular |
| 002 | Leche al fondo | 40 s | Daniela | Azul | 11 dic, 7:50 p. m. (programado) | | | | | Prueba de duración; portada con titular |
| 003 | Café mediano (efecto señuelo) | 37 s | Daniela | Azul | 11 dic mediodía (cola) | | | | | Primer cierre de comunidad. FAVORITO del dueño: objetos concretos + números en pantalla + votación |
| 004 | Netflix portadas (personalización) | 35 s | **Nathalia** | Azul | 12 dic mediodía (cola) | | | | | PRUEBA DE VOZ B (Nathalia vs Daniela) |
| 005 | Quedan solo 2 (escasez) | 40 s | Daniela | Azul | 12 dic noche (cola) | | | | | Control de voz para comparar con el #4 |
| 006 | Juan Valdez inventado (cara de marca) | 38 s | Daniela | Azul | 13 dic mediodía (cola) | | | | | No se dibuja al personaje (marca registrada); cierre: Princesa = cara de Extrategyx |
| 007 | Menú sin signo $ (Cornell, +8%) | 36 s | Daniela | Azul | 13 dic noche (cola) | | | | | Dato con estudio citado |

## 7. Pruebas A/B (una variable a la vez)
| Prueba | A | B | Estado | Ganador |
|---|---|---|---|---|
| Duración | 54 s (#1) | 40 s (#2) | En curso | |
| Gancho | Pregunta | Afirmación impactante | Pendiente | |
| Color de fondo | Azul noche | Cálido (naranja/amarillo) | Pendiente | |
| Voz | Daniela | Nathalia / Kate / Valeria | Pendiente | |
| Protagonismo de Princesa | Esquina en los datos | Grande en todo | Pendiente | |
| Portada | Titular grande | Cara de Princesa sorprendida | Pendiente | |
| Cierre | "Dato…" + Seguir | Pregunta de comunidad + 🐾 | Desde el #3 | |
| Estilo de dibujo | Plano 2D | 2D con más textura/luces | Pendiente | |
Método: la versión B se publica como **reel de prueba** de Instagram (solo para no seguidores) cuando sea posible.

## 8. Costos de referencia
- Voz: ~300–430 créditos de ElevenLabs por video (Starter: 40.000/mes). Transcripción: 0.
- Animación por código: 0 créditos.

## Horarios (actualizado 10 dic 2026)
- Publicación: **12:12** y **18:18** (horas espejo, elegidas por el usuario). Metricool (TikTok) marca picos a las 10 h, 12 h y 18 h todos los días; las 19 h caen. Si algún día se agrega un 3er video: **10:10**.
- Respuestas de Princesa: **13:31** y **21:21**.
- Instagram + 1 YouTube/día → Windsor. TikTok + 2a subida YouTube → Buffer (gratis: máx 10 programados; reponer a medida que se publican).

### 008 – ¿Por qué las tiendas huelen tan rico? (11 dic)
- Voz Daniela, 334 créditos, 41,3 s (atempo 1.06). Fuentes: meta-análisis Journal of Marketing (aroma: +3 % a +15 %), Samsung (tiempo percibido −26 %), Spangenberg 1996.
- Mejoras de animación: ondas de aroma animadas, reloj que se desacelera, íconos que aparecen uno a uno.
- Encuesta: página web en Google vs IA para videos (prueba de interés de temas de servicio).

### 009 – ¿Por qué mi página web no aparece en Google? (11 dic)
- Primer video de la serie "trae clientes" (servicio de páginas web). Voz Daniela, 334 créditos, 42,2 s.
- Fuente: Google Search Central (3 etapas: rastreo, indexación, publicación; rastrear tarda de días a semanas; Google no acepta pagos para posicionar).
- Medir vs curiosidades: ¿menos vistas pero más mensajes/clientes?

## Biblioteca en Google Sheets
- Archivo: "Princesa - Biblioteca de contenido" (ID 1eKs8FdewpStJ4mac1z7ob3sGt-jcHxD_zFpCn3jROoA).
- Pestaña "Videos": una fila por video (fechas por red, estado, vistas, aprendizajes A/B). Pestaña "Banco de temas": ideas con fuente y estado.
- Actualizar con el conector Google Sheets cada vez que se produce un video o llegan estadísticas.

## Canales (11 dic 2026)
- Facebook: Reels vía Metricool, 12:12 y 18:18 (orden 001→). Threads: 1 texto/día 13:13 vía Metricool (tip del video, sin link). Pinterest: conectado, falta crear tablero. LinkedIn personal: Buffer. Google Business: Windsor (tarea mar/vie 10:10).

### 010 – ¿Por qué en el súper ponen música lenta? (11 dic)
- Voz Daniela, 349 créditos, 43,4 s (atempo 1.08). Fuentes: Milliman 1982 (J. of Marketing, +38 % ventas con música lenta vs rápida, 9 semanas, 1 súper); estudio de vinos franceses/alemanes (North et al.).
- Animación nueva: notas musicales flotando, metrónomo, carriles de velocidad de compradores, botellas con banderas.

## Copywriting por red (11 dic)
- YouTube: título = búsqueda exacta + palabra clave al inicio (≤70 car.) + "(Cómo solucionarlo)"/"explicado" cuando aplica; 1ª frase de la descripción repite la pregunta y la responde con la palabra clave; dato con fuente; CTA suscribirse + extrategyx.com; 3 hashtags; tags con variantes de búsqueda.
- Instagram: gancho + emoji, "Guárdalo"/"Envíaselo", pregunta para comentar 🐾, encuesta fijada. TikTok: 1-2 líneas + pregunta + 7 hashtags. Facebook: "Compártelo con…". Threads: tip en texto sin link. Pinterest: título SEO + link. LinkedIn: primera persona, lección de negocio, fuentes, pregunta. Google Business: tip local + CTA.

### 011 – ¿Página web o landing page? (11 dic)
- Serie clientes. Voz Daniela, 345 créditos, 44,1 s (atempo 1.10). Sin cifras: definiciones + regla práctica. Animación: casa con secciones, landing con botón y cursor, anuncio → inicio con 20 botones, tarjetas de la regla.
- Videos también en Google Drive (carpeta "Princesa - Videos", copia 720p <7 MB para ver en el celular). Sheets: pestañas Calendario (todo lo programado con link ▶️) y Ecosistema.

### 012 – ¿Con qué IA se hacen videos como este? (11 dic)
- Serie clientes (IA). Voz Daniela, 362 créditos, 44,3 s. Meta-contenido: Princesa revela su "stack" (ElevenLabs + Claude + fuentes verificadas). Animación: chispas, capas del stack, ondas de voz, robots copiados, barras de estrategia.
- Desde el #13: A/B de voces (pedido del usuario): rotar voces femeninas populares y medir en el reporte semanal.

## Mejora continua: checklist de cada video nuevo (desde el #13)
Objetivo: que se vea completo de principio a fin y den ganas de repetirlo.
1. **Gancho en 1 s**: la pregunta aparece en el primer frame (sin intro), con Princesa ya en movimiento.
2. **< 40 s** siempre. Cortar cualquier frase que no sume.
3. **Algo cambia cada 1,5–2 s**: corte de escena, zoom, objeto que entra o palabra clave que salta. Nada quieto más de 2 s.
4. **Revisar cada escena congelada** (sheet de contacto): nada que no tenga sentido, nada tapado, nada cortado, textos legibles en celular.
5. **Un objeto por idea**: cada dato tiene su ilustración clara; números grandes y animados (contador).
6. **Bucle (loop)**: la última imagen enlaza visualmente con la primera para que el video vuelva a empezar sin notarse.
7. **Sonido**: whoosh en cortes, pop en palabras clave, ding al final; voz con energía (A/B de voces).
8. **Cierre comunitario** fácil de responder (una patita / una palabra).
9. **Portada y título por red** a partir de lo que mejor funciona en el reporte semanal.
10. **Comparar con el ganador** de la semana antes de publicar: ¿este es mejor? Si no, pulir.

## Reservado
- #12 (IA para videos): guardado para cuando la comunidad sea grande. Borradores en Metricool para 2027-03-01 (TikTok 465525138, FB 465525152). Sus espacios (IG 16-dic mediodía, TikTok 16-dic 18:18, FB 17-dic 18:18, YouTube 19-dic) los ocupa el #13.

### 013 – ¿Por qué las papas de paquete suenan tan crujientes? (12 dic)
- Curiosidad · Marketing sensorial (serie con #8 aroma y #10 música). **Voz Valeria** (`9oPKasc15pfAbMr7N6Gs`) = 1ª prueba del A/B de voces (control: Daniela). 251 créditos, 32,9 s → atempo 1.04 → **31,7 s** (el más corto hasta ahora, guion de 84 palabras).
- Fuente: Zampini y Spence (2004), Journal of Sensory Studies, Oxford: subir el volumen del crujido (o los agudos 2–20 kHz) hizo que las papas se sintieran más crujientes y frescas; los participantes casi no notaron el cambio. Ig Nobel de Nutrición 2008. (No usamos el "15 %" porque las fuentes no coinciden en qué midió.)
- Mejora visual vs #12: onomatopeya "CRUNCH!" tipo cómic que tiembla, papas con textura (ondas + sal), ecualizador que reacciona a la voz real (más alto cuando hay palabra hablada), contador animado 0→180, final que repite el paquete + CRUNCH del inicio (loop).
- Aprendizaje: la Princesa pequeña de la esquina (880,1640) tapa etiquetas a la derecha abajo; dejar la zona x>750, y>1400 libre en escenas que no son MAIN.

### 014 – ¿Qué es el efecto IKEA? (12 dic)
- Curiosidad · Psicología del consumidor. **Voz Kate** (`qWWAqFomnJ99VwQLREfT`) = 2ª prueba del A/B de voces. 237 créditos, 32,2 s → atempo 1.04 → **31,0 s**.
- Fuente: Norton, Mochon y Ariely (2012), Journal of Consumer Psychology 22(3): +63 % de disposición a pagar por la caja IKEA armada por uno mismo; origami de aficionado valorado casi como el de un experto.
- Mejora visual vs #13: piezas que vuelan y encajan con destello (el mueble se arma en pantalla, también en la portada), barras de precio con contador +63 %, tarjetas translúcidas (capa aparte: dibujar con alfa directo sobre la imagen la vuelve blanca opaca).
- Etiqueta "EFECTO IKEA" en rojo (no amarillo/azul) para no parecerse al logo.

### 015 – ¿Cuánto espera alguien a que cargue tu página web? (12 dic)
- Serie clientes · Páginas web (servicio), tras dos curiosidades (#13, #14). **Voz diseñada para Princesa** (`ujP3SMqizlbLc4bJA3G8`, creative_design_voice eleven_ttv_v3: "femenina joven, español latino (Colombia), tierna, curiosa, ágil para reels") = 3ª prueba del A/B de voces. Se eligió la vista previa más ágil de 3 (12,9 s vs ~14 s); las otras dos se descartaron. 244 créditos de voz (+ diseño). 29,2 s sin acelerar (atempo 1.0) → **30,2 s** (el más corto hasta ahora). Guion de 87 palabras.
- Fuentes: Google/DoubleClick (2016) "The need for mobile speed": 53 % de las visitas móviles se abandonan si la página tarda más de 3 s; Google/SOASTA Research (2017), Think with Google: de 1 s a 3 s la probabilidad de rebote sube 32 %.
- Mejora visual vs #14: cronómetro con aguja real que se pone rojo al pasar 3 s, barra de carga sincronizada, 10 visitantes que se van UNO A UNO (caminan fuera de la pantalla y se ponen rojos) mientras sube el contador 53 %, velocímetro PageSpeed con puntaje que pasa de rojo a verde, foto que se encoge ("liviana"). El final repite el celular cargando del inicio (loop).
- Aprendizajes técnicos: (1) mezclar audio con `apad` en la voz para que `-shortest` no corte la cola final del video (el cierre con "Comenta" duraba 0,9 s menos); (2) funciones que escalan con `ease_back` desde 0 necesitan `int(...)+1` en tamaños de fuente (si no, falla "font size 0"); (3) `linkedin/carousel.py` busca la Princesa en `/home/claude/reel/princesa/closed.png`: copiarla desde `engine/princesa/` antes de usarlo.
- "PageSpeed Insights" se muestra solo como texto (sin logo).

### 016 – ¿Por qué el menú tiene un plato carísimo? (12 dic)
- Curiosidad · Psicología de precios (efecto ancla). **Voz Daniela** (`ajOR9IDAaubDK5qtLUqQ`) = control del A/B de voces (vs Valeria #13, Kate #14, voz diseñada Princesa #15 `ujP3SMqizlbLc4bJA3G8`). 254 créditos, 33,8 s → atempo 1.06 → **32,8 s**.
- Fuente: Ariely, Loewenstein y Prelec (2003), QJE 118(1): 55 estudiantes MBA de Sloan (MIT); los del quintil alto de los dos últimos dígitos del seguro social ofrecieron típicamente ~3 veces más (teclado: $16 vs $56).
- Mejora visual vs #15: dígitos tipo tablero de aeropuerto que giran y se detienen, ancla que cae con cadena y destello sobre el plato caro (el titular se dibuja encima de la cadena para que siempre se lea), dados que ruedan para "al azar", tarjetas de planes premium→estándar→básico.
- Programado: IG y TikTok sáb 19 18:18, FB dom 20 18:18, YouTube mar 22 12:12, pin jue 24 20:20.

### 017 – ¿Más opciones venden más? (13 dic)
- Curiosidad · Psicología del consumidor (paradoja de la elección). **Voz Valeria** (`9oPKasc15pfAbMr7N6Gs`) = inicio de la 2ª ronda del A/B de voces (aún no hay reporte semanal con ganadora; cada voz tendrá 2 videos para comparar). 229 créditos, 31,4 s → atempo 1.04 → **31,2 s**. Guion de 78 palabras.
- Fuente: Iyengar y Lepper (2000), Journal of Personality and Social Psychology 79(6), 995–1006: mesa con 24 mermeladas → 60 % se detuvo y 3 % compró; con 6 → 40 % se detuvo y 30 % compró. En YouTube se aclara que réplicas posteriores (Scheibehenne et al., 2010) muestran que el efecto depende del contexto.
- Mejora visual vs #16: frascos de mermelada que caen, rebotan y se aplastan ("squash") al tocar la mesa y se apilan uno a uno con contador; multitud de compradores de colores que llega, se pone gris y se va (solo uno compra, en verde con canasta); cerebro mareado con frascos en órbita que se aceleran, "z" de cansancio y batería que se descarga; 20 tarjetas que se funden en 3 planes. El final repite la mesa de frascos (loop).
- Aprendizajes: (1) en la lista de concat usar rutas absolutas (`$PWD/out17/...`): ffmpeg resuelve las relativas desde la carpeta del .txt; (2) Drive `create_file` por referencia solo acepta archivos del directorio de trabajo o del scratchpad (no /tmp); (3) en la imagen del pin escribir "3%" sin espacio para que el salto de línea no separe el signo.
- Programado: IG y TikTok dom 20 18:18, FB lun 21 18:18, YouTube mié 23 12:12, pin vie 25 20:20.

### 018 – ¿La inteligencia artificial sirve para tu negocio? (13 dic)
- Serie clientes · IA (servicio), tras dos curiosidades (#16, #17). **Voz Kate** (`qWWAqFomnJ99VwQLREfT`) = 2ª ronda del A/B de voces (como #14). 255 créditos, 37,5 s → atempo 1.08 → **35,7 s**. Guion de 86 palabras.
- Fuente: Dell'Acqua, McFowland, Mollick, Lifshitz-Assaf, Kellogg, Rajendran, Krayer, Candelon y Lakhani (2023), "Navigating the Jagged Technological Frontier", HBS Working Paper 24-013 (Harvard + BCG): 758 consultores; dentro de la frontera de la IA, 12,2 % más tareas, 25,1 % más rápido y más de 40 % más calidad; en una tarea fuera de la frontera, 19 puntos porcentuales menos de respuestas correctas.
- Mejora visual vs #17: chip de IA con pulsos de luz que viajan por los circuitos (portada y final = loop), oleada de 98 íconos con contador 0→758, tarjetas de resultados que entran deslizando con contador e ícono animado (checks que se apilan, cronómetro que gira, estrellas que rebotan) y una "frontera irregular" que se dibuja en vivo y parte la pantalla en zona verde/roja; la tarea que cruza se vuelve una X roja.
- Aprendizajes: (1) `price_tag` con escala 0.2–0.5 deja las etiquetas diminutas en el celular: usar la función `tag()` de `video18.py` (escala ~0,95 y ancho calculado según el texto, para que nunca se desborde); (2) las etiquetas largas abajo deben quedar a la izquierda de x≈750 para no chocar con la Princesa de la esquina; (3) el pin se genera a tamaño completo con `carousel.slide(spec,1,1)` (el 3er argumento de `carousel.py` guarda una vista previa reducida de 270 px).
- Programado: IG y TikTok lun 21 18:18, FB mar 22 18:18, YouTube jue 24 12:12, pin dom 27 20:20.

### 019 – ¿Por qué te dan un dulce con la cuenta? (13 dic)
- Curiosidad · Psicología del consumidor (reciprocidad), tras el #18 de servicio. **Voz diseñada Princesa** (`ujP3SMqizlbLc4bJA3G8`) = 2ª ronda del A/B de voces (como #15). 238 créditos, 31,3 s sin acelerar (atempo 1.0) → **32,3 s**. Guion de 82 palabras.
- Fuente: Strohmetz, Rind, Fisher y Lynn (2002), "Sweetening the till", Journal of Applied Social Psychology 32(2), 300–309: propina promedio 18,95 % sin dulce; 1 dulce → 19,59 % (+3 %), 2 dulces → 21,62 % (+14 %), 1 dulce + el mesero vuelve con otro → 22,99 % (+21 %). Son aumentos relativos: en YouTube se aclaran los porcentajes absolutos.
- Mejora visual vs #18: **estrena el bloque #19–#27 con fondo azul-violeta sutil** (`bg19` en `video19.py`, BGS (40,50,140)→(16,22,66)); dulces envueltos con puntas retorcidas que giran con destello y caen con rebote (`drop_y`); frasco de propinas que se llena moneda a moneda; barras con contador 3 → 14 → 21 % (la ganadora en rojo); mesero que se va caminando y vuelve con el dulce "solo para ti" y corazón que late; ciclo de reciprocidad (regalo va, moneda vuelve). Final = bandeja con dulce del inicio (loop).
- Aprendizajes: (1) titular de portada de 2 líneas cortas ("¿POR QUÉ TE DAN / UN DULCE?"): una línea 2 larga obliga a `headline` a encoger toda la portada; (2) las etiquetas de la escena gancho van arriba (y≈1000), no en y≈1850, donde quedan pegadas al borde inferior; (3) los tiempos internos de cada escena se calculan restando el inicio de la escena (plan) al inicio de cada palabra clave.
- Programado: IG y TikTok mar 22 18:18, FB mié 23 18:18, YouTube vie 25 12:12, pin lun 28 20:20.

### 020 – ¿Por qué gastas más cuando pagas con tarjeta? (14 dic)
- Curiosidad · Psicología del consumidor ("dolor de pagar"), tras el #19 de curiosidad (el #21 debe ser de servicio). **Voz Daniela** (`ajOR9IDAaubDK5qtLUqQ`) = control de la 2ª ronda del A/B de voces (como #16). 240 créditos, 33,8 s → atempo 1.04 → **33,5 s**. Guion de 83 palabras.
- Fuente: Prelec y Simester (2001), "Always leave home without it: A further investigation of the credit-card effect on willingness to pay", Marketing Letters 12(1), 5–12 (MIT Sloan): subasta de boletas agotadas de los Celtics; a la mitad se le dijo que pagaría en efectivo y a la otra mitad con tarjeta; con tarjeta ofrecieron en promedio más del doble. No se usan cifras en dólares (las fuentes públicas solo dicen "más del doble").
- Mejora visual vs #19: **primera sacudida de cámara** (la escena se dibuja en una capa y se desplaza con amplitud que decae 0,35 s cuando cae el martillo de la subasta, con líneas de impacto); tarjeta genérica con **brillo holográfico** que la recorre; datáfono que pasa de "cargando" a APROBADO mientras sale un recibo cada vez más largo; sello AGOTADO que cae desde grande; compradores que levantan la mano para pujar; "dolorímetro" (aguja en rojo con efectivo, cae a verde con tarjeta y deja la marca roja fantasma); QR decorativo que se dibuja módulo a módulo y celular que lo escanea y se pone verde. Final = mismo datáfono con recibo (loop).
- Aprendizajes: (1) `burst()` de `video13.py` solo sirve para textos de ≤ 10 letras (más largos se cortan): para frases usar `text_c` grande o `tag()`; (2) la tarjeta no debe quedar encima de la pantalla del datáfono (tapa el APROBADO): ponerla a la izquierda con ondas de pago sin contacto; (3) imagen del pin: `python3 -c "import carousel as C; C.slide({...'k':'cover'...},1,1).save(...)"` desde `linkedin/`.
- Programado: IG y TikTok mié 23 18:18, FB jue 24 18:18, YouTube sáb 26 12:12, pin mié 30 20:20.

### 021 – ¿Se puede crear una página web con IA? (14 dic)
- Serie clientes · Páginas web / IA (servicio), tras dos curiosidades (#19, #20). **Voz Valeria** (`9oPKasc15pfAbMr7N6Gs`) = inicio de la 3ª ronda del A/B de voces (todavía no hay reporte semanal con ganadora). 254 créditos, 33,0 s → atempo 1.04 → **32,7 s**. Guion de 84 palabras. Responde la opción B de la votación del #20.
- Fuentes: Lindgaard, Fernandes, Dudek y Brown (2006), "Attention web designers: You have 50 milliseconds to make a good first impression!", Behaviour & Information Technology 25(2), 115–126 (Carleton University, Canadá): juicios de atractivo visual tras 50 ms coinciden con los de más tiempo. Fogg et al. (2002/2003), Stanford Web Credibility Project: el diseño/aspecto fue lo más mencionado al evaluar si un sitio era creíble (46,1 % de los comentarios). En el guion: "lo que más usaron… fue el diseño" (sin el 46 %, para no confundir comentarios con personas).
- Mejora visual vs #20: **primer push-in de cámara** (toda la escena del estudio se acerca poco a poco) con **destellos tipo flash** mientras pasan páginas cada 0,22 s; página web que se arma bloque a bloque (cada bloque cae y encaja con borde amarillo) guiada por una chispa de IA; URL que se escribe letra a letra con cursor; contador 0→50 ms; ojo que parpadea; burbujas ✓/✗ sobre cada persona; lupa que recorre la página; escudo de confianza con "?"; página "fea" (chillona y desalineada) vs "pro"; esqueleto de carga gris con brillo que recorre y barrido que la vuelve profesional. Final = misma página con chispa (loop).
- Aprendizajes: (1) en la escena gancho con subtítulos de 2 líneas, el `headline` va en y≈780 (en 660 lo tapa el subtítulo); (2) personas y burbujas abajo: x ≤ 710 para no quedar detrás de la Princesa de la esquina; (3) en el cierre, Princesa más arriba (210,1440, 0.58) para que no la tape la píldora "Comenta"; (4) los barridos de brillo deben limitarse al ancho del objeto (si no, queda una barra blanca suelta).
- Programado: IG y TikTok jue 24 18:18, FB vie 25 18:18, YouTube dom 27 12:12, pin jue 31 20:20.


### 022 – ¿Por qué el D1 es tan barato? (14 dic)
- Curiosidad · Marcas por dentro (Colombia), tras el #21 de servicio. **Primer video con las reglas de oro del 14 dic** (tema de marca LatAm cotidiana, voz desde 0,0 s, golpe de sonido en 0,0 s, pregunta completa en 1,7 s, cierre con pregunta personal "¿Qué es lo primero que echas al carrito?"). **Voz Nathalia** (`tTQzD8U9VSnJgfwC6HbY`) = variable A/B de este video (voz del #4, el más comentado; inicio del pool colombiano 70/30). 240 créditos, 28,4 s sin acelerar (atempo 1.0) → **29,4 s** (el más corto hasta ahora). Guion de 89 palabras.
- Fuentes: Forbes Colombia (17 may 2022): bodegas de no más de 250 m², estanterías con cajas a medio abrir, precios hasta 20 % por debajo de la competencia. La República (6 oct 2025): más del 80 % de las ventas de D1 son marcas propias (~90 marcas). NielsenIQ citado por Forbes Colombia (25 ago 2026): las cadenas de descuento duro concentran el 20,4 % de las ventas del retail colombiano ("casi 1 de cada 5 pesos").
- Mejora visual vs #21: **transición whip pan** (barrido de cámara con desenfoque de movimiento horizontal en los primeros 0,22 s de cada escena, alternando dirección; `whip()` en `video22.py`) y **estelas de movimiento** en objetos que vuelan (monedas, lujos que salen disparados). Carrito de mercado con ruedas que giran (portada y final = loop), cajas de cartón medio abiertas que caen con "squash" en la estantería, tienda grande que se encoge a bodega pequeña, dona 0→80 % "marca propia", etiqueta $10.000 que se tacha y baja a $8.000. **`make_sfx.py` ahora pone un golpe (whoosh + bombo) en 0,0 s** en todos los videos. No se dibuja el logo de la marca (solo el nombre en texto).
- Aprendizajes: (1) los objetos del gancho deben verse en el frame 0 (usar `max(0.75, pop(...))`, no `pop` desde 0); (2) la fuente no tiene "★": dibujar estrellas con polígono; (3) escenas con estantería de ancho completo van en `V.MAIN` (si no, la Princesa de la esquina tapa las cajas); (4) `drop_y` de `video19.py` devuelve una tupla (y, aplastamiento); (5) no repetir en el texto de pantalla la misma frase que el subtítulo del cierre.
- Programado: IG y TikTok vie 25 18:18, FB sáb 26 18:18, YouTube lun 28 12:12, pin vie 1 ene 20:20.

### 023 – ¿Por qué la tienda de barrio no se muere, si el D1 es más barato? (14 dic)
- Curiosidad · Marcas por dentro (Colombia), continuación directa del #22 (D1). **Voz Sofía** (`b2htR0pMe28pYwCY9gnP`, Medellín, cálida) = variable A/B de este video (prueba del 30 % del pool). 252 créditos, 31,0 s → atempo 1.06 → **30,2 s**. Guion de 90 palabras. Cierre con pregunta personal: "¿Cómo se llama tu tienda favorita?".
- Fuentes: NielsenIQ citado por La República (31 ago 2026): las tiendas de barrio concentran el 37 % de las ventas de consumo masivo en Colombia (453.750 tiendas; el 92 % de los colombianos las visita). NielsenIQ citado por Forbes Colombia (25 ago 2026): descuento duro = 20,4 % del retail ("casi el doble"). Servipunto citado por Portafolio (12 feb 2026): ticket promedio en tiendas de $10.160 en 2025.
- Mejora visual vs #22: **calle de barrio con parallax de 3 capas** (cerros lentos, casas con tejas y materas a velocidad media, postes y rayas de la calle rápidos; `street()` en `video23.py`) que da profundidad de cámara en el gancho y en el cierre (loop). Cuadrícula de 100 monedas que se llena hasta 37 con contador, barras 37 vs 20, mapa con ruta punteada corta (verde) vs larga (roja), ondas de "cercanía" alrededor de la tienda, chat de domicilio y moto con líneas de velocidad. Se mantiene el whip pan del #22.
- Aprendizajes: (1) la pregunta del gancho dura 3,9 s (más que el ideal de 1,5 s): en el siguiente, pregunta de ≤ 8 palabras; (2) cuadrículas y barras de ancho completo van en `V.MAIN` o a la izquierda de x≈720; (3) en `FIRST`, si una palabra se repite seguida ("no vende… vende"), usar la siguiente palabra única del chunk.
- Programado: IG y TikTok sáb 26 18:18, FB dom 27 18:18, YouTube mar 29 12:12, pin sáb 2 ene 20:20.

### 024 – ¿Por qué tu negocio no sale en Google Maps? (14 dic)
- Serie clientes · SEO local / Google Maps (servicio), tras dos curiosidades LatAm (#22, #23). **Voz Nathalia** (`tTQzD8U9VSnJgfwC6HbY`, voz ganadora del pool 70/30) y **variable A/B = gancho corto**: pregunta de 8 palabras completa en 2,1 s (vs 3,9 s del #23). 226 créditos, 27,5 s sin acelerar (atempo 1.0, silencio inicial recortado) → **28,4 s** (el más corto hasta ahora). Guion de 86 palabras. Cierre con pregunta personal: "¿Tu negocio ya sale en el mapa?".
- Fuente: Google, Ayuda del Perfil de Negocio (support.google.com/business/answer/10515606): con un Perfil de Negocio completo, los clientes tienen 2,7 veces más probabilidad de considerar confiable el negocio y 70 % más de visitarlo (50 % más de considerar comprarle). Google no nombra el estudio: se cita como "según Google".
- Mejora visual vs #23: **mapa en perspectiva 3D** (vista cenital inclinada con `Image.PERSPECTIVE` y homografía; clase `Cam` en `video24.py`) que se desliza y se acerca, con **pines que caen con sombra que se encoge y onda al aterrizar** y quedan de pie sobre el mapa; perfil que se llena casilla a casilla con barra 0→100 %; barras 1x vs 2,7x con contador y destellos; personas que entran a la tienda con +70 %; **reja metálica que baja** con sacudida de cámara; buscador que escribe letra a letra. Final = mismo mapa con el "?" (loop). Sin logo de Google (solo texto).
- Aprendizajes: (1) para puntos sobre el mapa inclinado se calculan dos homografías (dst→src para PIL y src→dst para ubicar pines) y los pines se dibujan después de la transformación para que no se deformen; (2) la barra de progreso encima del celular va en y≈700 (en y≈820 choca con el borde del teléfono); (3) etiquetas al lado de una barra que crece hacia arriba: ponerlas a la izquierda y más abajo que el número final; (4) `fr.py` (scratch) para mirar fotogramas sueltos a 432 px antes de renderizar ahorra tiempo frente a la hoja de contacto.
- Programado: IG y TikTok dom 27 18:18, FB lun 28 18:18, YouTube mié 30 12:12, pin dom 3 ene 20:20.

### 025 – ¿Por qué en Crepes casi todas son mujeres? (14 dic)
- Curiosidad · Marcas por dentro (Colombia), tras el #24 de servicio. **Voz Marcela Positive** (`KoIf2KgeJA8uoGcgKIao`, alegre) = variable A/B de este video (prueba del 30 % del pool). 242 créditos, 30,1 s → atempo 1.04 → **29,9 s**. Guion de 88 palabras; gancho corto (8 palabras, pregunta completa en 2,4 s). Cierre: "¿Cuál es tu plato favorito de Crepes?".
- Fuentes: Valora Analitik (10 jul 2025, entrevista): el 91 % de las 9.300 personas que trabajan en Crepes & Waffles en Colombia son mujeres y el 85 % de ellas son madres cabeza de familia ("más de ocho de cada diez"). Bloomberg Línea (19 sep 2022): 90 % de personal femenino. "No hace publicidad" NO está verificado: no se dijo.
- Mejora visual vs #24: **"waffle chart" que es un waffle de verdad** (`waffle()` en `video25.py`): 100 cuadritos de un waffle dorado que se llenan uno a uno de salsa de fresa (crecen con rebote, gota que cae y brillo) hasta 91. Plato con waffle inclinado, helado, fresas que flotan y vapor (inicio y final = loop); multitud con contador 0→9.300; diana con dardo y destello; mamás con su hijo de la mano y corazones; megáfono tachado ("no se copia con publicidad"); equipo que orbita una estrella. Sin logo de la marca.
- Aprendizajes: (1) en el `FIRST`, palabras cortas repetidas ("es", "de", "se") casi siempre caen en la ocurrencia equivocada: usar la siguiente palabra larga del chunk; (2) con atempo ≠ 1, los tiempos internos de cada escena se calculan con (t − recorte) / atempo − inicio de escena; (3) al animar un rectángulo que crece desde el centro, el margen máximo debe ser menor que la mitad del lado (si no, PIL falla con "x1 must be greater than x0").
- Programado: IG y TikTok lun 28 18:18, FB mar 29 18:18, YouTube jue 31 12:12, pin lun 4 ene 20:20.

### 026 – ¿Por qué 5 estrellas venden menos? (15 dic)
- Serie clientes · Reseñas en Google (servicio), opción B de la votación de los #24 y #25. **Voz Nathalia** (`tTQzD8U9VSnJgfwC6HbY`, voz del 70 %) se mantiene como control; **variable A/B = tipo de cierre**: pregunta de dos opciones ("¿las buenas o las malas?") en vez de pregunta abierta. 244 créditos, 30,9 s → atempo 1.04 → **30,6 s**. Guion de 83 palabras; pregunta del gancho de 6 palabras, completa en 2,0 s.
- Fuentes: Spiegel Research Center, Northwestern University (2017), "How Online Reviews Influence Sales": la probabilidad de compra suele llegar al máximo entre 4,0 y 4,7 y baja al acercarse a 5,0 ("too good to be true"); estudio de productos en línea, por eso la curva lleva la nota "curva ilustrativa". Google, Ayuda del Perfil de Negocio (answer/3474122) y política de Maps (answer/7400114): ofrecer bienes o descuentos a cambio de reseñas está prohibido y se retiran; pedirlas con enlace o código QR sí se permite.
- Mejora visual vs #25: **estrellas 3D facetadas** (`star3()` en `video26.py`: 10 caras con luz que cambia, canto dorado y bordes suavizados a 3x) que giran de verdad; **montaña rusa de datos** (`coaster()`): la curva se dibuja en vivo mientras una estrella la recorre con estela, cruza la zona verde 4,0–4,7 y se despeña; reseña que se **desintegra en partículas**; dos locales (5,0 vacío vs 4,6 con clientes); aviso de mesa con QR que se escanea. Final = mismos locales (loop).
- Aprendizajes: (1) el canto 3D necesita tantas capas como píxeles de grosor (`int(2*thick)`); con 8 se ven dientes en estrellas grandes; (2) etiquetas encima de tarjetas: dejar ≥ 200 px entre centros; (3) curvas sin cifras publicadas exactas llevan la nota "curva ilustrativa" en pantalla.
- Programado: IG y TikTok mar 29 18:18, FB mié 30 18:18, YouTube vie 1 ene 12:12, pin mar 5 ene 20:20.

### 027 – ¿Cómo gana plata Nequi, si es gratis? (15 dic)
- Curiosidad · Marcas por dentro (Colombia), tras el #26 de servicio. **Voz Lina Warm & Confident** (`yfUfwZTRubVrsUZWqzwp`, paisa) = variable A/B de este video (prueba del 30 % del pool). 248 créditos, 31,2 s → atempo 1.06 → **30,3 s**. Guion de 89 palabras; gancho de 8 palabras, completo en 2,4 s. Cierre con pregunta personal: "¿Tú para qué usas más Nequi?".
- Fuentes: La República (31 ago 2026, entrevista al CEO Andrés Vásquez): 29–29,5 millones de clientes, foco en el crédito, punto de equilibrio en septiembre de 2025. La República (10 nov 2026, Grupo Cibest): cartera de $2,469 billones al cierre del 3T 2026. El Colombiano (7 may 2023): ingresos = intereses del crédito + comisiones; sin cuota de manejo. Valora Analitik (28 mar 2026): cumple 10 años (nació en 2016; 2016 → sept. 2025 = nueve años sin ganancias). No hay cifra pública de qué porcentaje de los ingresos viene del crédito: no se dijo ninguna.
- Mejora visual vs #26: **monedas con física** (`coin_sim()` en `video27.py`: gravedad, rebote, choques y paredes): salen del celular como fuente y se apilan; `coin3()` con canto y brillo fijo. Contador tipo **odómetro** hasta $2.000.000.000.000; 30 personas = 30 millones (la última a medias: 29,5); calendarios 2016–2024 que se tachan y 2025 en verde; embudo gratis → cobra. Final = misma fuente de monedas (loop). Sin logo ni colores de la marca.
- Aprendizajes: (1) **`at("palabra","escena")`** lee del plan el segundo de cada palabra: ya no hay que calcular tiempos a mano (copiarlo en los siguientes); (2) en la simulación los choques deben ser inelásticos (limitar la velocidad hacia arriba), si no las monedas flotan; (3) objetos que caen detrás del subtítulo: que aparezcan creciendo desde y≈560; (4) textos de fuente sobre fondos llenos llevan una píldora oscura detrás.
- Programado: IG y TikTok mié 30 18:18, FB jue 31 18:18, YouTube sáb 2 ene 12:12, pin mié 6 ene 20:20.

### 028 – ¿Por qué tus clientes te dejan en visto? (16 dic)
- Serie clientes · WhatsApp / atención al cliente (servicio), tras el #27 de curiosidad. **Voz Nathalia** (`tTQzD8U9VSnJgfwC6HbY`, control) y **variable A/B = velocidad de voz 1.12** (antes 1.0–1.04 con la misma voz). 274 créditos, 33,8 s → **31,2 s**. Guion de ~90 palabras; gancho de 8 palabras, completo en 1,8 s. Cierre: "¿Tú cuánto te demoras en responder? Comenta una patita, y yo sí te respondo" (la promesa es el mismo tema del video: hay que responder esos comentarios).
- Fuente: Oldroyd, McElheran y Elkington (2011), "The Short Life of Online Sales Leads", Harvard Business Review 89(3): 1,25 millones de contactos de 42 empresas de EE. UU.; en la primera hora, casi 7 veces más probabilidad de conversación útil que una hora después. Auditoría aparte de 2.241 empresas: 23 % nunca respondió. Cifras confirmadas en dos artículos que citan el estudio (SmartCompany y Cience); no se abrió el original. Son contactos por internet, no mensajes de WhatsApp (aclarado en YouTube). El estudio no mide por qué dejan en visto: por eso "no siempre es el precio".
- Mejora visual vs #27: **celular en 3D real** (`phone3d()` en `video28.py`: perspectiva con canto, sombra y reflejo que recorre el vidrio) con **chat vivo** adentro (`chat()`: burbujas con resorte, chulitos azules, "escribiendo…"); túnel de mensajes hacia la cámara; cielo de día a noche detrás del reloj; interruptor del saludo automático. **Estrena el fondo azul petróleo del bloque #28–#36** (`bg28`). Final = mismo celular con chulitos (loop). Sin logo de WhatsApp.
- Aprendizajes: (1) `img.putalpha(255)` después de `particles()` quita los puntos negros del fondo; las sombras con transparencia van en capa aparte; (2) dentro del celular, letra ≥ 48 (≥ 100 si el celular va pequeño); (3) `price_tag` con montos largos necesita `w=680`; (4) en la imagen del pin, título de máximo 3 líneas (con 5, Princesa tapa el texto).
- Programado: IG y TikTok jue 31 dic 18:18, FB vie 1 ene 18:18, YouTube dom 3 ene 12:12, pin jue 7 ene 20:20.

### 029 – ¿Por qué la chocolatina Jet trae láminas? (16 dic)
- Curiosidad · Marcas por dentro (Colombia), tras el #28 de servicio. **Voz Elisa María** (`Pzocg9GZr24gNfKRHiyy`, enérgica) = variable A/B de este video (prueba del 30 % del pool). 264 créditos, 37,0 s → atempo 1.10 → **34,5 s**. Guion de ~88 palabras; gancho de 7 palabras, completo en 2,5 s. Cierre con pregunta personal de nostalgia: "¿Cuál lámina nunca te salió?".
- Fuentes: El Universal (24 oct 2012): más de 3.100 millones de láminas y más de 12 millones de álbumes desde 1962. Nunes y Drèze (2006), "The Endowed Progress Effect", Journal of Consumer Research 32(4), 504–512: 300 clientes de un lavadero de carros; tarjeta de 8 sellos vacía = 19 % la completó; de 10 con 2 puestos = 34 %. Los porcentajes salen de un resumen que cita el artículo (Coglode); el original no abrió. El estudio es de tarjetas, no de Jet (aclarado en YouTube).
- Mejora visual vs #28: **álbum 3D con hojas que se doblan al pasar** (clase `Book` en `video29.py`: hoja curva por tiras en perspectiva, `flip()` y `slot()` para saber dónde cae cada casilla); **9 láminas ilustradas propias con brillo holográfico** (`sticker()`); `card3d()` gira cualquier capa en perspectiva; alfombra infinita de láminas (`carpet()`); autolavado con rodillos y espuma; sello que golpea (`stamp()`); torres de tarjetas 19 vs 34. Final = misma chocolatina (loop). Sin logo, empaque ni láminas de la marca.
- Aprendizajes: (1) las tarjetas que giran 360° muestran casi siempre el reverso: que oscilen ±58° y solo 1 de cada 5 dé la vuelta; (2) un contador que sube al lado de un año que también sube parece un dato anual falso: dejar fijo el rango de años; (3) la X roja sobre un objeto rojo necesita borde blanco; (4) en `carousel.py`, un *resaltado* de varias palabras que cae entre dos líneas invierte los colores: marcar cada palabra por separado; (5) esta voz es más lenta: con ella, guion de ≤ 80 palabras.
- Programado: IG y TikTok vie 1 ene 18:18, FB sáb 2 ene 18:18, YouTube lun 4 ene 12:12, pin vie 8 ene 20:20.

### 030 – ¿Cómo hacer que un cliente vuelva a comprar? (17 dic)
- Serie clientes · Servicio al cliente / fidelización (servicio), tras el #29 de curiosidad; opción A de la votación del #29. **Voz Nathalia** (`tTQzD8U9VSnJgfwC6HbY`, control, atempo 1.04) y **variable A/B = tipo de gancho**: afirmación provocadora ("¡Deja de sorprender a tus clientes!", completa en 2,0 s) en vez de pregunta. 249 créditos, 32,1 s → **31,8 s**. Guion de ~87 palabras. Cierre: "¿Cuántas veces te ha tocado repetirla [la cédula]?".
- Fuente: Dixon, Freeman y Toman (2010), "Stop Trying to Delight Your Customers", Harvard Business Review (cifras confirmadas en una copia del artículo): más de 75.000 personas que usaron servicio al cliente; con poco esfuerzo, 94 % pensaba volver a comprar; con dificultad, 81 % pensaba hablar mal. Son intenciones declaradas: por eso el guion dice "pensaban". El famoso "96 % vs 9 %" NO está en el artículo: no usarlo con esta fuente.
- Mejora visual vs #29: **maqueta 3D con cámara que orbita** (clase `Iso` en `video30.py`: cajas con luz por cara, sombras proyectadas, orden de profundidad, suavizado 2x) con laberinto real cuyas paredes suben y se hunden (`maze()`), **muñequitos 3D** con emociones (`peep()`), tienda 3D (`shop3d()`), regalo 3D con confeti que gira (`gift3d()`, `confetti()`); 100 muñequitos que se ponen verdes en ola hasta 94. Inicio y final = mismo regalo (loop).
- Aprendizajes: (1) la puntuación va DENTRO de los asteriscos (`*clientes!*`): por fuera queda separada de la palabra; (2) `at(palabra, escena, n)` ahora busca cualquier palabra hablada y su repetición; (3) `Iso` es rápido (~0,1 s por fotograma): video completo en 45 s; (4) globos sobre muñequitos: z ≥ 1,4 para no tapar la cara; (5) en transiciones de "varios → uno", el objeto final debe empezar antes de que desaparezcan los otros (si no, hay un instante vacío).
- Programado: IG y TikTok sáb 2 ene 18:18, FB dom 3 ene 18:18, YouTube mar 5 ene 12:12, pin sáb 9 ene 20:20.

### 031 – ¿Por qué las crispetas del cine son tan caras? (17 dic)
- Curiosidad · Psicología de precios, tras el #30 de servicio; opción B de la votación del #30. **Voz Sandra** (`rEVYTKPqwSMhytFPayIb`, latina neutra) = variable A/B de este video (prueba del 30 % del pool; con ella ya se probaron las 6 voces). 268 créditos, 35,0 s → atempo 1.08 → **33,3 s**. Guion de ~95 palabras (pasado del tope de 85); gancho de 9 palabras, completo en 2,7 s. Cierre con dos opciones: "¿Tú las compras, o las entras escondidas?".
- Fuente: Stanford Graduate School of Business (2009), "Why Does Movie Popcorn Cost So Much?", sobre el estudio de Gil (UC Santa Cruz) y Hartmann (Stanford) en una cadena de cines en España: comida ≈ 20 % de los ingresos brutos y ≈ 40 % de la ganancia; la boleta se comparte con la distribuidora y la comida es 100 % del cine. "Tu boleta podría costar más" es una deducción de esa lógica, no una cifra (aclarado en YouTube). No hay dato equivalente verificado para Colombia.
- Mejora visual vs #30: **crispetas con relieve** (`kernel()` en `video31.py`: luz calculada por píxel) que saltan hacia la cámara con desenfoque (`erupt()`); **balde cilíndrico 3D que gira** (`bucket()`); boleta que da vueltas y se rasga (`ticket()`, `halves()`); cine y distribuidora 3D (`cine3d()`, `distri3d()`); chorros de monedas (`stream()`); tubos que se llenan grano a grano (`jar()`); balancín precio/boleta; bolso con ojos. Inicio y final = mismo balde (loop).
- Aprendizajes: (1) nuevo modo **`python3 videoN.py look planN.json salida.jpg escena:segundo …`** para mirar fotogramas sueltos en segundos (copiarlo en los siguientes); (2) etiquetas que aparecen con `pop()` necesitan un mínimo (`max(.3, …)`) o se ven como un punto; (3) el objeto del precio va en el centro del balde, no en el borde; (4) renderizar todo toma ~45 s.
- Programado: IG y TikTok dom 3 ene 18:18, FB lun 4 ene 18:18, YouTube mié 6 ene 12:12, pin dom 10 ene 20:20. Ojo: TikTok, Facebook y pin dependen de que Metricool vuelva a publicar.

## Resultados A/B
| Fecha | Video | Variable | Valor | Retención 3 s | Vistas 48 h | Comentarios | Conclusión |
|---|---|---|---|---|---|---|---|
| 12 dic | #4 | Voz | Nathalia | — | 3.642 (total sem.) | 58 YT | Mejor video de la semana 1: volver a probar Nathalia |
| 14 dic | #22 | Voz | Nathalia (pool colombiano; regla 70/30: voz ganadora) | — | — | — | Pendiente: medir vs #4 y #23 en el reporte del dom 20 dic |
| 14 dic | #23 | Voz | Sofía (pool colombiano; prueba 30 %) | — | — | — | Pendiente. Ojo: pregunta de gancho más larga (3,9 s) |
| 14 dic | #24 | Gancho | Pregunta corta (8 palabras, 2,1 s) + voz Nathalia | — | — | — | Pendiente: comparar retención 3 s vs #23 (3,9 s) y #22 (1,7 s) |
| 14 dic | #25 | Voz | Marcela Positive (prueba 30 %; gancho corto se mantiene) | — | — | — | Pendiente: comparar con Nathalia (#22, #24) y Sofía (#23) |
| 15 dic | #26 | Cierre | Pregunta de dos opciones ("¿buenas o malas?"); voz Nathalia = control | — | — | — | Pendiente: comparar comentarios vs #24 (misma voz, cierre sí/no) y #22 (pregunta abierta) |
| 15 dic | #27 | Voz | Lina (pool colombiano; prueba 30 %) | — | — | — | Pendiente: comparar con Nathalia (#22, #24, #26), Sofía (#23) y Marcela (#25) |
| 16 dic | #28 | Velocidad de voz | 1.12 (voz Nathalia = control) | — | — | — | Pendiente: comparar retención y % visto vs #22, #24 y #26 (misma voz, 1.0–1.04) |
| 16 dic | #29 | Voz | Elisa María (pool colombiano; prueba 30 %) | — | — | — | Pendiente: comparar con Nathalia (#22, #24, #26), Sofía (#23), Marcela (#25) y Lina (#27) |
| 17 dic | #30 | Gancho | Afirmación provocadora en vez de pregunta (voz Nathalia = control) | — | — | — | Pendiente: comparar retención 3 s vs #24, #26 y #28 (misma voz, con pregunta) |
| 17 dic | #31 | Voz | Sandra (pool; prueba 30 %) | — | — | — | Pendiente: comparar con Nathalia (#22, #24, #26), Sofía (#23), Marcela (#25), Lina (#27) y Elisa María (#29) |
