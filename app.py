import os
import re
import json
import math
import asyncio
import tempfile
from pathlib import Path

import streamlit as st
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import ImageSequenceClip, AudioFileClip
import edge_tts

W, H, FPS = 720, 1280, 15
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

# -------------------------------
# CONFIGURACION
# -------------------------------

def get_font(size, bold=False):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"
    ]

    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def gradient(t, scene):
    top = np.array([5, 18, 48], dtype=float)
    bottom = np.array([0, 125, 145], dtype=float)

    y = np.linspace(0, 1, H)[:, None, None]
    arr = top * (1-y) + bottom * y
    arr = np.repeat(arr, W, axis=1)

    yy, xx = np.mgrid[0:H, 0:W]
    cx = W * (0.5 + 0.15 * math.sin(t * 0.4))
    cy = H * 0.35

    glow = np.exp(
        -(((xx-cx)/(W*0.6))**2 +
          ((yy-cy)/(H*0.4))**2)
    ) * 38

    arr = np.clip(arr + glow[:, :, None], 0, 255)

    return Image.fromarray(arr.astype("uint8"), "RGB")


def rounded_text(draw, xy, text, fnt, fill, anchor=None):
    draw.text(
        xy,
        text,
        font=fnt,
        fill=fill,
        stroke_width=2,
        stroke_fill=(0, 0, 0, 110),
        anchor=anchor
    )


def wrap_text(draw, text, fnt, max_width):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        test = (current + " " + word).strip()

        if draw.textbbox((0, 0), test, font=fnt)[2] < max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


# -------------------------------
# ESCENAS VISUALES
# -------------------------------

def draw_sun(draw, t):
    x = 530 + int(math.sin(t) * 15)
    y = 420

    draw.ellipse(
        (x-85, y-85, x+85, y+85),
        fill=(255, 194, 100, 45)
    )

    draw.ellipse(
        (x-57, y-57, x+57, y+57),
        fill=(255, 213, 135, 255)
    )


def draw_ocean(draw, t):
    draw.polygon(
        [(0, 780), (720, 700), (720, 1280), (0, 1280)],
        fill=(0, 105, 140, 255)
    )

    for i in range(12):
        y = 820 + i * 37
        shift = int(math.sin(t*1.5+i)*30)

        draw.arc(
            (-100+shift, y, 850+shift, y+90),
            0, 180,
            fill=(100, 230, 230, 150),
            width=4
        )


def draw_palm(draw, x, y, scale=1):
    draw.line(
        (x, y, x+35*scale, y-260*scale),
        fill=(100, 65, 40, 255),
        width=int(17*scale)
    )

    cx = x + 35*scale
    cy = y - 260*scale

    for angle in [-165, -140, -115, -90, -65, -40, -15]:
        ex = cx + 145*scale*math.cos(math.radians(angle))
        ey = cy + 85*scale*math.sin(math.radians(angle))

        draw.line(
            (cx, cy, ex, ey),
            fill=(35, 165, 100, 255),
            width=int(17*scale)
        )


def draw_island(draw, t):
    draw_sun(draw, t)
    draw_ocean(draw, t)

    # Islas en profundidad
    draw.polygon(
        [(0, 790), (150, 570), (310, 760),
         (470, 560), (720, 770), (720, 920), (0, 920)],
        fill=(20, 105, 90, 255)
    )

    draw.polygon(
        [(0, 850), (190, 690), (360, 830),
         (530, 680), (720, 850), (720, 1020), (0, 1020)],
        fill=(8, 75, 70, 255)
    )

    draw_palm(draw, 100, 920, 1.0)
    draw_palm(draw, 610, 930, 0.7)


