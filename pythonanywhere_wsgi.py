# Copia TODO este contenido en el archivo WSGI de PythonAnywhere
# (pestaña "Web" → sección "Code" → enlace "WSGI configuration file").
# Cambia TU_USUARIO por tu nombre de usuario de PythonAnywhere.
import sys

project_home = "/home/TU_USUARIO/meubem_web"
if project_home not in sys.path:
    sys.path.insert(0, project_home)

from run import app as application  # noqa: E402
