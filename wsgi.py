import os

import app as potrero


# ==========================================================
# PUNTO DE ENTRADA PARA WAITRESS / GUNICORN
# ==========================================================

# El modo web se decide por variable de entorno (POTRERO_WEB_MODE=1)
potrero.app.config["WEB_MODE"] = os.environ.get("POTRERO_WEB_MODE") == "1"

potrero.configure_web_mode()

# Igual que en __main__: la sesión necesita la clave antes del primer pedido
potrero.app.secret_key = potrero.load_secret_key()

potrero.app.config["_secret_dir"] = potrero.saves_dir()

app = potrero.app
