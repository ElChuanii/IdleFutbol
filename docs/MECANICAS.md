# Potrero Eterno: mecánicas y balance (referencia detallada)

Manager idle de fútbol hecho con Flask. Dirigís al "Club Atlético Potrero" desde la Liga del Baldío hasta la Liga Eterna, pasando por 8 divisiones: tus once jugadores ganan experiencia solos (incluso con la página cerrada), vos los entrenás con monedas y jugás una fecha de liga o un partido de copa cada tanto.

## Cómo jugar

- Arrancás en 1-4-3-3 (después podés cambiar de formación, ver Tácticas) con un banco de 11 suplentes. Cada jugador tiene nivel, experiencia, talento (que define su rareza: Del montón, Picante, Crack o Fenómeno) y estadísticas de ataque, defensa y físico. Los suplentes también ganan XP y se pueden entrenar.
- Idle: todos ganan XP por segundo; en divisiones más altas ganan más. Si cerrás la página, el progreso offline cuenta hasta un tope de 8 horas y al volver ves un resumen.
- Entrenar: gastás monedas para darle XP extra a un jugador (botones x1 y x10).
- Jugar fecha: cada 1 segundo podés jugar una fecha de la liga (8 equipos, ida y vuelta, 14 fechas). Sin el Cuerpo técnico los partidos no se juegan offline. Ganás monedas por cada resultado.
- Divisiones (de abajo hacia arriba): Liga del Baldío, Barrial, Regional, Nacional, de Oro, Continental, de Leyendas y Eterna. Las cuatro de abajo escalan fuerza, premios y costos x1,6 por escalón; las tres de arriba solo suben la fuerza de los rivales x1,21 por escalón (premios y costos siguen x1,6). En la cima, cada temporada suma un 2% de fuerza a los rivales (hasta 10 temporadas).
- Fin de temporada: los 2 primeros ascienden, los 2 últimos descienden (salvo en los extremos) y cobrás un premio según el puesto. Ser primero en cualquier división da el título de esa liga; en la Liga Eterna, además, sos campeón y te quedás.
- Copa: cada temporada se arma una copa de eliminación directa a partido único entre vos y tus 7 rivales de liga (cuartos, semifinal y final, con sorteo fijo por temporada y división). Tiene su propio botón y comparte el cooldown de 1 segundo con la liga. Cuartos tras la fecha 3, semifinal tras la 7 y final tras la 11; con la liga terminada podés jugar lo que quede antes de pasar de temporada (si empezás la nueva con la copa viva, se pierde sin premio). Si empatan en los 90 minutos hay penales (5 pares y muerte súbita). Cada partido paga premio de ronda (50, 100 y 250 en el Baldío, escalado por división; 15 si perdés) más el bono por goles. Ganar la copa da un título y un trofeo.
- Vitrina: cada título (de liga o de copa) queda registrado con su nombre y temporada; hay 16 casilleros (liga y copa de cada división) más uno especial para la Copa de los Confines. Los títulos de partidas anteriores a la v6 se cuentan como Liga de Oro.
- Escudos: el diseño "Estrellitas" (índice 21) cubre el fondo con unas 52 estrellas chicas; no entra en los escudos automáticos.
- Cobro de jugadores: cada jugador deja monedas en ciclos propios. A más nivel el ciclo se acorta (de 30 s en nivel 1 hasta un piso de 10 s desde el nivel 81) y el pago crece (1 moneda en nivel 1, 5 en nivel 100, pero cada ciclo paga la mitad, `PLAYER_PAY_SCALE` = 0,5: los decimales se acumulan por jugador y el aviso "+X" sale solo cuando se acredita una moneda entera); la rareza multiplica el pago (Del montón x1, Picante x1,25, Crack x1,5, Fenómeno x2) y la división no influye. Los suplentes cobran igual pero tardan el doble, con un tope de 30 s: nadie espera más que eso entre cobros. También cobra offline (con el tope de 8 horas). La Tienda del club acorta todos los ciclos un 3% por nivel (hasta 30%).
- Techo de nivel: cada jugador tiene un techo según su rareza, su talento dentro de la rareza y el nivel con el que llega al club (se fija al armar el plantel, al ficharlo o al subirlo de la cantera). Al llegar al techo deja de ganar XP y no se puede entrenar ("En su techo"), pero sigue cobrando y su valor de venta no cambia. Un Fenómeno que llega con 22 puede llegar a 51-54 y uno del montón a 30-33. El techo es: el mayor entre el piso de la rareza y el nivel de llegada por un multiplicador (x1,35 Del montón, x1,65 Picante, x1,95 Crack, x2,30 Fenómeno), más de 0 a 3 niveles según el talento dentro de la rareza, con un máximo de 100.

  | Llegada | Del montón | Picante | Crack | Fenómeno |
  |---|---|---|---|---|
  | Nivel 1 | 12-15 | 16-19 | 20-23 | 25-28 |
  | Nivel 10 | 14-17 | 17-20 | 20-23 | 25-28 |
  | Nivel 22 | 30-33 | 36-39 | 43-46 | 51-54 |
  | Nivel 40 | 54-57 | 66-69 | 78-81 | 92-95 |

  Las ofertas del mercado muestran su techo. Los juveniles no tienen techo propio mientras están en la cantera (solo el tope de la cantera): su techo se calcula con el nivel que tengan al subir, así que conviene formarlos hasta el tope de la cantera antes de subirlos. Cuando un titular se topea, el Plantel te avisa para que busques reemplazos en el mercado o la cantera.
