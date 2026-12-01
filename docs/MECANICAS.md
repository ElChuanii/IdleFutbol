# Potrero Eterno: mecánicas y balance (referencia detallada)

Manager idle de fútbol hecho con Flask. Dirigís al "Club Atlético Potrero" desde la Liga del Baldío hasta la Liga Eterna, pasando por 8 divisiones: tus once jugadores ganan experiencia solos (incluso con la página cerrada), vos los entrenás con monedas y jugás una fecha de liga o un partido de copa cada tanto.

## Cómo jugar

- Arrancás en 1-4-3-3 (después podés cambiar de formación, ver Tácticas) con un banco de 5 suplentes. Cada jugador tiene nivel, experiencia, talento (que define su rareza: Del montón, Picante, Crack o Fenómeno) y estadísticas de ataque, defensa y físico. Los suplentes también ganan XP y se pueden entrenar.
- Idle: todos ganan XP por segundo; en divisiones más altas ganan más. Si cerrás la página, el progreso offline cuenta hasta un tope de 8 horas y al volver ves un resumen.
- Entrenar: gastás monedas para darle XP extra a un jugador (botones x1 y x10).
- Jugar fecha: cada 10 segundos podés jugar una fecha de la liga (8 equipos, ida y vuelta, 14 fechas). Sin el Cuerpo técnico los partidos no se juegan offline. Ganás monedas por cada resultado.
- Divisiones (de abajo hacia arriba): Liga del Baldío, Barrial, Regional, Nacional, de Oro, Continental, de Leyendas y Eterna. Las cuatro de abajo escalan fuerza, premios y costos x1,6 por escalón; las tres de arriba solo suben la fuerza de los rivales x1,21 por escalón (premios y costos siguen x1,6). En la cima, cada temporada suma un 2% de fuerza a los rivales (hasta 10 temporadas).
- Fin de temporada: los 2 primeros ascienden, los 2 últimos descienden (salvo en los extremos) y cobrás un premio según el puesto. Ser primero en cualquier división da el título de esa liga; en la Liga Eterna, además, sos campeón y te quedás.
- Copa: cada temporada se arma una copa de eliminación directa a partido único entre vos y tus 7 rivales de liga (cuartos, semifinal y final, con sorteo fijo por temporada y división). Tiene su propio botón y comparte el cooldown de 10 segundos con la liga. Cuartos tras la fecha 3, semifinal tras la 7 y final tras la 11; con la liga terminada podés jugar lo que quede antes de pasar de temporada (si empezás la nueva con la copa viva, se pierde sin premio). Si empatan en los 90 minutos hay penales (5 pares y muerte súbita). Cada partido paga premio de ronda (50, 100 y 250 en el Baldío, escalado por división; 15 si perdés) más el bono por goles. Ganar la copa da un título y un trofeo.
- Vitrina: cada título (de liga o de copa) queda registrado con su nombre y temporada; hay 16 casilleros (liga y copa de cada división) más uno especial para la Copa de los Confines. Los títulos de partidas anteriores a la v6 se cuentan como Liga de Oro.
- Cobro de jugadores: cada jugador deja monedas en ciclos propios. A más nivel el ciclo se acorta (de 60 s en nivel 1 hasta un piso de 20 s desde el nivel 81) y el pago crece (1 moneda en nivel 1, 5 en nivel 100); la rareza multiplica el pago (Del montón x1, Picante x1,25, Crack x1,5, Fenómeno x2) y la división no influye. Los suplentes cobran igual pero tardan el doble. También cobra offline (con el tope de 8 horas). La Tienda del club acorta todos los ciclos un 3% por nivel (hasta 30%).
- Techo de nivel: cada jugador tiene un techo según su rareza, su talento dentro de la rareza y el nivel con el que llega al club (se fija al armar el plantel, al ficharlo o al subirlo de la cantera). Al llegar al techo deja de ganar XP y no se puede entrenar ("En su techo"), pero sigue cobrando y su valor de venta no cambia. Un Fenómeno que llega con 22 puede llegar a 51-54 y uno del montón a 30-33. El techo es: el mayor entre el piso de la rareza y el nivel de llegada por un multiplicador (x1,35 Del montón, x1,65 Picante, x1,95 Crack, x2,30 Fenómeno), más de 0 a 3 niveles según el talento dentro de la rareza, con un máximo de 100.

  | Llegada | Del montón | Picante | Crack | Fenómeno |
  |---|---|---|---|---|
  | Nivel 1 | 12-15 | 16-19 | 20-23 | 25-28 |
  | Nivel 10 | 14-17 | 17-20 | 20-23 | 25-28 |
  | Nivel 22 | 30-33 | 36-39 | 43-46 | 51-54 |
  | Nivel 40 | 54-57 | 66-69 | 78-81 | 92-95 |

  Las ofertas del mercado muestran su techo. Los juveniles no tienen techo propio mientras están en la cantera (solo el tope de la cantera): su techo se calcula con el nivel que tengan al subir, así que conviene formarlos hasta el tope de la cantera antes de subirlos. Cuando un titular se topea, el Plantel te avisa para que busques reemplazos en el mercado o la cantera.
