
import streamlit as st
import streamlit.components.v1 as components
import json

st.set_page_config(page_title="Viaja Sin Límites AI Studio", page_icon="✈️", layout="centered")

st.title("✈️ Viaja Sin Límites AI Studio")
st.write("Generador de videos de viajes con animación 3D.")

titulo = st.text_input(
    "¿De qué tratará tu video?",
    value="Descubrí los destinos paradisíacos de Brasil"
)

st.info("Estilo: animación 3D cinematográfica · Formato vertical · 30 segundos")

if st.button("🎬 PREPARAR VIDEO 3D", type="primary", use_container_width=True):

    html = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing:border-box; }
body {
  margin:0; background:#071522; color:white;
  font-family:Arial,sans-serif; text-align:center;
}
#stage {
  width:100%; max-width:540px; aspect-ratio:9/16;
  margin:auto; position:relative; overflow:hidden;
  background:#071522; border-radius:12px;
}
canvas { width:100%; height:100%; display:block; }
#caption {
  position:absolute; top:8%; left:5%; width:90%;
  font-size:clamp(23px,5vw,38px); font-weight:900;
  text-shadow:0 3px 12px #00111f;
  line-height:1.15; pointer-events:none;
}
#brand {
  position:absolute; bottom:5%; width:100%;
  font-size:17px; font-weight:bold;
  letter-spacing:2px; text-shadow:0 2px 8px #00111f;
}
#status { padding:12px; font-size:14px; }
button {
  border:0; border-radius:10px; padding:15px;
  background:#08a9d6; color:white; font-size:16px;
  font-weight:bold; width:92%; margin:8px;
}
</style>
</head>
<body>
<div id="stage">
  <div id="caption">__TITLE__</div>
  <div id="brand">VIAJA SIN LÍMITES</div>
</div>
<div id="status">Preparando escenario 3D...</div>
<button id="record">🎥 GENERAR Y DESCARGAR VIDEO (30 SEGUNDOS)</button>

<script type="module">
import * as THREE from
'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';

const stage = document.getElementById('stage');
const status = document.getElementById('status');
const button = document.getElementById('record');

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x82c9e8);
scene.fog = new THREE.Fog(0x82c9e8, 25, 85);

const camera = new THREE.PerspectiveCamera(42, 9/16, 0.1, 200);
camera.position.set(0, 10, 24);
camera.lookAt(0, 2, 0);

const renderer = new THREE.WebGLRenderer({
  antialias:true,
  powerPreference:'high-performance',
  preserveDrawingBuffer:true
});
renderer.setSize(1080, 1920, false);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
stage.prepend(renderer.domElement);

// Iluminación cinematográfica
scene.add(new THREE.HemisphereLight(0xc9edff, 0x315044, 2));

const sunlight = new THREE.DirectionalLight(0xffe1ad, 3.5);
sunlight.position.set(-12, 20, 12);
sunlight.castShadow = true;
sunlight.shadow.mapSize.set(2048, 2048);
scene.add(sunlight);

// Océano
const ocean = new THREE.Mesh(
  new THREE.PlaneGeometry(200, 200, 80, 80),
  new THREE.MeshPhysicalMaterial({
    color:0x087fba,
    roughness:0.22,
    metalness:0.12,
    clearcoat:0.8,
    clearcoatRoughness:0.18
  })
);
ocean.rotation.x = -Math.PI/2;
ocean.position.y = -1.2;
ocean.receiveShadow = true;
scene.add(ocean);

// Isla
const island = new THREE.Mesh(
  new THREE.SphereGeometry(1, 64, 48),
  new THREE.MeshStandardMaterial({
    color:0xd8b47a, roughness:0.95
  })
);
island.position.set(0, -0.4, 0);
island.scale.set(8, 1.1, 5);
island.receiveShadow = true;
island.castShadow = true;
scene.add(island);

