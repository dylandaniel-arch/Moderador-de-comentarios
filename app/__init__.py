"""Moderador automático de comentarios en foros con IA."""

from dotenv import load_dotenv

# Se carga el .env aquí, al importar el paquete `app`, para que esté listo ANTES que
# cualquier módulo lea su configuración (por ejemplo, database.py lee DATABASE_URL al
# importarse). Las variables que ya existen en el entorno (docker --env-file) tienen
# prioridad: load_dotenv no las sobrescribe.
load_dotenv()