- Instalaciones (pestaña Instalaciones): el Estadio genera monedas por segundo (más en divisiones altas, también offline), el Gimnasio acelera el XP idle, el Centro de entrenamiento abarata el entrenar y la Oficina de ojeadores mejora las chances de mejor rareza en el mercado y en la cantera (y acorta 3% por nivel el viaje de tus ojeadores) la Tienda del club acelera el cobro de tus jugadores y el Cuerpo técnico juega las fechas por vos (ver más abajo).
- Mercado (pestaña Mercado): cada 12 partidos de tu club (liga o copa) aparecen 4 jugadores nuevos. Podés ficharlos al banco o de titular (reemplaza a uno de la misma posición, que pasa al banco), o lanzar búsquedas pagas: hasta 3 a la vez, cada una tarda 6 partidos y trae 2 jugadores de la posición que elijas (o 3 si elegís cualquiera). Los encontrados quedan en su búsqueda hasta que los comprás o la descartás, y el refresco gratis no los borra. Podés congelar hasta 3 jugadores (entre la vidriera y las búsquedas, gratis): un congelado sobrevive a los refrescos con su precio fijo y, mientras una búsqueda tenga congelados, no se puede descartar. Solo se venden suplentes y vender siempre rinde menos que lo invertido.
- Cantera (pestaña Cantera): tenés 3 ojeadores, siempre disponibles. Mandás uno a una región (Sudamérica, Europa, África, Asia o Norteamérica) pagando un costo que depende de la región y la división; viaja una cantidad de partidos de tu club (24 base en Sudamérica; Asia 14, Europa 18, Norteamérica 29 y África 36; la Oficina los acorta 3% por nivel) y vuelve con un juvenil de 16 a 18 años. Cada región tiene su estilo: sesgo de talento y nivel, posiciones más probables, especialidades por posición (un bonus de talento de +4 % a +8 % en las posiciones ★ de la región y −3 % en las ▼: Sudamérica delanteros y arqueros, Europa defensores y mediocampistas, África delanteros, Asia delanteros y mediocampistas, Norteamérica mediocampistas y arqueros), estadísticas propias y, en Asia, crecimiento más rápido. Los juveniles se alojan en la cantera (6 lugares): no cobran, no se entrenan con monedas y ganan XP idle x1,5 hasta un tope del 80% del nivel promedio de tus titulares. Subirlos al plantel (al banco o de titular) cuesta un primer contrato del 50% de su valor; también podés venderlos, y vender rinde según la rareza (los comunes pierden plata, los cracks recuperan lo invertido y los fenómenos dan ganancia). Si la cantera está llena, el juvenil espera afuera y su ojeador sigue ocupado hasta que haya lugar. Las esperas del mercado, las búsquedas y los ojeadores cuentan partidos de tu club: solo avanzan con partidos, a mano o del cuerpo técnico (el tiempo offline sigue sumando XP, estadio y cobros).
- El juego se guarda solo en `saves/partida.json`. Formato de guardado v9: las partidas v1 a v8 se migran solas. De la v8 a la v9 se crean los contadores de por vida (con lo que se puede deducir del guardado: goles de tus jugadores, partidos, temporadas, ascensos, retiros y botines; el resto arranca en cero, el historial viejo no se reconstruye), los logros (sin cobrar), los objetivos del día (se arman en el primer tick), los efectos y el evento pendiente (vacíos), la mejor división alcanzada, la Copa de los Confines (con pasaje si ganaste una liga en las últimas 4 temporadas) y la refundación (era 1, sin Gloria). Formato v8: las partidas v1 a v7 se migran solas. De la v7 a la v8 se crean la formación (4-3-3) y el estilo (equilibrado), el rasgo de cada jugador y juvenil, las edades (los jugadores sin edad quedan entre 20 y 27 años, así que nadie declina ni se retira en unas 7 temporadas; las ofertas del mercado reciben edad y rasgo y conservan su precio), el Salón de la Fama vacío y las ofertas por tus jugadores. Formato v7: las partidas v1 a v6 se migran solas. De la v6 a la v7 se crean el estado del cuerpo técnico (apagado, sin construir), las estadísticas de carrera de cada jugador (en cero), las 3 figuras de cada rival, la tabla de goleadores (vacía), el historial de premios y tu clásico rival (el rival que ocupa el puesto 4 por fuerza). Lo demás queda igual. De la v5 a la v6 la división sube 3 (seguís en la misma liga con la misma fuerza, premios y costos; solo cambia el número), los títulos viejos pasan a trofeos de la Liga de Oro, se crea la copa de la temporada en curso y las esperas en segundos se convierten en partidos proporcionalmente (mercado 600 s = 12 partidos, búsquedas 180 s = 6, ojeadores según su región y la Oficina).