// Vegetación central
const grass = new THREE.Mesh(
  new THREE.SphereGeometry(1, 48, 32),
  new THREE.MeshStandardMaterial({color:0x27834c, roughness:1})
);
grass.position.set(0, 0.15, 0);
grass.scale.set(5.8, 0.75, 3.4);
scene.add(grass);

// Palmeras
function palm(x,z,size=1) {
  const group = new THREE.Group();
  group.position.set(x,0,z);
  group.scale.setScalar(size);

  const trunk = new THREE.Mesh(
    new THREE.CylinderGeometry(0.13,0.25,4,12),
    new THREE.MeshStandardMaterial({color:0x80502d})
  );
  trunk.position.y=1.6;
  trunk.rotation.z=-0.12;
  trunk.castShadow=true;
  group.add(trunk);

  for(let i=0;i<9;i++){
    const angle=i*Math.PI*2/9;
    const leaf=new THREE.Mesh(
      new THREE.ConeGeometry(0.22,3.5,8),
      new THREE.MeshStandardMaterial({color:i%2?0x187a43:0x299c55})
    );
    leaf.position.set(Math.cos(angle)*1.25,3.65,Math.sin(angle)*1.25);
    leaf.rotation.z=-Math.cos(angle)*0.8;
    leaf.rotation.x=Math.sin(angle)*0.8;
    leaf.castShadow=true;
    group.add(leaf);
  }
  scene.add(group);
  return group;
}
const palms=[
  palm(-3,0,1.1), palm(3,-1,0.9),
  palm(-1.5,2,0.7), palm(4,1,0.7)
];

// Nubes volumétricas
const clouds=[];
function cloud(x,y,z,s=1){
  const group=new THREE.Group();
  for(let i=0;i<7;i++){
    const puff=new THREE.Mesh(
      new THREE.SphereGeometry(1,20,16),
      new THREE.MeshStandardMaterial({
        color:0xffffff, roughness:1
      })
    );
    puff.scale.set(
      1.2+Math.random()*0.5,
      0.65+Math.random()*0.35,
      0.8+Math.random()*0.4
    );
    puff.position.set(
      (Math.random()-0.5)*2.5,
      Math.random()*0.6,
      (Math.random()-0.5)*1.5
    );
    group.add(puff);
  }
  group.position.set(x,y,z);
  group.scale.setScalar(s);
  scene.add(group);
  clouds.push(group);
}
cloud(-9,9,-8,1.5);
cloud(8,11,-10,1.8);
cloud(0,13,-18,2);

// Sol brillante
const sun=new THREE.Mesh(
  new THREE.SphereGeometry(2,32,32),
  new THREE.MeshBasicMaterial({color:0xffe4a0})
);
sun.position.set(-12,14,-30);
scene.add(sun);

// Avión 3D
const plane=new THREE.Group();

const body=new THREE.Mesh(
  new THREE.CylinderGeometry(0.22,0.3,4.8,24),
  new THREE.MeshStandardMaterial({
    color:0xf5f7fa, metalness:0.45, roughness:0.28
  })
);
body.rotation.z=Math.PI/2;
plane.add(body);

const wing=new THREE.Mesh(
  new THREE.BoxGeometry(1.3,0.12,7),
  new THREE.MeshStandardMaterial({
    color:0xe7edf3, metalness:0.4, roughness:0.3
  })
);
plane.add(wing);

const tail=new THREE.Mesh(
  new THREE.BoxGeometry(0.65,0.1,2),
  new THREE.MeshStandardMaterial({color:0x087db7})
);
tail.position.x=-2;
plane.add(tail);

const fin=new THREE.Mesh(
  new THREE.BoxGeometry(1.1,0.8,0.12),
  new THREE.MeshStandardMaterial({color:0x087db7})
);
fin.position.set(-2,0.4,0);
plane.add(fin);

const nose=new THREE.Mesh(
  new THREE.SphereGeometry(0.24,24,16),
  new THREE.MeshStandardMaterial({color:0x183f5c,metalness:0.5})
);
nose.position.x=2.35;
plane.add(nose);

