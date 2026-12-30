# English Tutor

[English](README.md) · [Русский](README.ru.md) · **Español** · [Português (BR)](README.pt-BR.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Un tutor personal de inglés que funciona dentro de un agente de IA ([Claude Code](https://claude.com/claude-code), Codex y otros). El agente prepara lecciones, pone ejercicios en archivos, corrige tus respuestas, lleva la cuenta de tus errores y te recuerda repasar.

## Primeros pasos

1. Instala uno de estos agentes e inicia sesión en él: [Claude Code](https://claude.com/claude-code), [Codex](https://developers.openai.com/codex), [Antigravity](https://antigravity.google), [Cursor / Grok](https://cursor.com/cli) o [Gemini CLI](https://geminicli.com).
2. Pídele: «Instala Python 3 si no está instalado».
3. Clona el repositorio.
4. Abre la carpeta del proyecto en Finder (macOS) o en el Explorador de archivos (Windows) y haz doble clic en `English.app` (macOS) o `English.bat` (Windows). La página se abre en el navegador.
5. Pulsa **Get started** y responde a unas preguntas. Después, el tutor te propondrá crear tu primera lección.
6. También puedes iniciar el tutor en la aplicación del agente que ya usas. Abre la aplicación, conecta la carpeta del proyecto y escribe «Empecemos».
7. También puedes trabajar con el tutor en un editor de código, como VS Code, si permite chatear con agentes. Instala el editor y la extensión de tu agente, abre la carpeta del proyecto y escribe «Empecemos» en el chat.

Después de reiniciar el ordenador, vuelve a hacer doble clic en `English.app` o `English.bat`. Si tienes varios agentes, elige uno en la parte superior del chat.

**En la terminal, sin la página:**

1. Abre una terminal en la carpeta del proyecto.
   - macOS: haz clic derecho en la carpeta en Finder y elige **Servicios** → **Nueva ventana de Terminal en la carpeta**.
   - Windows: haz clic derecho en la carpeta en el Explorador de archivos y elige **Abrir en Terminal**.
2. Escribe el comando de tu agente y pulsa Intro: `claude`, `codex`, `agy` (Antigravity), `grok` o `cursor-agent` (Cursor / Grok), `gemini`. Si no se encuentra el comando, instala la versión del agente para la terminal.
3. Escribe «Empecemos». El agente te hará unas preguntas (idioma, nivel, objetivos, profesión) y creará tu carpeta `users/<nombre>/` a partir de las plantillas.
4. Empieza a estudiar. Hay ejemplos de peticiones en [`prompts/en.md`](prompts/en.md) y, después de la configuración, en tu idioma en `prompts/<código>.md`.

Si no hay carpeta de estudiante, el agente te propondrá la configuración con tu primera petición.

**A mano, sin el agente:** crea una carpeta `users/<nombre>/`, copia en ella `templates/profile.md` y rellena los campos en lugar de los comentarios `<!-- … -->`. El agente creará los demás archivos en la primera sesión.

```bash
mkdir -p users/ana && cp templates/profile.md users/ana/
```

## Cómo funciona

1. Le escribes al agente: «quiero aprender frases para entrevistas de trabajo», «revisa: …», «repasemos las palabras antiguas». Puedes escribir en tu idioma.
2. El agente crea una lección y ejercicios. Aparecen en la página.
3. Escribes las respuestas en los campos de la página.
4. Pulsas **Check my answers**: el agente añade la corrección y actualiza tu registro de progreso.

Todo se guarda en archivos en la carpeta `users/<nombre>/` de tu ordenador. También puedes estudiar sin abrir la página web: escribe las respuestas en el archivo de ejercicios (`exercises/<fecha>-<tema>.md`, en la misma carpeta), después de las flechas `→`, y escríbele al agente «revisa».

En esta carpeta el agente solo se ocupa del inglés. Si le pides otra cosa, te sugiere con amabilidad tomar un descanso y volver a estudiar más tarde, o hablar del mismo tema en inglés. Las reglas están en la sección "English only" de [`AGENTS.md`](AGENTS.md).

Hay dos modos: **inglés general** (temas cotidianos) e **inglés profesional** (entrevistas de trabajo, reuniones con clientes, trabajar en inglés).

## Personalización

Todos tus datos personales están en tu carpeta `users/<nombre>/`, sobre todo en `profile.md`. Para cambiar el nivel, los objetivos o el idioma de las explicaciones, edita el perfil o pídeselo al agente. No hace falta tocar los skills.

La carpeta `users/` está en `.gitignore`: tus lecciones, respuestas y progreso no acaban en el repositorio.

Cómo está hecho el proyecto (carpetas, formato de los archivos, agentes compatibles): [`PROJECT.md`](PROJECT.md), en inglés.

## Licencia

[MIT](LICENSE)
