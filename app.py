
import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(
    page_title="Viaja Sin Límites 3D",
    page_icon="✈️",
    layout="centered"
)

st.title("✈️ Viaja Sin Límites AI Studio")
st.caption("Generador automático de animaciones 3D")

titulo = st.text_input(
    "¿Qué video querés crear?",
    placeholder="Ej: 5 errores que pueden costarte caro en Brasil"
)

if not titulo:
    st.info("Escribí un título para preparar tu video.")
    st.stop()

titulo_js = json.dumps(titulo, ensure_ascii=False)

html = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing: border-box; }
body {
    margin:0;
    background:#050b18;
    color:white;
    font-family:Arial,sans-serif;
    text-align:center;
}
#stage {
    width:100%;
    max-width:540px;
    aspect-ratio:9/16;
    margin:auto;
    position:relative;
    overflow:hidden;
    border-radius:14px;
    background:#06152c;
}
canvas { display:block; width:100%; height:100%; }
#headline {
    position:absolute;
    top:8%;
    left:5%;
    width:90%;
    font-size:clamp(22px,5vw,36px);
    line-height:1.2;
    font-weight:900;
    text-transform:uppercase;
    color:white;
    text-shadow:0 3px 12px #00152e, 0 0 20px #168cff;
    pointer-events:none;
}
#subtitle {
    position:absolute;
    bottom:9%;
    left:5%;
    width:90%;
    font-size:17px;
    font-weight:bold;
    text-shadow:0 2px 8px black;
}
button, a {
    display:inline-block;
    padding:14px 20px;
    margin:12px 4px;
    border:0;
    border-radius:10px;
    background:#087cf0;
    color:white;
    font-size:15px;
    font-weight:bold;
    text-decoration:none;
}
button:disabled { opacity:.5; }
#status { color:#9dcfff; font-size:13px; }
</style>
</head>
<body>

<div id="stage">
  <div id="headline"></div>
  <div id="subtitle">VIAJA SIN LÍMITES ✈️</div>
</div>

<button id="record">🎬 GENERAR VIDEO 3D</button>
<a id="download" style="display:none">⬇️ DESCARGAR VIDEO</a>
<p id="status">Preparando escenario...</p>

<script type="module">
import * as THREE from
'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

const title = __TITLE__;

document.getElementById("headline").textContent = title;

const stage = document.getElementById("stage");

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x06152c);
scene.fog = new THREE.FogExp2(0x06152c, 0.012);

const camera = new THREE.PerspectiveCamera(
  42, 9/16, 0.1, 100
);
camera.position.set(0, 1, 10);