## Cuerpo técnico (juego automático)

Instalación nueva de 5 niveles (cuestan 600, 1440, 3456, 8294 y 19907). Con el interruptor "Jugar solo" encendido, juega una fecha cada 30, 25, 20, 16 o 12 minutos según el nivel, también con la página cerrada (hasta el tope offline de 8 horas: como máximo 40 partidos por tanda). Un segundo interruptor, "Pasar de temporada solo", decide si al terminar la liga arranca la temporada siguiente o espera a que lo hagas vos (en el Partido aparece "te espera para arrancar la temporada"). Si hay un partido de copa habilitado, lo juega antes que la liga para no perderla.

- Las fechas automáticas pagan el 60% (resultado más bono por goles). El premio de fin de temporada, los títulos y los ascensos no cambian.
- Avanzan las esperas del mercado, las búsquedas y los ojeadores (cuentan como partidos de tu club). Un partido a mano posterga el próximo automático, así que no se suman.
- Los partidos del cuerpo técnico no llevan relato: aparecen terminados y un aviso cuenta cómo salió. Al volver, el cartel de bienvenida suma cuántos jugó, el G-E-P, las monedas, ascensos, descensos, temporadas y trofeos.
- `POST /api/auto` con `{"enabled": bool, "season": bool}`; sin el edificio responde `success: false`.

## Goleadores y premios de temporada

- Cada rival tiene 3 figuras (nombres generados con un generador propio, sin tocar el rng del partido) que hacen sus goles con pesos 5-3-2. Tus goles los hace un jugador de campo según su ataque: el arquero no convierte.
- Liga > Goleadores: top 10 de la liga (tus jugadores resaltados; si ninguno entra se agrega tu mejor goleador aparte). Los goles de copa suman a la carrera de tus jugadores pero no a esta tabla.
- Cada jugador guarda partidos y goles de carrera y de la temporada (se ven en su detalle) y los premios que ganó.
- Premios al terminar la liga: Botín de oro (40 de monedas por escala de división, si el máximo goleador es tuyo; en empate gana tu jugador), Guante de oro (25, si tu equipo tuvo la valla menos vencida, con empates) y Revelación juvenil (15, para tu mejor jugador de 21 años o menos con 8 partidos o más, si terminás en el puesto 4 o mejor). Aparecen en el panel de fin de temporada; los rivales se listan sin premio.

## Relato en vivo

Tu partido suma entre 5 y 8 jugadas sin gol (ocasiones, atajadas, palos, córners y amarillas) además del arranque, el final del primer tiempo y el final. Salen de un generador propio (misma jugada para el mismo partido) y no cambian el resultado: solo los goles mueven el marcador. El botón "Saltar" muestra el partido terminado.

## Clásico rival

Un rival de tu liga (el 4º por fuerza) es tu clásico y te sigue de categoría con su nombre. Contra él, los partidos de liga y copa pagan +25% (resultado más bono por goles), se marca con una llama en la tabla y se lleva un historial de partidos, goles y los últimos resultados. No podés ponerle a tu club el nombre de tu clásico.

## Tácticas: formación y estilo