- País de cada club: junto al nombre de cada club (tabla, Última fecha, copas, goleadores, Partido) aparece su bandera con el país en el tooltip, y la ficha del equipo muestra el nombre completo. En las categorías nacionales es el país de la liga; en las continentales y mundiales, el del club real (o uno determinista si el nombre es generado).
- Instalaciones (pestaña Instalaciones): el Estadio genera monedas por segundo (más en divisiones altas, también offline), el Gimnasio acelera el XP idle, el Centro de entrenamiento abarata el entrenar y la Oficina de ojeadores mejora las chances de mejor rareza en el mercado y en la cantera (y acorta 3% por nivel el viaje de tus ojeadores) la Tienda del club acelera el cobro de tus jugadores y el Cuerpo técnico juega las fechas por vos (ver más abajo).
- Mercado (pestaña Mercado): cada 12 partidos de tu club (liga o copa) aparecen 4 jugadores nuevos. Podés ficharlos al banco o de titular (reemplaza a uno de la misma posición, que pasa al banco), o lanzar búsquedas pagas: hasta 3 a la vez, cada una tarda 6 partidos y trae 2 jugadores de la posición que elijas (o 3 si elegís cualquiera). Los encontrados quedan en su búsqueda hasta que los comprás o la descartás, y el refresco gratis no los borra. Podés congelar hasta 3 jugadores (entre la vidriera y las búsquedas, gratis): un congelado sobrevive a los refrescos con su precio fijo y, mientras una búsqueda tenga congelados, no se puede descartar. Solo se venden suplentes y vender siempre rinde menos que lo invertido.
- Cantera (pestaña Cantera): tenés 3 ojeadores, siempre disponibles. Mandás uno a una región (Sudamérica, Europa, África, Asia o Norteamérica) pagando un costo que depende de la región y la división; viaja una cantidad de partidos de tu club (24 base en Sudamérica; Asia 14, Europa 18, Norteamérica 29 y África 36; la Oficina los acorta 3% por nivel) y vuelve con un juvenil de 16 a 18 años. Cada región tiene su estilo: sesgo de talento y nivel, posiciones más probables, especialidades por posición (un bonus de talento de +4 % a +8 % en las posiciones ★ de la región y −3 % en las ▼: Sudamérica delanteros y arqueros, Europa defensores y mediocampistas, África delanteros, Asia delanteros y mediocampistas, Norteamérica mediocampistas y arqueros), estadísticas propias y, en Asia, crecimiento más rápido. Los juveniles se alojan en la cantera (6 lugares): no cobran, no se entrenan con monedas y ganan XP idle x1,5 hasta un tope del 80% del nivel promedio de tus titulares. Subirlos al plantel (al banco o de titular) cuesta un primer contrato del 50% de su valor; también podés venderlos, y vender rinde según la rareza (los comunes pierden plata, los cracks recuperan lo invertido y los fenómenos dan ganancia). Entrenar juveniles: con monedas (3 veces lo que cuesta entrenar a un titular de su nivel, con el descuento del Centro de entrenamiento) cada sesión da la XP de un entrenamiento normal, sin el x1,5 y solo hasta el tope de la cantera, y +0,4% de talento (hasta +8% por juvenil y nunca más que el máximo de Fenómeno); si el talento cruza el límite de rareza, sube de rareza y su techo al subir crece. Si ya está en el tope y sin margen de potencial no se puede entrenar. Si la cantera está llena, el juvenil espera afuera y su ojeador sigue ocupado hasta que haya lugar. Las esperas del mercado, las búsquedas y los ojeadores cuentan partidos de tu club: solo avanzan con partidos, a mano o del cuerpo técnico (el tiempo offline sigue sumando XP, estadio y cobros).
- El juego se guarda solo en `saves/partida.json`. Formato de guardado v9: las partidas v1 a v8 se migran solas. De la v8 a la v9 se crean los contadores de por vida (con lo que se puede deducir del guardado: goles de tus jugadores, partidos, temporadas, ascensos, retiros y botines; el resto arranca en cero, el historial viejo no se reconstruye), los logros (sin cobrar), los objetivos del día (se arman en el primer tick), los efectos y el evento pendiente (vacíos), la mejor división alcanzada, la Copa de los Confines (con pasaje si ganaste una liga en las últimas 4 temporadas) y la refundación (era 1, sin Gloria). Formato v8: las partidas v1 a v7 se migran solas. De la v7 a la v8 se crean la formación (4-3-3) y el estilo (equilibrado), el rasgo de cada jugador y juvenil, las edades (los jugadores sin edad quedan entre 20 y 27 años, así que nadie declina ni se retira en unas 7 temporadas; las ofertas del mercado reciben edad y rasgo y conservan su precio), el Salón de la Fama vacío y las ofertas por tus jugadores. Formato v7: las partidas v1 a v6 se migran solas. De la v6 a la v7 se crean el estado del cuerpo técnico (apagado, sin construir), las estadísticas de carrera de cada jugador (en cero), las 3 figuras de cada rival, la tabla de goleadores (vacía), el historial de premios y tu clásico rival (el rival que ocupa el puesto 4 por fuerza). Lo demás queda igual. De la v5 a la v6 la división sube 3 (seguís en la misma liga con la misma fuerza, premios y costos; solo cambia el número), los títulos viejos pasan a trofeos de la Liga de Oro, se crea la copa de la temporada en curso y las esperas en segundos se convierten en partidos proporcionalmente (mercado 600 s = 12 partidos, búsquedas 180 s = 6, ojeadores según su región y la Oficina).