def draw_hotel(draw, t):
    draw_sun(draw, t)

    # Edificio con volumen
    draw.polygon(
        [(175, 500), (450, 410), (565, 475),
         (565, 890), (175, 980)],
        fill=(225, 235, 235, 255)
    )

    draw.polygon(
        [(450, 410), (565, 475), (565, 890), (450, 830)],
        fill=(125, 165, 175, 255)
    )

    # Ventanas
    for row in range(6):
        for col in range(4):
            x = 210 + col*55
            y = 540 + row*55 - col*15

            draw.rounded_rectangle(
                (x, y, x+32, y+40),
                radius=5,
                fill=(25, 105, 145, 255)
            )

    # Piscina
    draw.polygon(
        [(20, 1000), (500, 900), (720, 1010),
         (220, 1140)],
        fill=(25, 195, 220, 255)
    )

    draw.line(
        (60, 1020, 510, 930),
        fill=(180, 250, 255, 220),
        width=7
    )


def draw_globe(draw, t):
    cx, cy = 360, 780
    r = 215

    draw.ellipse(
        (cx-r-15, cy-r-15, cx+r+15, cy+r+15),
        fill=(0, 175, 190, 50)
    )

    draw.ellipse(
        (cx-r, cy-r, cx+r, cy+r),
        fill=(15, 90, 150, 255),
        outline=(130, 230, 245, 255),
        width=7
    )

    # Meridianos
    for width in [65, 125, 180]:
        draw.ellipse(
            (cx-width, cy-r, cx+width, cy+r),
            outline=(120, 220, 235, 150),
            width=3
        )

    for offset in [-100, 0, 100]:
        draw.arc(
            (cx-r, cy-r+offset, cx+r, cy+r+offset),
            0, 180,
            fill=(120, 220, 235, 170),
            width=3
        )

    # Ruta aérea
    draw.arc(
        (cx-r-35, cy-r-20, cx+r+35, cy+r+40),
        190, 340,
        fill=(255, 220, 120, 255),
        width=5
    )

    # Avión
    px = cx + int(math.cos(t)*170)
    py = cy + int(math.sin(t)*80)

    draw.polygon(
        [(px, py-18), (px+45, py),
         (px, py+18), (px+8, py)],
        fill=(255, 255, 255, 255)
    )


def draw_city(draw, t):
    draw_sun(draw, t)

    buildings = [
        (40, 650, 160, 1000),
        (170, 520, 290, 1000),
        (310, 600, 430, 1000),
        (455, 470, 590, 1000),
        (610, 640, 720, 1000)
    ]

    for i, (x1, y1, x2, y2) in enumerate(buildings):
        draw.rectangle(
            (x1, y1, x2, y2),
            fill=(25+i*9, 75+i*8, 110+i*8, 255)
        )

        for x in range(x1+15, x2-10, 30):
            for y in range(y1+25, y2-30, 45):
                draw.rectangle(
                    (x, y, x+13, y+20),
                    fill=(255, 220, 135, 230)
                )

    draw.rectangle(
        (0, 1000, 720, 1280),
        fill=(4, 45, 70, 255)
    )


def draw_scene(t, idx, title, subtitle, label):
    im = gradient(t, idx)
    draw = ImageDraw.Draw(im, "RGBA")

    scene_type = idx % 5

    if scene_type == 0 or scene_type == 1:
        draw_island(draw, t)
    elif scene_type == 2:
        draw_hotel(draw, t)
    elif scene_type == 3:
        draw_globe(draw, t)
    else:
        draw_city(draw, t)

    # Particulas
    for i in range(30):
        x = int((i*91 + t*20*(i%3+1)) % W)
        y = int((i*173 + 100) % H)

        draw.ellipse(
            (x, y, x+4, y+4),
            fill=(255, 255, 255, 100)
        )

    # Panel principal
    draw.rounded_rectangle(
        (35, 105, 685, 445),
        radius=35,
        fill=(2, 15, 38, 205),
        outline=(100, 230, 235, 120),
        width=3
    )

    draw.text(
        (70, 140),
        label.upper(),
        font=get_font(23, True),
        fill=(80, 235, 210, 255)
    )

    title_font = get_font(47, True)
    lines = wrap_text(draw, title, title_font, 550)

    y = 200
    for line in lines[:3]:
        rounded_text(
            draw,
            (70, y),
            line,
            title_font,
            (255, 255, 255, 255)
        )
        y += 62

    draw.rounded_rectangle(
        (70, 390, 220, 397),
        radius=4,
        fill=(65, 230, 210, 255)
    )

    # Subtitulo
    sub_font = get_font(28)
    sublines = wrap_text(draw, subtitle, sub_font, 560)

    y = 480
    for line in sublines[:3]:
        draw.text(
            (55, y),
            line,
            font=sub_font,
            fill=(245, 250, 255, 255),
            stroke_width=2,
            stroke_fill=(0, 0, 0, 130)
        )
        y += 43

    # Marca
    draw.rounded_rectangle(
        (35, 1160, 685, 1235),
        radius=22,
        fill=(2, 15, 35, 225)
    )

    draw.text(
        (65, 1180),
        "VIAJA SIN LÍMITES",
        font=get_font(25, True),
        fill=(255, 255, 255, 255)
    )

    draw.text(
        (570, 1185),
        f"{idx+1:02d}/08",
        font=get_font(20, True),
        fill=(80, 235, 210, 255)
    )

    return im