- Cinco formaciones: 4-3-3, 4-4-2, 3-5-2, 3-4-3 y 5-3-2. La fuerza del equipo no cambia con la formación (cada línea pesa lo mismo que en la 4-3-3: arquero 1, defensores 4, mediocampistas 3, delanteros 3, sobre promedios por línea); lo que cambia es el reparto entre ataque y defensa (sesgo: 3-4-3 x1,05, 3-5-2 x1,02, 4-4-2 x0,98, 5-3-2 x0,95). Una formación te deja usar tu mejor línea: la 5-3-2 necesita un quinto defensor decente y la 3-5-2 esconde a un defensor flojo.
- Estilo: ofensivo (x1,08), equilibrado o defensivo (x1/1,08). Suma al ataque y resta a la defensa (o al revés) sin tocar la fuerza: más goles a favor y en contra, o partidos más cerrados. Cambiarlo es gratis y se puede en cualquier momento.
- Cambiar de formación necesita suplentes de las líneas que crecen (entran los mejores del banco y salen los peores titulares de las líneas que se achican; el banco queda del mismo tamaño). Si falta uno, no cambia nada y avisa ("Te falta un MED en el banco para jugar 4-4-2"). Los cambios, los fichajes y los juveniles siguen pidiendo la misma posición.
- `POST /api/tactics` con `{"formation": "4-4-2"}` y/o `{"style": "ofensivo"}`. El estado trae `tactics` con las formaciones disponibles y los estilos. La cancha dibuja las filas según la formación (hasta 5 en una línea).

## Rasgos

- Un jugador puede tener un rasgo (o ninguno), sorteado con un generador propio según su nombre, talento y posición (misma tirada siempre). Chance por rareza: Del montón 10%, Picante 20%, Crack 35%, Fenómeno 50%.
- Goleador (MED/DEL): +8% ataque y +50% de peso al elegir quién hace los goles. Muralla (ARQ/DEF): +8% defensa. Motor: +10% físico. Líder: de titular, +2% al ataque y la defensa del equipo (no se acumula). Pibe de oro: gana 25% más de XP. Taquillero: cobra 50% más (como mínimo 1 más). Longevo: se retira 2 años más tarde y empieza a declinar 2 años después.
- Los rasgos se ven en la ficha, la lista, el detalle, las ofertas del mercado y los juveniles (con su descripción). No cambian el precio ni el valor de venta.

## Edad, retiro y Salón de la Fama

- Cada jugador tiene edad y una edad de retiro (de 35 a 38, 37 a 40 con Longevo). La edad sube un año por temporada (también la de los juveniles). Desde los 32 (34 con Longevo) pierde un 3% de sus stats por año, hasta un piso de 70%. Las ofertas del mercado traen edad de 19 a 30 años y a los 29 y 30 salen 10% y 20% más baratas. Plantel inicial: 18 a 26 años.
- El retiro es seguro y se avisa: la ficha muestra "Se retira en 2 temporadas" y "Última temporada", el Plantel avisa quién juega su última temporada y el panel de fin de temporada lista a los que se retiran al pasar de temporada. Al retirarse cobra como si lo vendieras ("despedida"). Si era titular lo reemplaza el mejor suplente de su puesto; si no hay, sube de apuro un pibe (talento 95%, 75% del nivel del retirado). Con el cuerpo técnico los retiros ocurren igual y el cartel de bienvenida los lista.
- Salón de la Fama (Liga > Salón): entra el que se retira con 60 partidos o más, 30 goles o más, 3 títulos o más, o algún premio. Puntaje: partidos + 2 x goles + 10 x títulos + 15 x premios; se guardan los 40 mejores. Los vendidos no entran.

## Ofertas por tus jugadores

- Cada 8 partidos de tu club hay un 35% de chance de que un club de la categoría de abajo ofrezca plata por uno de tus jugadores (más probable por los suplentes y por los cracks y fenómenos). Hasta 2 ofertas a la vez y 6 partidos para decidir; si vencen se retiran solas (nunca se aceptan solas, tampoco offline).
- El monto va de 45% a 80% del valor del jugador (menos si es veterano) y nunca baja de 1,2 veces lo que te daría venderlo. Aceptar por un suplente lo vende; por un titular necesita un suplente de su puesto (entra el mejor). El Mercado muestra las ofertas arriba, con punto rojo en la pestaña.
- `POST /api/bids/accept` y `POST /api/bids/reject` con `{"bid_id": n}`.

## Metas: objetivos diarios y logros