## Cuerpo técnico (juego automático)

Instalación nueva de 5 niveles (cuestan 600, 1440, 3456, 8294 y 19907). Con el interruptor "Jugar solo" encendido, juega una fecha cada 30, 25, 20, 16 o 12 minutos según el nivel, también con la página cerrada (hasta el tope offline de 8 horas: como máximo 40 partidos por tanda). Un segundo interruptor, "Pasar de temporada solo", decide si al terminar la liga arranca la temporada siguiente o espera a que lo hagas vos (en el Partido aparece "te espera para arrancar la temporada"). Si hay un partido de copa habilitado, lo juega antes que la liga para no perderla.

- Las fechas automáticas pagan el 60% (resultado más bono por goles). El premio de fin de temporada, los títulos y los ascensos no cambian.
- Avanzan las esperas del mercado, las búsquedas y los ojeadores (cuentan como partidos de tu club). Un partido a mano posterga el próximo automático, así que no se suman.
- Los partidos del cuerpo técnico no llevan relato: aparecen terminados y un aviso cuenta cómo salió. Al volver, el cartel de bienvenida suma cuántos jugó, el G-E-P, las monedas, ascensos, descensos, temporadas y trofeos.
- `POST /api/auto` con `{"enabled": bool, "season": bool}`; sin el edificio responde `success: false`.