# -------------------------------
# GUIONES
# -------------------------------

def demo_script(topic, category):
    return {
        "scenes": [
            {
                "title": topic,
                "subtitle": "Descubrí lo que necesitás saber."
            },
            {
                "title": "La ubicación importa",
                "subtitle": "Revisá distancias y zonas antes de reservar."
            },
            {
                "title": "Qué incluye",
                "subtitle": "Comidas, equipaje y traslados."
            },
            {
                "title": "Mirá las opiniones",
                "subtitle": "Prestá atención a comentarios recientes."
            },
            {
                "title": "Compará opciones",
                "subtitle": "No te quedes solamente con el precio."
            },
            {
                "title": "Elegí tu experiencia",
                "subtitle": "Cada viajero tiene necesidades diferentes."
            },
            {
                "title": "Planificá mejor",
                "subtitle": "Informate antes de tomar una decisión."
            },
            {
                "title": "Viajá sin límites",
                "subtitle": "Te ayudamos a encontrar tu próximo viaje."
            }
        ],
        "narration": (
            f"¿Estás pensando en viajar? Hoy vamos a hablar de {topic}. "
            "Primero, revisá bien la ubicación y las distancias. "
            "Segundo, comprobá qué servicios incluye la tarifa. "
            "Tercero, prestá atención a las opiniones recientes. "
            "También es importante comparar las alternativas y "
            "las condiciones de cada propuesta. No siempre la opción "
            "más económica es la que más te conviene. "
            "En Viaja Sin Límites te ayudamos a organizar tus vacaciones. "
            "Comentá tu destino, fechas y ciudad de salida "
            "y prepararemos una cotización."
        )
    }


