# Publicar Potrero Eterno en https://TU_DOMINIO/potrero/

1. Copiá el proyecto a `/opt/potrero` (sin la carpeta `saves/` local).
2. Creá el entorno: `python3 -m venv venv && venv/bin/pip install -r requirements.txt`.
3. Creá un usuario sin privilegios y dale permiso de escritura sobre `/opt/potrero/saves`.
4. Copiá `deploy/potrero.service` a `/etc/systemd/system/`, cambiá el usuario y ejecutá
   `systemctl daemon-reload && systemctl enable --now potrero`.
5. Pegá `deploy/nginx-location.conf` dentro del `server` HTTPS del dominio y recargá nginx
   (`nginx -t && systemctl reload nginx`).
6. Probá `https://TU_DOMINIO/potrero/`. Cada visitante recibe su propia partida de invitado.

Notas:
- Variables: `POTRERO_WEB_MODE=1` (partida por visitante), `POTRERO_SECURE_COOKIE=1` (solo con HTTPS).
- Las partidas viven en `saves/` (guests/, users/, shares.json, secret.key): hacé copia de esa carpeta.
- Corré un solo proceso de waitress (el candado de partidas es por proceso).