## Goleadores y premios de temporada

- Cada rival tiene 3 figuras (nombres generados con un generador propio, sin tocar el rng del partido) que hacen sus goles con pesos 5-3-2. Tus goles los hace un jugador de campo según su ataque: el arquero no convierte.
- Ver equipos: tocá una fila de la tabla, un equipo de la Última fecha o el rival del Partido y se abre su ficha: fuerza contra la tuya, partidos contra vos y el próximo, goleadores y un plantel de 16 (11 titulares y 5 suplentes) que es cosmético y determinista por temporada (sin tocar el rng), con sus 3 figuras marcadas con ★. Desde ahí podés ofertar por un jugador rival: Baja (x1,0 del precio de mercado, 25% de aceptar), Justa (x1,4, 60%) o Irresistible (x2,0, 95%); las figuras cuestan +50%. Solo se paga si aceptan, necesitás lugar en el banco, podés fichar hasta 2 jugadores de rivales por temporada, un intento por jugador (si rechaza, queda cerrado hasta la próxima temporada) y el clásico no vende. Cada jugador comprado baja 3% la fuerza de ese rival.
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
- Tus 7 rivales son campeones lejanos (nombres propios, 3 figuras cada uno) generados con un generador propio: de 0,90 a 1,06 de la fuerza base de tu categoría. El cuadro es de eliminación directa a partido único como la copa de la temporada: cuartos tras la fecha 5, semifinal tras la 9 y final tras la 13, con penales y el mismo cooldown de 1 segundo. Paga 150, 300 y 800 (x escala de la división) por ronda superada, 30 si perdés, más el bono por goles; el clásico no aparece. Si pasás de temporada con la copa viva, se pierde. El cuerpo técnico la juega antes que la copa de la temporada y la liga.
- Ganarla da un trofeo especial en la Vitrina y +1 de Gloria. `POST /api/confines`; el estado trae `confines` (con el cuadro en `cup` cuando está en juego).

## Refundación y Gloria