- Pestaña Metas (punto rojo cuando hay algo para cobrar) con tres vistas: Objetivos, Logros y Gloria. El juego cuenta por tu club contadores de por vida (partidos, victorias, goles, vallas invictas, goleadas, copas ganadas, clásicos, entrenamientos, fichajes, mejoras, temporadas, ascensos, botines, retiros y más); lo que da la liga y la copa del cuerpo técnico cuenta igual que lo que jugás a mano.
- Objetivos diarios: 3 por día, sorteados entre diez plantillas (jugar, ganar o golear partidos, valla invicta, entrenar, ganar cruces de copa, fichar o subir de la cantera, mejorar instalaciones, ganar plata en partidos y ganar por 3 o más goles), cada una fácil o difícil. Se renuevan a medianoche de Argentina (UTC-3, sin tocar el reloj local); lo que no cobraste se pierde. Pagan 2 y 4 partidos ganados (x la división del momento) y un cofre de 6 si cobrás los tres. Los premios y los objetivos se fijan al armarlos, con la división de ese momento.
- Logros: 21 medallas permanentes con hasta 3 escalones, que se cobran a mano (de a un escalón). Cada escalón paga 1, 2 o 4 partidos ganados de la división de ese momento y los logros de cima (Eternos, Dueños de la Eterna, Doblete, Invencibles, Club modelo, Hasta los confines) dan Gloria al completarse.
- `POST /api/objectives/claim` con `{"index": 0}` (0 a 2) o `{"bonus": true}`; `POST /api/achievements/claim` con `{"key": "debut"}`. El estado trae `objectives`, `achievements`, `stats` y `claimable_goals`.

## Eventos aleatorios

- Cada tanto (a partir de 10 partidos desde el último, con 25% de chance por partido) aparece un evento con una decisión: partido televisado, colecta de los socios, desafío del sponsor, pedido de aumento, molestia muscular, kermés o dato de un ojeador. Salen de un generador propio, nunca del rng del partido.
- Hay uno a la vez y se decide en 6 partidos; si no elegís (o jugás con el cuerpo técnico, o estás offline) se resuelve solo con la opción suave y gratis (la primera). Nunca hay lesiones graves: una molestia resta 10% por 3 partidos y se cura con el kinesiólogo.
- Se abre en una ventana propia; con "Después" queda un cartel en la cabecera ("Evento: te quedan N partidos") para volver a abrirlo. Los efectos activos se ven en el Partido y como etiquetas en la ficha del jugador (Motivado, Enojado, Molestia).
- `POST /api/event` con `{"choice": "dale"}`. El estado trae `event` (con la plata que cuesta cada opción y si podés pagarla) y `effects`.

## Copa de los Confines

- Cada 4 temporadas (la 4, 8, 12...) se juega una copa intercontinental original entre campeones de liga. El pasaje es haber ganado un título de liga (de cualquier división) y se gasta al entrar; sin pasaje esa temporada no se juega y el juego lo avisa. La pestaña Liga > Copa muestra cuántas temporadas faltan y si estás clasificado.
- Tus 7 rivales son campeones lejanos (nombres propios, 3 figuras cada uno) generados con un generador propio: de 0,90 a 1,06 de la fuerza base de tu categoría. El cuadro es de eliminación directa a partido único como la copa de la temporada: cuartos tras la fecha 5, semifinal tras la 9 y final tras la 13, con penales y el mismo cooldown de 10 segundos. Paga 150, 300 y 800 (x escala de la división) por ronda superada, 30 si perdés, más el bono por goles; el clásico no aparece. Si pasás de temporada con la copa viva, se pierde. El cuerpo técnico la juega antes que la copa de la temporada y la liga.
- Ganarla da un trofeo especial en la Vitrina y +1 de Gloria. `POST /api/confines`; el estado trae `confines` (con el cuadro en `cup` cuando está en juego).

## Refundación y Gloria

