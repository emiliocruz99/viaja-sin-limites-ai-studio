# Viaja Sin Límites AI Studio — versión web

Prototipo web para abrir desde Android o cualquier navegador. El procesamiento se ejecuta en la nube cuando se publica en Streamlit Community Cloud; no hace falta mantener una PC encendida.

## Qué incluye esta versión
- Interfaz web adaptable a celular.
- Campo de título y categoría.
- Guion de demostración si no se configura Claude API.
- Integración opcional con Claude API.
- Voz masculina en español mediante Edge TTS.
- Video MP4 vertical con escenas gráficas animadas 2.5D.
- Vista previa y descarga del MP4.

**Nota visual:** este MVP crea ilustraciones animadas con profundidad simulada (2.5D); todavía no genera geometría 3D real, modelos 3D complejos, ni escenas cinematográficas. La música y los subtítulos sincronizados avanzados se agregarán en una siguiente etapa.

## Publicar desde el celular

### A. Crear el repositorio GitHub
1. Abrí https://github.com y creá una cuenta o iniciá sesión.
2. Tocá `+` → `New repository`.
3. Nombre: `viaja-sin-limites-ai-studio`.
4. Elegí `Public` para el despliegue gratuito más sencillo.
5. Creá el repositorio.
6. Entrá al repositorio → `Add file` → `Upload files`.
7. Subí `app.py`, `requirements.txt` y `README.md` (no subas claves API).
8. Tocá `Commit changes`.

### B. Publicar en Streamlit
1. Abrí https://share.streamlit.io/ desde Chrome.
2. Iniciá sesión con GitHub y autorizá la conexión.
3. Tocá `Create app`.
4. Seleccioná el repositorio `viaja-sin-limites-ai-studio`.
5. Rama: `main`.
6. Archivo principal: `app.py`.
7. Elegí un subdominio, por ejemplo `viaja-sin-limites-ai-studio`.
8. Tocá `Deploy`.

La URL final será una dirección bajo `streamlit.app`. Guardala en favoritos de Chrome y agregala a la pantalla de inicio.

### C. Proteger el acceso
En Streamlit, abrí el menú de la app → `Settings` → `Secrets` y pegá:

```toml
APP_PASSWORD = "elegi-una-clave-larga-y-privada"
```

Guardá y reiniciá la app. No pongas la contraseña en GitHub ni compartas el enlace sin protección.

### D. Conectar Claude (opcional)
Claude Pro no incluye saldo ni llamadas API. Para usar generación con Claude, creá una API key en https://console.anthropic.com/ y configurá en Streamlit → `Settings` → `Secrets`:

```toml
APP_PASSWORD = "elegi-una-clave-larga-y-privada"
ANTHROPIC_API_KEY = "tu-clave-api"
```

No publiques estas claves en GitHub ni las envíes por chat. Podés probar el generador sin API key: usa un guion de demostración.

## Limitaciones importantes del hosting gratuito
- Streamlit Community Cloud tiene límites de CPU y memoria; un render de 60 segundos puede tardar bastante o superar recursos.
- Los archivos temporales no deben considerarse almacenamiento permanente. Descargá el MP4 al celular cuando termine.
- El hosting gratuito es para prototipos y pruebas, no una garantía de 90 videos mensuales.
- La app debe permanecer abierta mientras el render termina; esta versión todavía no tiene cola de trabajos persistente.
- La voz requiere conexión a internet.
- Verificá los datos de hoteles, precios y condiciones antes de publicar.

## Próximas mejoras
1. Cola de trabajos en segundo plano y guardado de historial.
2. Subtítulos sincronizados con la narración.
3. Música de biblioteca con licencia comercial.
4. Más escenarios y objetos 3D reales.
5. Render remoto escalable para 90 videos al mes.