- Cuando jugaste una temporada completa en la Liga Eterna podés refundar el club (Metas > Gloria): empezás de cero en la Liga del Baldío con un plantel nuevo y ganás Gloria: 10 base, +5 por cada Liga Eterna ganada en la era, +3 por cada Copa de los Confines, hasta +10 por los demás títulos y hasta +5 por entradas al Salón de la Fama de la era. Se pierden las monedas, el plantel y el banco, la cantera, el mercado, las búsquedas y las ofertas, las instalaciones, la división, la copa y los efectos. Se conservan la vitrina y los títulos, el Salón de la Fama, el historial de premios, los contadores, los logros y objetivos, el clásico, los interruptores del cuerpo técnico, la Gloria y sus mejoras. La temporada sigue contando, así que los trofeos mantienen una sola línea de tiempo.
- No es lo mismo que Reiniciar (el botón de la cabecera, que borra toda la partida, también la Gloria): la refundación tiene su propio botón dentro de Metas > Gloria, explica qué se pierde y qué se conserva, pide escribir `REFUNDAR` y antes de aplicarse guarda una copia en `saves/partida.pre-refundacion.json`. El cuerpo técnico nunca refunda.
- Bono de era (v37): desde la segunda era (apenas refundás) todos los ingresos valen x3, y sigue en x3 en la 3ª, 4ª... (no se acumula). Se aplica en `earn()` (estadio, cobro de jugadores, premios de partidos, copas, temporada y premios individuales) y en los pagos directos de sponsor, objetivos y bonus, logros y donaciones/datos de eventos; las vistas (monedas por segundo, panel de economía, "Cobra $X cada Ys", previews de instalaciones, premios de copa, recompensas) muestran ya el valor x3 con `inc()`. No se multiplican préstamos, ventas, ofertas aceptadas ni retiros. El recorte del 20% de cada préstamo se calcula sobre el ingreso ya multiplicado. Sin cambio de versión de guardado.
- Mejoras de Gloria (el nivel n+1 cuesta base x (n+1)): Mística (+40% de XP idle por nivel, hasta 10), Socios vitalicios (+40% en premios de partidos, copas y temporada, hasta 10), Herencia (+400 monedas al empezar, hasta 5), Mano de obra (-5% en instalaciones, hasta 5), Semillero (+1 punto de chance de mejores jugadores, hasta 5), Aguante (+1 hora de tope offline, hasta 4), Atajo (arrancar una división más arriba, hasta 2), Cuerpo técnico vitalicio (el edificio sobrevive) e Ídolo eterno (un jugador se queda, con nivel 1 y su talento, rasgo y carrera; renace con 14 años, queda marcado como eterno (`eternal`), nunca se retira y no sufre el declive por edad).
- `POST /api/refound` con `{"confirm": "REFUNDAR", "keep_id": 3}` (el `keep_id` es opcional y pide Ídolo eterno) y `POST /api/glory/upgrade` con `{"key": "mistica"}`. El estado trae `prestige`.

- Leyendas de 200: la primera vez que un jugador de tu plantel llega al nivel 200 (solo por entrenamiento especial) suma +5 de Gloria al instante, una sola vez por jugador (marca `glory_200`, que sobrevive al guardado y al Ídolo eterno). Cuenta el contador `legends_200` y el logro "Leyendas de 200" (1, 3 y 5 jugadores; el último escalón da +2 de Gloria). Una partida vieja con un jugador ya en 200 lo cobra en la próxima XP que reciba.

## Estado de forma

- Cada jugador de tu plantel (titulares y suplentes) está En forma (x1,08 en su aporte a la fuerza), Normal (x1,00) o en Mal momento (x0,92). Los nuevos arrancan Normal; las partidas viejas sin el dato también.
- Después de cada partido de tu club (liga, copa, Confines, clásico y los que juega el cuerpo técnico): En forma baja a Mal momento con 20%; Normal sube a En forma con 35% (no se puede hacer nada, solo esperar); Mal momento pasa a Normal con 30%.
- Motivar (`POST /api/player/motivate` con `{"player_id": 3}`): solo a quien está en Mal momento, hasta 2 por partido para todo el club. El jugador pasa a En forma de inmediato y juega así el próximo partido; después rigen las reglas normales. El contador se reinicia al jugarse un partido. El estado trae `motivations_left` y `motivate_limit`; cada jugador trae `form`, `form_name`, `form_factor` y `can_motivate`. Se guarda en `form`, `motivated` y `motivations_used` (opcionales).
- Los cambios de forma usan `private_rng`, nunca `self.rng`.

## Nivel 200 (v25)

- `MAX_LEVEL` = 200 y `OVR_MAX` = 200. Los techos naturales (talento, fichajes, cantera, mercado, rivales) siguen en `NATURAL_MAX_LEVEL` = 100: solo el entrenamiento especial pasa de 100. Ataque, defensa, físico y OVR nunca superan 200.
- El costo de entrenar es exponencial (x1,07 por nivel) hasta el 100 y de ahí sigue lineal con la pendiente del 100 (nivel 150: 36.493, nivel 200: 64.876). XP y cobro siguen sus fórmulas; el valor crece con el costo acumulado de entrenar.
- Botón "Max" junto a x1/x10: entrena de una sola compra hasta el techo o hasta donde alcanza la plata (`times: "max"` en `/api/train` y `/api/academy/train`, tope de 10.000 pasos). La ficha muestra `train_max_steps` y `train_max_cost` (simulados sin tocar el estado ni el rng).

