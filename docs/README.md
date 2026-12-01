# ⚽ Potrero Eterno

Manager idle de fútbol (Flask + JavaScript). Llevás tu club desde la liga más baja de tu país hasta la Liga Eterna. Los jugadores entrenan, cobran y juegan solos, incluso con la página cerrada.

**Web:** https://logo.distriseg.uy/potrero/

## Uso local

```bash
pip install -r requirements.txt
python app.py
```

Abrí http://127.0.0.1:5001. La partida se guarda en `saves/`.

## Qué tiene

- **Plantel:** rarezas, techo de nivel, rasgos, edad y retiro.
- **Partidos:** relato en vivo, goleadores, clásico y tácticas.
- **Competencias:** 8 ligas con clubes reales según tu país, copas y Copa de los Confines.
- **Club:** instalaciones, mercado y cantera con ojeadores por continente.
- **Progreso:** metas diarias, logros, eventos, vitrina, Salón de la Fama y refundación.
- **Jugadores:** cuentas, 3 espacios de guardado y partidas compartidas con código.

## Archivos

| Archivo | Contenido |
|---|---|
| `game.py` | Lógica del juego |
| `app.py` | Servidor y API |
| `clubs.py`, `names.py` | Clubes y nombres |
| `templates/`, `static/` | Interfaz |
| `tests/` | Tests (`python -m unittest discover -s tests`) |
| `tools/simulate.py` | Simulador de balance |
| `deploy/` | Publicación web (systemd + nginx) |
| `docs/MECANICAS.md` | Detalle de mecánicas y balance |

## Publicar

Ver [deploy/README-deploy.md](deploy/README-deploy.md). Para actualizar el servidor, subí el código y corré `sudo systemctl restart potrero`.