def claude_script(topic, category, key):
    import anthropic

    client = anthropic.Anthropic(api_key=key)

    prompt = f"""
Creá un guion turístico para Viaja Sin Límites.

Tema: {topic}
Categoría: {category}
Público: Argentina y Latinoamérica.

Generá exactamente 8 escenas.
Cada título debe tener máximo 6 palabras.
Cada subtítulo debe ser breve.
La narración debe tener entre 90 y 120 palabras.
Usá español rioplatense.
No inventes precios ni datos verificables.
Terminá invitando a consultar destino, fechas y salida.

Respondé únicamente JSON:
{{
 "scenes": [
  {{"title":"Título","subtitle":"Texto"}}
 ],
 "narration":"Narración completa"
}}
"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1800,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = "".join(
        block.text for block in response.content
        if getattr(block, "type", "") == "text"
    )

    raw = re.sub(
        r"^```(?:json)?|```$",
        "",
        raw.strip(),
        flags=re.M
    )

    return json.loads(raw)


# -------------------------------
# VOZ Y VIDEO
# -------------------------------

async def generate_voice(text, path, voice):
    communication = edge_tts.Communicate(text, voice)
    await communication.save(str(path))


def render_video(data, output, voice, seconds):
    scenes = data["scenes"][:8]

    while len(scenes) < 8:
        scenes.append({
            "title": "Viajá mejor",
            "subtitle": "Informate antes de reservar."
        })

    audio_path = output.with_suffix(".mp3")

    asyncio.run(
        generate_voice(
            data["narration"],
            audio_path,
            voice
        )
    )

    audio = AudioFileClip(str(audio_path))
    duration = max(seconds, int(audio.duration) + 2)

    total_frames = int(duration * FPS)

    with tempfile.TemporaryDirectory() as folder:
        paths = []

        for frame in range(total_frames):
            t = frame / FPS
            idx = min(7, int(t / duration * 8))

            local_time = t - (idx * duration / 8)

            scene = scenes[idx]

            im = draw_scene(
                local_time,
                idx,
                scene.get("title", ""),
                scene.get("subtitle", ""),
                "DESCUBRÍ TU PRÓXIMO DESTINO"
            )

            path = Path(folder) / f"{frame:05d}.jpg"
            im.save(path, quality=88)
            paths.append(str(path))

        clip = ImageSequenceClip(paths, fps=FPS)
        clip = clip.set_duration(duration)
        clip = clip.set_audio(audio)

        clip.write_videofile(
            str(output),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            preset="ultrafast",
            threads=2,
            logger=None
        )

        clip.close()

    audio.close()
    return duration


# -------------------------------
# INTERFAZ
# -------------------------------

st.set_page_config(
    page_title="Viaja Sin Límites 3D Studio",
    page_icon="✈️",
    layout="centered"
)

st.title("✈️ VIAJA SIN LÍMITES")
st.subheader("AI VIDEO STUDIO 2.0")

st.markdown(
    "### Tu estudio de producción turística"
)

st.info(
    "Generador experimental con ilustraciones 3D simuladas, "
    "animaciones, voz masculina y videos verticales."
)

password = st.secrets.get("APP_PASSWORD", "")

if password:
    entered = st.text_input(
        "Contraseña",
        type="password"
    )

    if entered != password:
        st.warning("Ingresá tu contraseña.")
        st.stop()

topic = st.text_input(
    "Tema del video",
    "5 hoteles increíbles de Punta Cana"
)

category = st.selectbox(
    "Categoría",
    [
        "Hoteles",
        "Destinos",
        "Consejos de viaje",
        "Comparativas",
        "Ofertas turísticas"
    ]
)

voice = st.selectbox(
    "Locutor masculino",
    [
        "es-AR-TomasNeural",
        "es-MX-JorgeNeural",
        "es-ES-AlvaroNeural"
    ]
)

duration = st.select_slider(
    "Duración aproximada",
    options=[30, 45, 60],
    value=30
)

api_key = st.text_input(
    "Claude API Key (opcional)",
    value=st.secrets.get("ANTHROPIC_API_KEY", ""),
    type="password"
)

st.caption(
    "Sin API Key se utiliza un guion automático de demostración."
)

if st.button(
    "🎬 GENERAR MI VIDEO",
    type="primary",
    use_container_width=True
):
    if not topic.strip():
        st.error("Escribí un tema.")
        st.stop()

    try:
        with st.spinner("Creando el guion..."):
            if api_key.strip():
                data = claude_script(
                    topic,
                    category,
                    api_key.strip()
                )
            else:
                data = demo_script(topic, category)

        st.success("Guion preparado.")

        with st.expander("Ver guion"):
            st.json(data)

        filename = re.sub(
            r"[^a-zA-Z0-9_-]+",
            "_",
            topic
        )[:40]

        output = OUT / f"{filename}.mp4"

        with st.spinner(
            "Renderizando escenas y generando voz. "
            "No cierres la aplicación..."
        ):
            final_duration = render_video(
                data,
                output,
                voice,
                duration
            )

        st.success(
            f"¡Video terminado! Duración: {final_duration} segundos."
        )

        st.video(str(output))

        st.download_button(
            "⬇️ DESCARGAR VIDEO MP4",
            data=output.read_bytes(),
            file_name=output.name,
            mime="video/mp4",
            use_container_width=True
        )

    except Exception as error:
        st.error(f"Error al generar el video: {error}")
        st.exception(error)

st.divider()

st.caption(
    "VIAJA SIN LÍMITES · Estudio de producción audiovisual"
)