## Max en instalaciones (v26)

- Cada instalación (Estadio, Gimnasio, Centro de entrenamiento, Oficina de ojeadores, Tienda, Cuerpo técnico) tiene un botón "Max ($total) · +N": compra mejoras seguidas hasta el nivel máximo o hasta donde alcanza la plata (`times: "max"` en `/api/facility/upgrade`; también acepta 1). Usa el mismo paso que la mejora simple (precio con el descuento de Gloria, misión de construir, adelanto del cuerpo técnico), no usa `self.rng` y deja una sola línea en la crónica. La vista trae `max_steps` y `max_cost` (simulados sin tocar el estado). Las mejoras de Gloria no se tocaron.

## Entrenamiento especial

- Un jugador del plantel de 24 años o menos que llegó a su techo (y no está en el nivel máximo, 200) puede ir a entrenamiento especial desde su ficha. Cuesta 15 veces un entrenamiento común de su nivel (`SPECIAL_TRAINING_COST_MULT`, ya con el descuento del Centro de entrenamiento).
- Durante 5 partidos de tu club (`SPECIAL_TRAINING_MATCHES`) no está disponible: un titular deja el puesto vacío (aporta cero a la fuerza), no suma partidos ni goles, no hace goles, no se entrena ni se motiva, no se vende y no se puede poner de titular. Su forma queda congelada. Si es titular podés cambiarlo por un suplente.
- Al terminar el quinto partido el techo sube de 3 a 15 niveles (tope en el nivel máximo, 200). Al empezar se sortea y se guarda la ganancia: sale del rendimiento (60% la temporada actual y 40% la anterior: participación y, en mediocampistas y delanteros, goles por partido contra 0,3 y 0,6; la forma suma o resta 0,1) más un ajuste de -1, 0 o +1 con un generador propio, sin tocar el rng del partido.
- El guardado agrega `special_training`, `special_training_gain`, `last_season_matches` y `last_season_goals` (opcionales, sin cambio de versión: sin claves, no hay entrenamiento y la temporada anterior no cuenta). El banco ahora tiene 8 lugares (11 desde v36).

## Mejor equipo (v29)

- El botón "Mejor equipo" (Plantel, junto a la formación y el estilo; `POST /api/lineup/best`) arma el mejor once con la formación actual entre los titulares y suplentes disponibles. Los que están en entrenamiento especial no cuentan: salen del once si hay otro de su posición. Cada puesto lo ocupa alguien de su posición (no hay reconversión; si no hay reemplazo disponible, el puesto sigue vacío).
- Compara con la misma cuenta del partido (`team_power`: forma, rasgo líder, inclinación) probando cambios titular-suplente hasta que ninguno sube la fuerza; es determinista (empata por id) y no usa `self.rng`. Si ya está el mejor, dice "Ya tenés el mejor equipo disponible." y no cambia nada. La vista trae `best_xi_gain` (cuánto sube la fuerza) y el botón se resalta cuando es mayor que 0. No hay cambio en el guardado ni en el simulador.

## Fin de temporada completa los procesos (v31)