- Cuando jugaste una temporada completa en la Liga Eterna podés refundar el club (Metas > Gloria): empezás de cero en la Liga del Baldío con un plantel nuevo y ganás Gloria: 10 base, +5 por cada Liga Eterna ganada en la era, +3 por cada Copa de los Confines, hasta +10 por los demás títulos y hasta +5 por entradas al Salón de la Fama de la era. Se pierden las monedas, el plantel y el banco, la cantera, el mercado, las búsquedas y las ofertas, las instalaciones, la división, la copa y los efectos. Se conservan la vitrina y los títulos, el Salón de la Fama, el historial de premios, los contadores, los logros y objetivos, el clásico, los interruptores del cuerpo técnico, la Gloria y sus mejoras. La temporada sigue contando, así que los trofeos mantienen una sola línea de tiempo.
- No es lo mismo que Reiniciar (el botón de la cabecera, que borra toda la partida, también la Gloria): la refundación tiene su propio botón dentro de Metas > Gloria, explica qué se pierde y qué se conserva, pide escribir `REFUNDAR` y antes de aplicarse guarda una copia en `saves/partida.pre-refundacion.json`. El cuerpo técnico nunca refunda.
- Mejoras de Gloria (el nivel n+1 cuesta base x (n+1)): Mística (+40% de XP idle por nivel, hasta 10), Socios vitalicios (+40% en premios de partidos, copas y temporada, hasta 10), Herencia (+400 monedas al empezar, hasta 5), Mano de obra (-5% en instalaciones, hasta 5), Semillero (+1 punto de chance de mejores jugadores, hasta 5), Aguante (+1 hora de tope offline, hasta 4), Atajo (arrancar una división más arriba, hasta 2), Cuerpo técnico vitalicio (el edificio sobrevive) e Ídolo eterno (un jugador se queda, con nivel 1 y su talento, rasgo, edad y carrera).
- `POST /api/refound` con `{"confirm": "REFUNDAR", "keep_id": 3}` (el `keep_id` es opcional y pide Ídolo eterno) y `POST /api/glory/upgrade` con `{"key": "mistica"}`. El estado trae `prestige`.

## Instalación

```
pip install -r requirements.txt
python app.py
```

Luego abrí http://127.0.0.1:5001 en el navegador. No necesita internet ni build: todo el frontend está en `templates/index.html`, `static/app.js` y `static/style.css`.

## Simulador de balance

`tools/simulate.py` corre sesiones completas (varias horas offline más fechas) con un bot y muestra cómo progresa el club: división, nivel y talento promedio, monedas y su origen, instalaciones. No usa Flask y no toca `saves/`.

```
python tools/simulate.py --policy full --seed 1-5 --sessions 12
```

Opciones: `--sessions`, `--offline-hours`, `--rounds` (partidos por sesión: como las esperas cuentan partidos, es lo que las hace pasar), `--seed` (uno o un rango como `1-5`), `--policy` (`v1`, `facilities` o `full`), `--no-cup` (el bot no juega la copa), `--no-freeze` (no congela ofertas) `--no-auto` (el bot no compra el Cuerpo técnico: el balance de la v6 más el clásico y los premios), `--no-tactics` (el bot no cambia de estilo), `--no-bids` (el bot vende al desplazado en el acto e ignora las ofertas), `--no-aging` (nadie declina ni se retira) `--no-objectives` (el bot no cobra objetivos ni logros), `--no-events` (no hay eventos), `--no-confines` (no hay Copa de los Confines), `--prestige N` (el bot refunda hasta N veces apenas puede y gasta la Gloria en un orden fijo, solo después de la primera refundación) y `--set NOMBRE=VALOR` (pisa una constante de `game.py`, por ejemplo `RETIRE_BASE=36`; también acepta tuplas y diccionarios).

Desde la v6 el reporte usa `h_oro` (horas hasta la Liga de Oro, división 4, que era la cima de la v5) y `h_top` (hasta la Liga Eterna, división 1), y suma columnas de ligas y copas ganadas, partidos de copa y porcentaje de la plata que viene de la copa. El bot juega la copa apenas se habilita (cada partido de copa suma un cooldown) y congela las ofertas deseables que no puede pagar todavía (y suelta las que dejaron de servirle).

Desde la v7 el bot compra el Cuerpo técnico con la misma regla que las otras instalaciones (cuando cuesta menos del 30% de sus monedas) y lo deja jugando solo con `set_auto(True, True)`. El origen de la plata suma el rubro `auto` (columna `%auto`) y se informa `p.auto`, los partidos que jugó el cuerpo técnico. Los premios y el clásico suman en `matches`.

Con `--no-v4` el bot no lanza búsquedas ni manda ojeadores (ya no reproduce el balance de la v3, porque el bot ahora decide por techo). Con `--no-cap` el techo vale 100 para todos (el balance de la v4, con el bot nuevo). Con la política `full` el bot usa las búsquedas y la cantera: lanza búsquedas por la posición de su titular más flojo, manda ojeadores rotando regiones mientras el costo no supere el 25% de sus monedas, vende los juveniles que no mejoran a un titular y sube los demás cuando llegan al tope de la cantera. Desde la v5 el bot compara jugadores por su potencial (talento por el crecimiento hasta el techo): compra una oferta si su potencial supera en 8% al de su peor titular, vende los juveniles cuyo potencial no alcanza y solo entrena a los que no llegaron a su techo.

