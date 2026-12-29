import streamlit as st
import requests
import tempfile
import os
import asyncio
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    VideoFileClip, AudioFileClip, ImageClip,
    concatenate_videoclips, CompositeVideoClip
)

st.set_page_config(page_title="Viaja Sin Límites AI Studio", page_icon="✈️")
st.title("✈️ Viaja Sin Límites AI Studio")
st.subheader("Generador automático de videos turísticos")

titulo = st.text_input(
    "Escribí el título de tu video",
    "5 destinos paradisíacos de Brasil"
)

def buscar_clips(api_key, query, carpeta):
    url = "https://pixabay.com/api/videos/"
    params = {
        "key": api_key,
        "q": query,
        "per_page": 10,
        "safesearch": "true",
        "order": "popular"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    resultados = response.json().get("hits", [])

    if not resultados:
        return None

    for item in resultados:
        videos = item.get("videos", {})
        video = videos.get("large") or videos.get("medium")

        if not video or not video.get("url"):
            continue

        try:
            archivo = os.path.join(carpeta, f"{item['id']}.mp4")
            r = requests.get(video["url"], timeout=60)
            r.raise_for_status()

            if len(r.content) < 50000:
                continue

            with open(archivo, "wb") as f:
                f.write(r.content)

            return archivo
        except Exception:
            continue

    return None


def crear_subtitulo(texto, carpeta, numero):
    imagen = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
    draw = ImageDraw.Draw(imagen)

    try:
        fuente = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            43
        )
    except Exception:
        fuente = ImageFont.load_default()

    palabras = texto.split()
    lineas = []
    actual = ""

    for palabra in palabras:
        prueba = (actual + " " + palabra).strip()
        if draw.textbbox((0, 0), prueba, font=fuente)[2] > 640:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba

    if actual:
        lineas.append(actual)

    y = 930

    for linea in lineas:
        caja = draw.textbbox((0, 0), linea, font=fuente, stroke_width=2)
        ancho = caja[2] - caja[0]
        x = (720 - ancho) // 2

        draw.text(
            (x, y),
            linea,
            font=fuente,
            fill="white",
            stroke_width=3,
            stroke_fill="#101820"
        )
        y += 58

    ruta = os.path.join(carpeta, f"texto_{numero}.png")
    imagen.save(ruta)
    return ruta


async def generar_voz(texto, ruta):
    voz = edge_tts.Communicate(
        texto,
        voice="es-AR-TomasNeural",
        rate="+5%",
        volume="+0%"
    )
    await voz.save(ruta)


def generar_video(titulo, api_key):
    carpeta = tempfile.mkdtemp()

    # Consultas visuales según el tema
    t = titulo.lower()

    if "brasil" in t:
        consultas = [
            "Rio de Janeiro beach aerial",
            "Fernando de Noronha island",
            "Florianopolis beach Brazil",
            "Jericoacoara beach",
            "Porto de Galinhas beach"
        ]
    elif "punta cana" in t:
        consultas = [
            "Punta Cana beach aerial",
            "Dominican Republic luxury resort",
            "Caribbean turquoise ocean",
            "tropical palm beach",
            "Dominican Republic island"
        ]
    elif "aruba" in t:
        consultas = [
            "Aruba Eagle Beach aerial",
            "Aruba turquoise water",
            "Caribbean tropical resort",
            "Aruba palm trees beach",
            "Aruba island aerial"
        ]
    else:
        consultas = [
            "tropical beach aerial",
            "luxury hotel resort",
            "airplane flying sky",
            "beautiful island ocean",
            "travel destination aerial"
        ]

    st.write("Buscando videos reales de destinos...")

    clips = []

    barra = st.progress(0)

    for i, consulta in enumerate(consultas):
        archivo = buscar_clips(api_key, consulta, carpeta)

        if archivo:
            clips.append(archivo)

        barra.progress((i + 1) / len(consultas))

    if len(clips) < 3:
        raise Exception(
            "No encontramos suficientes videos. Probá otro título."
        )

    # Preparar escenas verticales
    escenas = []

    for archivo in clips:
        clip = VideoFileClip(archivo)

        if clip.duration < 3:
            clip.close()
            continue

        clip = clip.subclip(0, min(6, clip.duration))
        clip = clip.resize(height=1280)

        if clip.w < 720:
            clip = clip.resize(width=720)

        x = max(0, (clip.w - 720) // 2)

        clip = clip.crop(
            x1=x,
            y1=0,
            x2=x + 720,
            y2=1280
        )

        escenas.append(clip)

    if len(escenas) < 3:
        raise Exception("Los clips encontrados no tienen duración suficiente.")

    video = concatenate_videoclips(
        escenas,
        method="compose"
    )

    video = video.subclip(0, min(30, video.duration))

    # Narración de introducción y cierre
    narracion = (
        f"Hoy en Viaja Sin Límites: {titulo}. "
        "Preparate para descubrir lugares increíbles, "
        "paisajes inolvidables y experiencias que inspiran "
        "tu próximo viaje. "
        "¿Cuál de estos destinos elegirías? "
        "Seguinos para descubrir más lugares del mundo."
    )

    ruta_audio = os.path.join(carpeta, "voz.mp3")
    asyncio.run(generar_voz(narracion, ruta_audio))

    audio = AudioFileClip(ruta_audio)

    # Ajustar narración a la duración del video
    if audio.duration > video.duration:
        audio = audio.subclip(0, video.duration)

    video = video.set_audio(audio)

    # Título de apertura
    ruta_titulo = crear_subtitulo(titulo.upper(), carpeta, 0)

    titulo_clip = (
        ImageClip(ruta_titulo)
        .set_duration(4)
        .set_position(("center", "center"))
    )

    video = CompositeVideoClip([
        video,
        titulo_clip
    ])

    salida = os.path.join(carpeta, "viaja_sin_limites.mp4")

    video.write_videofile(
        salida,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="ultrafast",
        bitrate="4500k",
        threads=2,
        logger=None
    )

    audio.close()
    video.close()

    for escena in escenas:
        try:
            escena.close()
        except Exception:
            pass

    return salida


if st.button("🎬 GENERAR VIDEO REAL", type="primary"):
    try:
        api_key = st.secrets["PIXABAY_API_KEY"]

        with st.spinner(
            "Buscando clips, preparando narración y editando tu video..."
        ):
            salida = generar_video(titulo, api_key)

        st.success("¡Video generado!")

        with open(salida, "rb") as archivo:
            st.download_button(
                "⬇️ DESCARGAR VIDEO MP4",
                data=archivo,
                file_name="viaja_sin_limites.mp4",
                mime="video/mp4",
                use_container_width=True
            )

        st.video(salida)

    except Exception as e:
        st.error(f"No se pudo generar el video: {e}")