- Al pasar de temporada (`next_season`, el único camino: juego normal, auto, offline y simulador), antes de cambiar de división y reiniciar las estadísticas, se completan al instante solo tres procesos: los entrenamientos especiales en curso (mismo código que al jugar el último partido, `finish_special_training`), las misiones de ojeadores (`resolve_missions` + `settle_academy`, con las mismas reglas de cupo de la cantera) y las búsquedas del mercado (`resolve_searches`). Préstamos, efectos, copas, instalaciones y demás no se tocan.
- Si se completó algo, queda un solo mensaje: "Fin de temporada: se completaron 1 entrenamiento especial, 2 búsquedas de canteranos y 1 búsqueda en el mercado." (solo las partes distintas de cero). Sin cambios en el guardado.
- Como las búsquedas y misiones usan `self.rng`, el simulador cambia de secuencia solo si había algo pendiente al cerrar la temporada.

## Nacionalidades (v30)

Todo jugador (plantel, banco, juveniles, ofertas, pujas, rivales, Salón de la Fama y goleadores) tiene una nacionalidad: un código de `COUNTRIES` en la clave opcional `country` (sin cambio de versión del guardado). Se elige con `guess_country(nombre, region, pais_del_club)`, una función pura que usa un hash crc32 del nombre y nunca el rng del juego (el simulador sale idéntico):

- Apellido de un pozo regional de la cantera (`SURNAME_COUNTRIES` en `names.py`): uno de los países de ese apellido (Kowalczyk, Polonia; Dubois, Francia o Bélgica; Watanabe, Japón...).
- Nombre rioplatense: 60% el país del club (`HOME_COUNTRY_SHARE`) y 40% otro país del mismo continente.
- Rivales: el país del club rival (con extranjeros del mismo continente); los goleadores usan la misma deducción.
- Los guardados viejos reciben la nacionalidad al cargar y queda guardada, así no cambia más. Las vistas agregan `country`, `country_name` y `country_region` (la región que sesga el tono de piel de la cara, sin prohibir ninguno).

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

## Préstamos

Hasta 3 préstamos a la vez (Chico 1x, Mediano 2,5x y Grande 5x lo que el club gana por hora, redondeado a 100). Cada préstamo activo retiene el 20% de los ingresos (aditivo: -20%, -40%, -60%) y ese dinero paga la deuda, que es el monto más 25% de interés; al llegar a 0 el préstamo se cierra y el sobrante vuelve al club. El tamaño no cambia el recorte, solo el tiempo que lleva pagarlo.
Cuentan como ingreso el estadio, el cobro de los jugadores (titulares y suplentes, también offline), los premios de partidos de liga, copa, Confines y cuerpo técnico, el premio de temporada y los premios individuales. No se recortan las ventas de jugadores y juveniles, las ofertas aceptadas, los objetivos, los logros ni los eventos.
"Cancelar" paga lo que falta con monedas (falla si no alcanzan). Reiniciar borra los préstamos y refundar los perdona. El guardado agrega `loans`, `next_loan_id` y `loan_buffer` (opcionales, sin cambio de versión), y el simulador no pide préstamos.

## Repetición, estadio, camisetas, historia y desafío (v40)

Nada de esto toca la simulación: el simulador da exactamente lo mismo.

