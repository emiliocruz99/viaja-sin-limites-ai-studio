import os, re, json, math, asyncio, tempfile, subprocess
from pathlib import Path
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from moviepy.editor import ImageSequenceClip, AudioFileClip, CompositeAudioClip
import edge_tts

W, H, FPS = 720, 1280, 24
OUT = Path("outputs")
OUT.mkdir(exist_ok=True)

def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, maxw):
    words = str(text).split()
    lines, cur = [], ""
    for word in words:
        test = (cur + " " + word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= maxw:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = word
    if cur: lines.append(cur)
    return lines

def gradient_bg(t, scene):
    y = np.linspace(0,1,H)[:,None,None]
    top = np.array([8,28,65])[None,None,:]
    bottom = np.array([5,130,151])[None,None,:]
    arr = (top*(1-y)+bottom*y).astype(np.uint8)
    arr = np.repeat(arr, W, axis=1)
    # soft glow
    yy, xx = np.mgrid[0:H,0:W]
    cx, cy = W*(.72 + .04*math.sin(t*1.5)), H*.34
    glow = np.exp(-(((xx-cx)**2)/(W*.55)**2 + ((yy-cy)**2)/(H*.3)**2))*34
    arr = np.clip(arr.astype(float)+glow[:,:,None],0,255).astype(np.uint8)
    return Image.fromarray(arr, "RGB")

def draw_scene(t, idx, title, subtitle, label):
    im = gradient_bg(t, idx)
    d = ImageDraw.Draw(im, "RGBA")
    # ambient dots
    for k in range(18):
        x = int((k*97 + t*24*(1+k%3)) % W)
        y = int((k*173 + 80) % H)
        d.ellipse((x,y,x+4,y+4), fill=(255,255,255,65))
    # stylized 2.5D tropical island / hotel scene
    if idx % 4 in (0,1):
        # sun
        d.ellipse((500,160,640,300), fill=(255,203,111,235))
        # layered hills
        d.polygon([(0,760),(130,590),(280,735),(440,560),(720,740),(720,1000),(0,1000)], fill=(12,88,103,255))
        d.polygon([(0,850),(180,700),(340,830),(520,680),(720,830),(720,1050),(0,1050)], fill=(9,64,79,255))
        # sea bands
        for j in range(5):
            yy = 900+j*35
            d.arc((-100,yy-40,820,yy+90), 5, 175, fill=(91,226,218,170), width=5)
        # palm tree
        px, py = 130, 810
        d.line((px,py,px+28,510), fill=(100,60,38,255), width=18)
        for ang in [-155,-125,-95,-65,-35]:
            ex = px+28+int(145*math.cos(math.radians(ang)))
            ey = 510+int(85*math.sin(math.radians(ang)))
            d.line((px+28,510,ex,ey), fill=(44,190,125,255), width=15)
    else:
        # stylized hotel tower with dimensional side
        d.polygon([(180,470),(470,390),(565,455),(565,870),(180,930)], fill=(235,241,240,255))
        d.polygon([(470,390),(565,455),(565,870),(470,830)], fill=(166,194,198,255))
        for r in range(6):
            yy=500+r*60
            d.polygon([(210,yy),(445,yy-45),(445,yy-12),(210,yy+34)], fill=(28,116,145,255))
        d.rectangle((250,860,410,990), fill=(17,67,83,255))
        d.ellipse((520,170,640,290), fill=(255,203,111,230))
        # pool foreground
        d.polygon([(40,990),(540,900),(720,1010),(220,1110)], fill=(30,190,210,220))
        d.line((70,1015,520,935), fill=(190,250,245,220), width=8)
    # glass title panel
    d.rounded_rectangle((42,100,678,450), radius=34, fill=(3,18,40,155), outline=(255,255,255,65), width=2)
    fsmall=font(24,True); ftitle=font(48,True); fsub=font(29)
    d.text((76,135), label.upper(), font=fsmall, fill=(91,235,214,255))
    lines=wrap(d,title,ftitle,550)
    y=190
    for line in lines[:3]:
        d.text((76,y),line,font=ftitle,fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,80)); y+=61
    d.line((76,390,220,390), fill=(91,235,214,255), width=6)
    sublines=wrap(d,subtitle,fsub,550)
    sy=480
    for line in sublines[:3]:
        d.text((76,sy),line,font=fsub,fill=(231,247,250,255)); sy+=42
    # branded footer
    d.rounded_rectangle((42,1160,678,1230), radius=24, fill=(2,17,38,190))
    d.text((68,1178),"VIAJA SIN LÍMITES",font=font(27,True),fill=(255,255,255,255))
    d.text((500,1184),f"{idx+1:02d}/08",font=font(21,True),fill=(91,235,214,255))
    return im