Con `--no-player-income` el simulador apaga el cobro de jugadores y no compra la Tienda (el balance de la v2), para comparar. Criterio de balance del cobro: la llegada a división 1 (`h_div1`, horas promedio sobre las semillas 1-60) no puede acelerarse más del 20% respecto de correr con `--no-player-income`. Números medidos: con `--sessions 12` (8 h offline) h_div1 pasa de 37,6 h a 33,1 h (12% más rápido) y con `--sessions 40 --offline-hours 2 --rounds 20` de 21,7 h a 18,3 h (16% más rápido); en las primeras 3 sesiones los jugadores aportan cerca del 45% de las monedas.

Criterio de balance de la v4 (búsquedas y cantera): la llegada a división 1 (`h_div1`, semillas 1-60, política `full`) no puede acelerarse más del 15% respecto de `--no-v4`. Números medidos: con `--sessions 12` h_div1 pasa de 34,72 h a 31,68 h (8,8% más rápido) y con `--sessions 40 --offline-hours 2 --rounds 20` de 19,32 h a 19,01 h (1,6% más rápido).

Ajuste de fuerza (después de la v4): la fuerza del equipo es el promedio de OVR de los 11 titulares; el ataque sale de mediocampistas y delanteros y la defensa del arquero, defensores y mediocampistas (escalados a esa fuerza). Los rivales van de 0,80 a 1,10 de la fuerza base de la división (antes 1,20). Con un plantel real atascado en la Liga Regional la chance de ascenso pasó de 5% a 58%, y en el simulador `--sessions 12` h_div1 bajó de 31,68 h a 23,24 h.

Criterio de balance de la v5 (techo de nivel): con la política `full` y `--sessions 12` (semillas 1-60) h_div1 promedio es 31,13 h con techo y 23,52 h con `--no-cap`, y las 60 semillas llegan a división 1 (ninguna pasa de 6 sesiones). El techo alarga el camino a división 1 porque obliga a renovar el plantel en vez de solo entrenarlo.

Criterio de balance de la v6 (8 divisiones, copas y esperas en partidos): con la política `full`, semillas 1-60 y `--sessions 12`, h_oro promedio es 31,26 h (la v5 daba 31,13 h para la misma cima; margen del 15%), h_top 71,4 h y las 60 semillas llegan a la Liga Eterna. Con `--sessions 40 --offline-hours 2 --rounds 20`, h_oro 17,2 h y h_top 45,4 h (60/60). La copa aporta entre 2,6% y 3,7% de la plata. Las tres divisiones nuevas no se tocaron para tapar nada: su dificultad sale de la fórmula del plan.

Criterio de balance de la v7 (cuerpo técnico, premios y clásico), política `full`, semillas 1-120 (dos tandas de 60 para promediar el ruido: el h_oro cambia de a sesiones enteras):

1. `--no-auto` contra la v6 (`--sessions 12`): h_oro 31,7 h contra 32,9 h (-3,4%) y h_top 70,5 h contra 70,5 h (0%); 120/120 llegan a la Liga Eterna. Con `--sessions 40 --offline-hours 2 --rounds 20` (semillas 1-60): h_oro 16,6 h contra 17,1 h y h_top 45,8 h contra 46,7 h. Para quedar dentro del margen de ±5% hubo que bajar `CLASSIC_REWARD_MULT` de 2 (el plan) a 1,25 y los premios de temporada a 40/25/15: con 1,5 y los premios del plan (100/60/40) el h_oro bajaba 8%.
2. Con el cuerpo técnico encendido: h_oro 32,3 h y h_top 69,7 h (`--sessions 12`); 17,4 h y 45,3 h (`--sessions 40 --offline-hours 2 --rounds 20`). Es decir, no acelera más de 1,5% el h_top y el h_oro queda 2-3% más lento (el bot gasta monedas en construirlo). Juega unos 300 partidos por semilla y aporta cerca del 8% de la plata.

Criterio de balance de la v8 (tácticas, rasgos, edad y ofertas), política `full`, semillas 1-60, `--sessions 12` (la referencia con la fase A era h_oro 32,8 h y h_top 70,4 h, 60/60):

