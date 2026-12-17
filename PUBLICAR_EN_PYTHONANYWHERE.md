# Publicar Meu Bem en PythonAnywhere (gratis)

Al terminar tendrás una dirección como `https://TU_USUARIO.pythonanywhere.com` que tu cliente
puede abrir desde cualquier navegador, sin instalar nada.

Archivo a subir: **`meubem_web.zip`** (está en esta misma carpeta). Ya incluye el `.env`
con la clave secreta y la contraseña del administrador.

---

## 1. Crea tu cuenta
1. Entra a https://www.pythonanywhere.com y elige **Pricing & signup → Create a Beginner account** (gratis).
2. El **nombre de usuario** será parte de la dirección (`usuario.pythonanywhere.com`). Elige algo como `meubem`
   o `chocolatesmeubem`.

## 2. Sube el proyecto
1. En el panel, ve a la pestaña **Files**.
2. Clic en **Upload a file** y sube `meubem_web.zip`.
3. Ve a la pestaña **Consoles → Bash** y escribe:
   ```
   unzip meubem_web.zip
   ```
   Se crea la carpeta `/home/TU_USUARIO/meubem_web`.

## 3. Instala las librerías
En la misma consola Bash:
```
mkvirtualenv --python=python3.11 meubem
pip install -r ~/meubem_web/requirements.txt
```
(Si `python3.11` no existe, usa la versión más nueva que te ofrezca, mínimo 3.10.)

## 4. Crea la aplicación web
1. Pestaña **Web → Add a new web app → Next**.
2. Elige **Manual configuration** (NO "Flask") → la misma versión de Python del paso 3 → **Next**.
3. En la sección **Virtualenv**, escribe `meubem` y confirma.
4. En la sección **Code**, abre el enlace **WSGI configuration file**, borra todo su contenido y pega
   el contenido del archivo `pythonanywhere_wsgi.py`, cambiando `TU_USUARIO` por tu usuario. Guarda (**Save**).
5. (Opcional, más rápido) En **Static files** agrega:
   - URL: `/static/`
   - Directory: `/home/TU_USUARIO/meubem_web/meubem/static`
6. Arriba, presiona el botón verde **Reload**.

## 5. ¡Listo!
Abre `https://TU_USUARIO.pythonanywhere.com` y comparte ese enlace con tu cliente.

- Panel de administración: `https://TU_USUARIO.pythonanywhere.com/admin`
  El correo y la contraseña están en el archivo `.env` (líneas `ADMIN_EMAIL` y `ADMIN_PASSWORD`).
  No compartas ese archivo.

## Cómo actualizar la página después de hacer cambios
1. Sube el archivo modificado desde **Files** (reemplazándolo dentro de `meubem_web`).
2. Pestaña **Web → Reload**.

No borres la carpeta `instance/` en el servidor: ahí vive la base de datos con los pedidos.

## Notas
- El plan gratuito pide entrar a la pestaña **Web** y presionar **"Run until 3 months from today"**
  cada 3 meses para que la página no se apague.
- La franja amarilla "Sitio de demostración" se quita cambiando `DEMO_MODE=0` en `.env` (y Reload).
  Hazlo solo cuando ya tengas precios reales y una forma de cobro.