def fallback_script(topic, category):
    hooks = [
        f"¿Estás pensando en viajar? Hoy te contamos algo importante sobre {topic}.",
        f"Antes de elegir, hay detalles de {topic} que conviene conocer.",
        f"Si estás planeando tus próximas vacaciones, prestá atención a esto."
    ]
    points = [
        "Primero, compará la ubicación y el tiempo de traslado a los lugares que querés visitar.",
        "Segundo, revisá qué incluye realmente la tarifa: comidas, equipaje, traslados y servicios.",
        "Tercero, mirá opiniones recientes y comprobá las condiciones de cancelación.",
        "No te quedes solamente con el precio inicial: compará el paquete completo."
    ]
    return {
      "hook": hooks[0],
      "scenes": [
        {"title":topic,"subtitle":hooks[0]},
        {"title":"Elegí con información","subtitle":points[0]},
        {"title":"Revisá qué incluye","subtitle":points[1]},
        {"title":"Opiniones recientes","subtitle":points[2]},
        {"title":"Compará el total","subtitle":points[3]},
        {"title":"Evitá sorpresas","subtitle":"La mejor opción depende de tus fechas, presupuesto y forma de viajar."},
        {"title":"Planificá mejor","subtitle":"Un buen asesoramiento te ayuda a comparar alternativas."},
        {"title":"Cotizá tu viaje","subtitle":"Comentá tu destino, fechas y ciudad de salida."}
      ],
      "narration":" ".join([hooks[0]]+points+["La mejor opción depende de tus fechas y presupuesto. En Viaja Sin Límites te ayudamos a comparar alternativas. Comentá tu destino, fechas y ciudad de salida y te preparamos una cotización."])
    }

def ask_claude(topic, category, api_key):
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    prompt = f"""Creá contenido para un video turístico vertical de 60 segundos de Viaja Sin Límites.
Tema: {topic}. Categoría: {category}. Público: Argentina y Latinoamérica.
Estilo visual: animación 3D estilizada, dioramas tropicales, mapas y motion graphics. No usar fotografías ni imágenes reales.
Devolvé SOLO JSON válido con esta estructura:
{{"hook":"gancho breve","scenes":[{{"title":"máximo 6 palabras","subtitle":"frase breve de pantalla"}} x8],"narration":"locución completa en español rioplatense, 115 a 135 palabras"}}
No inventes precios, rankings, nombres de hoteles ni datos verificables. Si el tema requiere datos concretos, expresá que deben verificarse antes de publicar. CTA final: pedir destino, fechas y ciudad de salida."""
    msg=client.messages.create(model="claude-sonnet-4-5", max_tokens=1800, messages=[{"role":"user","content":prompt}])
    raw="".join(b.text for b in msg.content if getattr(b,"type",None)=="text")
    raw=re.sub(r"^```(?:json)?|```$","",raw.strip(),flags=re.M)
    return json.loads(raw)

async def make_voice(text, path, voice):
    communicate=edge_tts.Communicate(text, voice)
    await communicate.save(str(path))