- **Repetición de goles**: al terminar un partido visto en el visor aparece "Repetición de goles". Vuelve a mostrar cada gol (los de los dos equipos) a cámara lenta (x0,5), con la jugada del gol y un cartel "Repetición". Solo existe en el cliente; "Saltar repetición" vuelve a la pantalla final.
- **Estadio**: arriba de Instalaciones hay un dibujo del estadio que crece con su nivel (se escala al nivel máximo, hoy 20): 0 potrero con alambrado, 1-3 una tribuna, 4-7 tribuna completa, 8-11 tres lados, 12-15 luces, 16-19 techo, 20 monumental con segundo piso, cartel y banderas. Usa los colores del escudo y el nombre del estadio.
- **Camisetas**: en "Personalizá tu club" > Camisetas se diseñan la titular y la alternativa (dibujo liso, rayas, franja, banda o mitades, y dos colores de la paleta del escudo). Se guardan en `club["kit"] = {"home": {...}, "away": {...}}` (`pattern`, `c1`, `c2`); sin camisetas guardadas se usan los colores del escudo como siempre. La titular se ve en el visor y en las caras del plantel; la alternativa la usa tu club (o el rival) cuando los dos visten del mismo color. El guardado `club.kit` es opcional.
- **Récords e historia** (Liga > Historia): mayor goleada, peor derrota, más goles en un partido, mejor racha de victorias (los cruces ganados por penales suman a la racha pero no son goleadas), goleadores y partidos de siempre (plantel y Salón de la Fama) y una fila por temporada cerrada (división, puesto, puntos, GF/GC, goleador, Liga/Copa/Confines; tope 60). Guardado: `records` e `history` (opcionales, sin cambio de versión; los guardados viejos empiezan vacíos). Refundar los conserva.
- **Desafío del día**: un casillero extra junto a los tres objetivos (`objectives["challenge"]`, no cuenta para el cofre). Se sortea por día y era sin tocar el rng del juego: ganar de visitante con la valla invicta, dar vuelta un partido, que un jugador meta 2 goles, meter 4 goles, ganarle al clásico (solo si queda ese partido en el fixture) o ganar un cruce de copa (solo con copa en juego). Se cumple en un solo partido y paga 3 partidos ganados (escala con la categoría y la era como los objetivos). Se cobra con `POST /api/objectives/claim {"challenge": true}`.

## Capitán, química, puestos secundarios y DT leyenda (v41)

- **Capitán**: uno solo (`captain_id`, opcional). Se elige en la ficha del jugador ("Hacer capitán", `POST /api/squad/captain {"player_id": id}`; con `null` queda vacante). Mientras sea titular y no esté en entrenamiento especial suma +1% al ataque y a la defensa. Su forma contagia al plantel con la misma tirada privada de `update_form`: si está "En forma" el resto recupera con 5 puntos más de probabilidad (35% a 40%); si anda en "Mal momento" los que están en forma la pierden con 5 puntos más (20% a 25%). Se borra al vender o retirar al jugador y al refundar. Lleva un brazalete "C" en la cancha, la lista y el banco.
- **Química**: función pura de los 11 titulares, `chemistry(starters, season)`: 0,4% por cada temporada de promedio en el club (hasta 4 por jugador) más 0,2% por cada compatriota del mismo país a partir del cuarto, con tope `CHEMISTRY_CAP = 0.03`. Multiplica ataque y defensa en `team_power` (no la fuerza mostrada). Se ve como barra "Química" en Plantel con un "?" que explica qué la sube. `CHEMISTRY_CAP = 0` la apaga (el simulador tiene `--chem-cap`).
- **Puestos secundarios**: el 25% de los jugadores de campo tiene un segundo puesto en una línea vecina (DEF juega de MED; MED de DEF o DEL; DEL de MED; los arqueros no), derivado de un hash del nombre y el id (`secondary_position`), sin guardarse. Se muestra como una segunda ficha de puesto. Un suplente puede entrar por un titular de ese puesto (cambio manual o Mejor equipo) y juega con sus estadísticas -5% y la clave opcional `played_as`; vuelve a su puesto o se limpia cuando sale del once. `player_view.position` es la línea en la que juega hoy; `natural_position` y `position2` van aparte.
- **DT leyenda**: una gloria del Salón de la Fama dirige una línea (`legend_coach = {"name", "position", "season", "country"}`, opcional): +2% a las estadísticas de esa línea, repartido según lo que pesa en el ataque (MED y DEL, mitad cada una) o en la defensa (ARQ 1, DEF 4, MED 3 de 8). Cuesta 5 de Gloria y se cambia una vez por temporada. Se contrata en Liga > Salón (`POST /api/hall/coach {"index": n}`) y el Plantel muestra quién es. Refundar lo conserva.
- La cuenta de fuerza de siempre queda igual al bit cuando no hay capitán, ni DT y la química es 0.

## Tests

```
python -m unittest discover -s tests -v
```