const renderer = new THREE.WebGLRenderer({
  antialias:true,
  alpha:false,
  powerPreference:"high-performance"
});
renderer.setPixelRatio(1);
renderer.setSize(720,1280,false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
stage.insertBefore(renderer.domElement,stage.firstChild);

// ILUMINACIÓN
scene.add(new THREE.HemisphereLight(0xb8e4ff,0x10213c,2));

const sunlight = new THREE.DirectionalLight(0xffffff,3.2);
sunlight.position.set(5,8,7);
scene.add(sunlight);

const blueLight = new THREE.PointLight(0x168cff,30,20);
blueLight.position.set(-5,2,3);
scene.add(blueLight);

// PLANETA
const planetGroup = new THREE.Group();
planetGroup.position.set(0,-1.15,-1.5);
scene.add(planetGroup);

const earthTextureCanvas = document.createElement("canvas");
earthTextureCanvas.width = 1024;
earthTextureCanvas.height = 512;
const ctx = earthTextureCanvas.getContext("2d");

const gradient = ctx.createLinearGradient(0,0,0,512);
gradient.addColorStop(0,"#164e82");
gradient.addColorStop(.5,"#167ab0");
gradient.addColorStop(1,"#092b58");
ctx.fillStyle=gradient;
ctx.fillRect(0,0,1024,512);

// Continentes estilizados
ctx.fillStyle="#3c9b70";
const continents = [
  [160,150,100,75],[250,260,75,125],
  [480,170,90,115],[570,250,120,130],
  [760,150,155,85],[850,320,90,60],
  [420,390,100,35]
];
continents.forEach(([x,y,w,h])=>{
  ctx.beginPath();
  ctx.ellipse(x,y,w,h,0,0,Math.PI*2);
  ctx.fill();
});

const earthTexture = new THREE.CanvasTexture(earthTextureCanvas);
earthTexture.colorSpace = THREE.SRGBColorSpace;

const earth = new THREE.Mesh(
  new THREE.SphereGeometry(2.5,96,96),
  new THREE.MeshStandardMaterial({
    map:earthTexture,
    roughness:.85,
    metalness:.08
  })
);
planetGroup.add(earth);

// ATMÓSFERA
const atmosphere = new THREE.Mesh(
  new THREE.SphereGeometry(2.58,64,64),
  new THREE.MeshBasicMaterial({
    color:0x36aaff,
    transparent:true,
    opacity:.13,
    side:THREE.BackSide
  })
);
planetGroup.add(atmosphere);

// ANILLO ORBITAL
const orbit = new THREE.Mesh(
  new THREE.TorusGeometry(3.15,.018,12,180),
  new THREE.MeshBasicMaterial({color:0x37cfff})
);
orbit.rotation.x=1.1;
planetGroup.add(orbit);

// ESTRELLAS
const starPositions=[];
for(let i=0;i<850;i++){
  starPositions.push(
    (Math.random()-.5)*28,
    (Math.random()-.5)*40,
    -5-Math.random()*18
  );
}
const starGeo=new THREE.BufferGeometry();
starGeo.setAttribute(
  "position",
  new THREE.Float32BufferAttribute(starPositions,3)
);
const stars=new THREE.Points(
  starGeo,
  new THREE.PointsMaterial({
    color:0xffffff,
    size:.045,
    transparent:true,
    opacity:.85
  })
);
scene.add(stars);

// NUBES
const cloudGroup=new THREE.Group();
scene.add(cloudGroup);

const cloudMaterial=new THREE.MeshStandardMaterial({
  color:0xe8f5ff,
  roughness:1,
  transparent:true,
  opacity:.85
});

for(let i=0;i<30;i++){
  const cloud=new THREE.Mesh(
    new THREE.SphereGeometry(
      .12+Math.random()*.2,12,10
    ),
    cloudMaterial
  );
  cloud.position.set(
    (Math.random()-.5)*13,
    (Math.random()-.5)*12,
    -1-Math.random()*5
  );
  cloud.scale.set(1.8,.55,1);
  cloudGroup.add(cloud);
}

// AVIÓN 3D
const airplane=new THREE.Group();
scene.add(airplane);

const fuselageMaterial=new THREE.MeshStandardMaterial({
  color:0xf5f8ff,
  metalness:.55,
  roughness:.28
});
const wingMaterial=new THREE.MeshStandardMaterial({
  color:0x1763a7,
  metalness:.4,
  roughness:.3
});

const fuselage=new THREE.Mesh(
  new THREE.CylinderGeometry(.13,.17,1.8,32),
  fuselageMaterial
);
fuselage.rotation.x=Math.PI/2;
airplane.add(fuselage);

const nose=new THREE.Mesh(
  new THREE.ConeGeometry(.13,.48,32),
  fuselageMaterial
);
nose.rotation.x=-Math.PI/2;
nose.position.z=1.12;
airplane.add(nose);

const wing=new THREE.Mesh(
  new THREE.BoxGeometry(2.6,.09,.5),
  wingMaterial
);
airplane.add(wing);

const rearWing=new THREE.Mesh(
  new THREE.BoxGeometry(.95,.07,.25),
  fuselageMaterial
);
rearWing.position.z=-.73;
airplane.add(rearWing);

const fin=new THREE.Mesh(
  new THREE.BoxGeometry(.08,.43,.35),
  wingMaterial
);
fin.position.set(0,.23,-.73);
airplane.add(fin);

// MOTORES
for(const side of [-1,1]){
  const engine=new THREE.Mesh(
    new THREE.CylinderGeometry(.14,.14,.48,24),
    wingMaterial
  );
  engine.rotation.x=Math.PI/2;
  engine.position.set(side*.72,-.12,.12);
  airplane.add(engine);
}

// LUCES DE NAVEGACIÓN
for(const side of [-1,1]){
  const light=new THREE.Mesh(
    new THREE.SphereGeometry(.07,12,12),
    new THREE.MeshBasicMaterial({
      color:side===1?0xff3333:0x22ff88
    })
  );
  light.position.set(side*1.3,0,0);
  airplane.add(light);
}

// RUTA DE VUELO
const flightCurve=new THREE.CatmullRomCurve3([
  new THREE.Vector3(-3.8,-.4,1),
  new THREE.Vector3(-2.6,1.5,.8),
  new THREE.Vector3(0,2.1,.5),
  new THREE.Vector3(2.8,1.2,.8),
  new THREE.Vector3(3.8,-.5,1),
  new THREE.Vector3(1.8,-1.8,.8),
  new THREE.Vector3(-1.7,-1.7,.8),
  new THREE.Vector3(-3.8,-.4,1)
],true);

const routeGeometry=new THREE.TubeGeometry(
  flightCurve,180,.025,8,true
);
const routeMesh=new THREE.Mesh(
  routeGeometry,
  new THREE.MeshBasicMaterial({
    color:0x24d8ff,
    transparent:true,
    opacity:.9
  })
);
scene.add(routeMesh);

// PUNTOS LUMINOSOS
const markers=[];
for(let i=0;i<8;i++){
  const marker=new THREE.Mesh(
    new THREE.SphereGeometry(.07,16,16),
    new THREE.MeshBasicMaterial({color:0xffffff})
  );
  marker.position.copy(flightCurve.getPointAt(i/8));
  scene.add(marker);
  markers.push(marker);
}

// ANIMACIÓN
let clock=0;
let running=true;

function animate(){
  if(!running)return;
  requestAnimationFrame(animate);

  clock+=.008;

  planetGroup.rotation.y+=.0018;
  cloudGroup.rotation.y+=.00025;
  stars.rotation.z+=.00005;

  const progress=(clock*.10)%1;
  const position=flightCurve.getPointAt(progress);
  const tangent=flightCurve.getTangentAt(progress);

  airplane.position.copy(position);
  airplane.lookAt(position.clone().add(tangent));
  airplane.rotateZ(Math.sin(clock*2)*.08);

  camera.position.x=Math.sin(clock*.3)*.18;
  camera.position.y=1+Math.sin(clock*.4)*.15;
  camera.lookAt(0,0,-.6);

  renderer.render(scene,camera);
}
animate();

// GRABACIÓN 30 SEGUNDOS
const button=document.getElementById("record");
const download=document.getElementById("download");
const status=document.getElementById("status");

button.addEventListener("click",()=>{
  if(!window.MediaRecorder){
    status.textContent="Tu navegador no admite grabación WebM.";
    return;
  }

  const stream=renderer.domElement.captureStream(30);

  const options=[
    "video/webm;codecs=vp9",
    "video/webm;codecs=vp8",
    "video/webm"
  ];

  const mime=options.find(t=>MediaRecorder.isTypeSupported(t));

  let recorder;
  try{
    recorder=new MediaRecorder(
      stream,
      mime?{mimeType:mime,videoBitsPerSecond:8000000}:{}
    );
  }catch(e){
    status.textContent="No se pudo iniciar la grabación.";
    stream.getTracks().forEach(t=>t.stop());
    return;
  }

  const chunks=[];
  recorder.ondataavailable=e=>{
    if(e.data && e.data.size>0)chunks.push(e.data);
  };

  recorder.onstop=()=>{
    const blob=new Blob(chunks,{
      type:recorder.mimeType||"video/webm"
    });
    const url=URL.createObjectURL(blob);

    download.href=url;
    download.download="viaja-sin-limites-3d.webm";
    download.style.display="inline-block";

    status.textContent="¡Animación terminada! Descargá tu video.";
    button.disabled=false;
    stream.getTracks().forEach(t=>t.stop());
  };

  download.style.display="none";
  button.disabled=true;
  status.textContent="Grabando animación 3D durante 30 segundos...";

  recorder.start(500);

  setTimeout(()=>{
    if(recorder.state==="recording")recorder.stop();
  },30000);
});
</script>
</body>
</html>
"""

html = html.replace("__TITLE__", titulo_js)

components.html(
    html,
    height=850,
    scrolling=False
)

st.caption(
    "Versión 3D experimental. La grabación se descarga en WebM. "
    "La conversión a MP4 y la generación de escenas específicas "
    "por tema se incorporarán en las siguientes versiones."
)
