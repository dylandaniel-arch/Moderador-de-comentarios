"""Configuración: el .env se carga antes de que la app lea sus variables."""

import os
import subprocess
import sys
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Arranca la app como lo hace `uvicorn app.main:app`, pero con un .env de prueba.
SCRIPT = textwrap.dedent(
    """
    import sys
    import dotenv
    original = dotenv.load_dotenv
    dotenv.load_dotenv = lambda *a, **k: original(sys.argv[1])
    import app.main
    from app import database
    print(database.DATABASE_URL)
    """
)


def test_database_url_del_env_se_respeta_en_local(tmp_path):
    """Antes, database.py leía DATABASE_URL antes de cargar el .env y en local se ignoraba."""
    url = f"sqlite:///{(tmp_path / 'desde-env.db').as_posix()}"
    env_file = tmp_path / ".env"
    env_file.write_text(f"DATABASE_URL={url}\n", encoding="utf-8")

    entorno = {k: v for k, v in os.environ.items() if k != "DATABASE_URL"}
    entorno["PYTHONPATH"] = str(RAIZ)
    salida = subprocess.run(
        [sys.executable, "-c", SCRIPT, str(env_file)],
        cwd=RAIZ, env=entorno, capture_output=True, text=True, timeout=60,
    )
    assert salida.returncode == 0, salida.stderr
    assert salida.stdout.strip().splitlines()[-1] == url