def render_video(data, outpath, voice, seconds=60):
    scenes=data.get("scenes",[])[:8]
    while len(scenes)<8:
        scenes.append({"title":"Viajá mejor","subtitle":"Informate antes de reservar."})
    # voice generation
    audio_path=outpath.with_suffix(".mp3")
    asyncio.run(make_voice(data["narration"], audio_path, voice))
    audio=AudioFileClip(str(audio_path))
    total=max(seconds, int(audio.duration)+2)
    # create 8 scenes, 3D-inspired animated artwork rendered frame-by-frame
    with tempfile.TemporaryDirectory(prefix="vsl_frames_") as frame_dir:
        frame_paths=[]
        nframes=int(total*FPS)
        for frame in range(nframes):
            t=frame/FPS
            idx=min(7,int(t/total*8))
            local=t-(idx*total/8)
            sc=scenes[idx]
            im=draw_scene(local,idx,sc.get("title",""),sc.get("subtitle",""),"VIAJÁ CON INFORMACIÓN")
            fp=Path(frame_dir)/f"frame_{frame:05d}.jpg"
            im.save(fp, quality=88, optimize=True)
            frame_paths.append(str(fp))
        clip=ImageSequenceClip(frame_paths, fps=FPS)
        clip=clip.set_duration(total)
        clip=clip.set_audio(audio)
        clip.write_videofile(str(outpath),fps=FPS,codec="libx264",audio_codec="aac",preset="ultrafast",threads=4,logger=None)
        clip.close()
    audio.close()
    return total

st.set_page_config(page_title="Viaja Sin Límites · Video Studio", page_icon="✈️", layout="centered")
APP_PASSWORD = st.secrets.get("APP_PASSWORD", "")
if APP_PASSWORD:
    entered_password = st.text_input("Contraseña de acceso", type="password")
    if entered_password != APP_PASSWORD:
        st.title("✈️ Viaja Sin Límites AI Studio")
        st.info("Ingresá la contraseña para abrir tu generador.")
        st.stop()
else:
    st.warning("La app todavía no tiene contraseña. Configurá APP_PASSWORD en Streamlit → Settings → Secrets antes de compartir el enlace.")

st.title("✈️ Viaja Sin Límites")
st.caption("Generador local de videos turísticos · prototipo 3D estilizado")
st.info("Esta primera versión crea escenas 2.5D animadas (ilustración con profundidad), voz masculina y MP4 vertical. No genera modelos 3D complejos todavía.")
topic=st.text_input("Título del video", "5 hoteles económicos en Punta Cana")
category=st.selectbox("Categoría", ["Hoteles","Destinos","Consejos de viaje","Comparativas"])
voice=st.selectbox("Voz masculina", ["es-AR-TomasNeural","es-MX-JorgeNeural","es-ES-AlvaroNeural"])
saved_api_key = st.secrets.get("ANTHROPIC_API_KEY", "")
api_key=st.text_input("Claude API key (opcional)", type="password", value=saved_api_key, help="Claude Pro no incluye uso de API. También podés configurar ANTHROPIC_API_KEY en Streamlit → Settings → Secrets. Si no ingresás una clave, se usa un guion de demostración.")
if st.button("🎬 Generar video", type="primary", use_container_width=True):
    if not topic.strip():
        st.error("Escribí un título.")
    else:
        try:
            with st.spinner("Preparando guion..."):
                if api_key.strip():
                    data=ask_claude(topic,category,api_key.strip())
                else:
                    data=fallback_script(topic,category)
            with st.expander("Ver guion y escenas"):
                st.json(data)
            out=OUT / (re.sub(r"[^a-zA-Z0-9_-]+","_",topic)[:45].strip("_")+".mp4")
            with st.spinner("Generando voz y renderizando video. Puede tardar varios minutos..."):
                duration=render_video(data,out,voice)
            st.success(f"Video terminado: {duration} segundos")
            st.video(str(out))
            st.download_button("⬇️ Descargar MP4", data=out.read_bytes(), file_name=out.name, mime="video/mp4", use_container_width=True)
        except Exception as e:
            st.error(f"No se pudo generar el video: {e}")
            st.exception(e)
st.caption("Los datos de hoteles, precios y disponibilidad deben verificarse antes de publicar.")