plane.scale.setScalar(0.7);
plane.position.set(-10,7,3);
plane.rotation.y=0.2;
scene.add(plane);

// Ruta aérea
const points=[];
for(let i=0;i<80;i++){
  const t=i/79;
  points.push(new THREE.Vector3(
    -12+t*24, 6+Math.sin(t*Math.PI)*3, 2
  ));
}
const route=new THREE.CatmullRomCurve3(points);
const routeLine=new THREE.Mesh(
  new THREE.TubeGeometry(route,100,0.025,8,false),
  new THREE.MeshBasicMaterial({color:0xffe3a0})
);
scene.add(routeLine);

// Partículas luminosas
const stars=new THREE.Group();
for(let i=0;i<90;i++){
  const dot=new THREE.Mesh(
    new THREE.SphereGeometry(0.035,8,8),
    new THREE.MeshBasicMaterial({color:0xffffff})
  );
  dot.position.set(
    (Math.random()-0.5)*35,
    Math.random()*18,
    -5-Math.random()*20
  );
  stars.add(dot);
}
scene.add(stars);

let start=performance.now();
let recording=false;
let recorder=null;
let chunks=[];

function animate(now){
  requestAnimationFrame(animate);
  const t=(now-start)/1000;

  palms.forEach((p,i)=>{
    p.rotation.z=Math.sin(t*0.7+i)*0.025;
  });

  clouds.forEach((c,i)=>{
    c.position.x+=Math.sin(t*0.18+i)*0.002;
  });

  ocean.position.y=-1.2+Math.sin(t*1.2)*0.025;

  const u=(t%12)/12;
  const pos=route.getPoint(u);
  plane.position.copy(pos);
  plane.position.y+=Math.sin(t*2)*0.12;
  plane.rotation.z=Math.sin(t*1.1)*0.06;
  plane.rotation.y=0.15+Math.sin(t*0.4)*0.12;

  camera.position.x=Math.sin(t*0.18)*1.3;
  camera.position.y=10+Math.sin(t*0.25)*0.5;
  camera.lookAt(0,1.7,0);

  renderer.render(scene,camera);
}
requestAnimationFrame(animate);

button.onclick=()=>{
  if(recording) return;

  if(!renderer.domElement.captureStream || !window.MediaRecorder){
    status.textContent="Tu navegador no permite grabar este video. Probá con Chrome.";
    return;
  }

  const stream=renderer.domElement.captureStream(30);
  const options={mimeType:'video/webm;codecs=vp9'};
  if(!MediaRecorder.isTypeSupported(options.mimeType)){
    options.mimeType='video/webm';
  }

  try{
    recorder=new MediaRecorder(stream,{
      mimeType:options.mimeType,
      videoBitsPerSecond:12000000
    });
  }catch(e){
    status.textContent="No se pudo iniciar la grabación: "+e.message;
    return;
  }

  chunks=[];
  recorder.ondataavailable=e=>{
    if(e.data.size>0) chunks.push(e.data);
  };

  recorder.onstop=()=>{
    const blob=new Blob(chunks,{type:'video/webm'});
    const url=URL.createObjectURL(blob);
    const a=document.createElement('a');
    a.href=url;
    a.download='viaja-sin-limites-3D.webm';
    a.click();
    status.textContent="¡Video generado! Revisá tus descargas.";
    button.textContent="VIDEO GENERADO";
    stream.getTracks().forEach(track=>track.stop());
  };

  recording=true;
  button.disabled=true;
  button.textContent="GRABANDO...";
  status.textContent="Grabando animación 3D durante 30 segundos...";
  recorder.start();

  setTimeout(()=>{
    if(recorder && recorder.state==='recording') recorder.stop();
  },30000);
};
</script>
</body>
</html>
"""
    html = html.replace("__TITLE__", json.dumps(titulo, ensure_ascii=False))

    components.html(html, height=850, scrolling=False)
    st.caption("Dejá abierta esta pantalla mientras se prepara y se graba el video.")