1. Por defecto: h_oro 33,1 h (+0,8%) y h_top 73,3 h (+4,1%); 60/60 llegan a la Liga Eterna. La edad es lo que más pesa: con `--no-aging` el h_top da 66,4 h (los rasgos, las tácticas y las ofertas lo aceleran, la edad lo frena 10%).
2. `--no-tactics`: h_oro 32,8 h y h_top 76,4 h, es decir las tácticas aceleran el h_top 4% (menos del 5%: son sabor, no un power-up). El bot pone estilo ofensivo si su fuerza alcanza a la del próximo rival y defensivo si no; la formación queda en 4-3-3.
3. `--no-bids`: h_oro 30,7 h y h_top 75,1 h; con las ofertas el h_top mejora 2,4% (menos del 5%) y aportan 4,1% de la plata (menos del 6%). El bot guarda hasta 3 suplentes en vez de vender al desplazado, acepta toda oferta por un suplente y ninguna por un titular.
4. Guarda de frustración (sesiones 9 a 12, club asentado en la cima): 0,82 retiros por temporada (máximo 2). Los avisos (2 temporadas antes) y el reemplazo automático están; el bot también compra y busca reemplazos para los que se van a retirar. Aun así el bot es peor que una persona avisada: 55% de sus retiros terminan con un pibe de apuro y en la Liga Eterna lo descienden en 29% de las temporadas (6% con `--no-aging`). Una temporada con 3 o más retiros no es peor que el promedio (8 descensos en 42 temporadas con ola, 19%). Por eso se subieron `EMERGENCY_LEVEL_RATIO` a 0,9 y `EMERGENCY_TALENT` a 1,1: el pibe de apuro llega mejor y el descenso en la cima baja a 19%, con h_top 70,0 h.

Cambios sobre el plan: `RETIRE_BASE` pasó de 34 a 35 (el retiro queda entre los 35 y los 38 años) y `BID_CHANCE` de 0,5 a 0,35 para que las ofertas queden por debajo del 6% de la plata. Con `RETIRE_BASE=34` (y `BID_CHANCE=0,4`) el h_top daba 75,0 h; con 36, 74,4 h.

Criterio de balance de la v9 (metas, eventos, Confines y refundación), política `full`, semillas 1-60, `--sessions 12` (la referencia de la fase B es h_oro 32,2 h y h_top 70,0 h, 60/60):

1. Por defecto: h_oro 29,3 h (-9,0%) y h_top 65,0 h (-7,1%); 60/60 llegan a la Liga Eterna. Reparto de la plata: objetivos 1,0%, logros 0,85%, eventos 1,5% y Confines 0,8% (topes del plan: 5%, 3%, 2% y 3%). Con las semillas 1-240 la referencia es 32,3 h y 70,6 h y el resultado 29,7 h (-8,1%) y 65,3 h (-7,5%).
2. `--no-objectives --no-events --no-confines`: h_oro 32,2 h y h_top 70,0 h, idéntico a la fase B (las metas no tocan nada si no se usan; las 467 pruebas anteriores pasan sin cambios).
3. `--sessions 36 --prestige 2` (semillas 1-60): la era 1 llega a la cima en 62,1 h, la era 2 en 51,1 h (0,82 de la era 1, dentro de 0,60 a 0,85) y la era 3 en 47,7 h. La Gloria ganada por las dos refundaciones es de unos 57 en promedio.
4. Copa de los Confines: entre las ediciones jugadas en la Liga Eterna (188 en las semillas 1-60) el bot la gana el 16,5% de las veces (criterio: entre 10% y 40%).

Cambios sobre el plan: `ACH_REWARD` quedó en (1, 2, 4) en vez de (5, 10, 20) (los logros pagan mucho al principio, cuando ganar un partido vale 60: con (3, 6, 12) el h_oro seguía 13% más rápido y con (1, 2, 4) queda dentro del margen; el valor real de los logros es la Gloria); los rivales de los Confines van de 0,90 a 1,06 de la fuerza base (`CONFINES_BASE` 0,90 y `CONFINES_STEP` 0,02) en vez de 1,00 a 1,30, con lo que el bot la ganaba solo el 5% de las veces; y Mística y Socios dan +40% por nivel en vez de +10% (con +10% la era 2 era solo 4% más rápida que la 1). La Gloria de los logros de la primera era no se gasta en el simulador para medir el balance de una sola era. El plan ponía el trofeo de los Confines como un casillero más del estante; va aparte (`trophies.confines`) para no romper los 16 casilleros de la vitrina.

## Tests

```
python -m unittest discover -s tests -v
```
