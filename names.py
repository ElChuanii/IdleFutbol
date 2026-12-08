# ======================================================
# NOMBRES
# ======================================================

FIRST_NAMES = [
    "Tobías", "Ramiro", "Facundo", "Ignacio", "Bruno", "Lautaro",
    "Gaspar", "Benicio", "Joaquín", "Santino", "Thiago", "Mateo",
    "Franco", "Agustín", "Nicolás", "Matías", "Emiliano", "Dante",
    "Lisandro", "Máximo", "Valentín", "Bautista", "Gonzalo", "Tomás",
    "Julián", "Ezequiel", "Cristian", "Leandro", "Martín", "Renato"
]

LAST_NAMES = [
    "Acosta", "Benítez", "Cabrera", "Domínguez", "Espinoza", "Figueroa",
    "Gallardo", "Herrera", "Ibarra", "Juárez", "Luna", "Medina",
    "Navarro", "Ojeda", "Paredes", "Quiroga", "Rojas", "Sosa",
    "Toledo", "Urquiza", "Vera", "Yáñez", "Zapata", "Aguirre",
    "Bustos", "Correa", "Duarte", "Escobar", "Fernández", "Godoy",
    "Ledesma", "Maldonado", "Núñez", "Ortiz", "Peralta", "Ramos",
    "Salas", "Torres", "Villalba", "Barrios"
]

TEAM_PREFIXES = [
    "Atlético", "Deportivo", "Sportivo", "Unión",
    "Juventud", "Social", "Defensores de", "Estrella de"
]

TEAM_PLACES = [
    "Arroyo Manso", "Villa Tordo", "Puerto Ceibal", "Cerro Lobuno",
    "Paso del Zorzal", "Laguna Brava", "Colonia Mirasol", "Barrio Faroles",
    "Punta Yuyal", "Monte Chajá", "Rincón del Ñandú", "Bajo Sauzal",
    "Alto Totoral", "Isla Carancho", "Pueblo Calandria", "Costa Biguá"
]

# ======================================================
# CLUBES POR DIVISIÓN
# ======================================================
# Cada división tiene su propio grupo de clubes (8 prefijos y 16
# lugares, todos inventados): pueblos en el Baldío, barrios en la
# Barrial, ciudades del interior en la Regional, capitales en la
# Nacional y grandes instituciones en la Liga de Oro y, más arriba, clubes
# continentales, legendarios y eternos.

DIVISION_CLUBS = {
    8: {
        "prefixes": TEAM_PREFIXES,
        "places": TEAM_PLACES
    },
    7: {
        "prefixes": [
            "Club", "Centro Vecinal", "Fomento", "Juventud",
            "Defensores de", "Sportivo", "Atlético", "Unidos de"
        ],
        "places": [
            "Villa Gorrión", "Barrio Tunas", "Pasaje Ombú", "Villa Malvón",
            "Barrio Tranvía", "Las Glicinas", "Villa Farolito",
            "Barrio Hornero",
            "La Cortada", "Villa Jacarandá", "Barrio Usina", "El Terraplén",
            "Villa Paraíso Chico", "Barrio Molinete", "La Calesita",
            "Villa Retama"
        ]
    },
    6: {
        "prefixes": [
            "Atlético", "Deportivo", "Central", "Sportivo",
            "Unión", "Club Social", "Ciclista", "Talleres de"
        ],
        "places": [
            "San Teodoro", "Villa Pehuén", "Puerto Lapacho", "Junquillo",
            "Cañada Honda", "Santa Brígida", "Río Tunal", "Loma Verde",
            "Cruz del Aromo", "Valle Quebracho", "San Evaristo", "Las Totoras",
            "Puerto Garza", "Colonia Esperanza", "Villa Tala", "Sierra Molle"
        ]
    },
    5: {
        "prefixes": [
            "Atlético", "Deportivo", "Olímpico", "Metropolitano",
            "Unión", "Ciudad de", "Universitario de", "Fundición"
        ],
        "places": [
            "Puerto Alcaraván", "Nueva Altamira", "Bahía Serena", "Monteluna",
            "Ciudad del Pinar", "San Ildefonso", "Puerto Cormorán",
            "Valdeolmo",
            "Costa Bravía", "Villa Esmeralda", "Altocerro",
            "Riberalta del Sur",
            "Portoviento", "San Casimiro", "Ventisquero", "Ciudad Marisma"
        ]
    },
    4: {
        "prefixes": [
            "Real", "Imperial", "Atlético", "Olímpico",
            "Gran", "Club Atlético", "Corona de", "Leones de"
        ],
        "places": [
            "Valdemora", "Puerto Imperial", "Ciudad Áurea", "Montealto",
            "Castelvento", "San Aurelio", "Puerta del Sol Naciente",
            "Torrealba",
            "Bahía Dorada", "Alcázar", "Nueva Coronada", "Monteplata",
            "Ciudad Faro", "Vallebrillo", "Puerto Halcón", "Altamarea"
        ]
    },
    3: {
        "prefixes": [
            "Continental", "Expreso", "Atlético", "Dínamo de",
            "Unión", "Meridiano", "Estrella Austral de", "Trasatlántico"
        ],
        "places": [
            "Puerto Albatros", "Nueva Borealia", "Cabo Tormenta",
            "Ciudad Meridiana",
            "Santa Aurora del Mar", "Monte Cóndor", "Bahía Coral",
            "Valle Trópico",
            "Puerto Equinoccio", "Sabana Azul", "Costa Ámbar", "Río Jaguar",
            "Nueva Cordillera", "Isla Tucán", "Punta Austral", "Tierra Carmesí"
        ]
    },
    2: {
        "prefixes": [
            "Titanes de", "Gigantes de", "Centauros de", "Atlético",
            "Legión", "Guardianes de", "Fénix de", "Inmortales de"
        ],
        "places": [
            "Avalonia", "Valhondo", "Eldoria", "Aurelia Magna",
            "Tronoalto", "Puerto Quimera", "Ciudad Grifo", "Mirabrás",
            "Peñadragón", "Lagoespejo", "Villa Minotauro", "Sierra Titania",
            "Fuerte Hidra", "Cabo Leviatán", "Torre Pegaso", "Atlantia"
        ]
    },
    1: {
        "prefixes": [
            "Eterno", "Astro", "Galáctico", "Celeste de",
            "Olímpico", "Supremo", "Infinito", "Luz de"
        ],
        "places": [
            "Puerto Cometa", "Ciudad Cenit", "Nebulosa", "Monte Eclipse",
            "Bahía Aurora", "Solsticio", "Villa Lucero", "Estrella Polar",
            "Nueva Órbita", "Alto Firmamento", "Cabo Meteoro",
            "Valle Infinito",
            "Lunaplena", "Puerto Horizonte", "Ciudad Perpetua", "Sierra Boreal"
        ]
    }
}


DIVISION_NAMES = {
    8: "Liga del Baldío",
    7: "Liga Barrial",
    6: "Liga Regional",
    5: "Liga Nacional",
    4: "Liga de Oro",
    3: "Liga Continental",
    2: "Liga de Leyendas",
    1: "Liga Eterna"
}


# ======================================================
# COPAS
# ======================================================

CUP_NAMES = {
    8: "Copa del Potrero",
    7: "Copa Barrial",
    6: "Copa Regional",
    5: "Copa Nacional",
    4: "Copa Dorada",
    3: "Copa Continental",
    2: "Copa de Leyendas",
    1: "Copa Eterna"
}


# ======================================================
# NOMBRES POR REGIÓN (cantera)
# ======================================================

REGION_NAMES = {
    "sudamerica": {
        "first": [
            "Caetano", "Wilmer", "Yerson", "Brayan", "Jairo", "Elkin",
            "Kléber", "Jefferson", "Maicol", "Robson", "Anselmo", "Iván",
            "Osmar", "Deiber", "Aníbal", "Ulises"
        ],
        "last": [
            "Quispe", "Mamani", "Barbosa", "Pacheco", "Arboleda", "Cuesta",
            "Teixeira", "Moreira", "Chalá", "Ayoví", "Villagra", "Sanabria",
            "Olivares", "Bejarano", "Farías", "Montiel"
        ]
    },
    "europa": {
        "first": [
            "Anselm", "Bastien", "Cormac", "Dario", "Emil", "Florian",
            "Gregor", "Henrik", "Ilario", "Joris", "Kasper", "Ludovic",
            "Matteo", "Niklas", "Oskar", "Piotr"
        ],
        "last": [
            "Albrecht", "Bianchetti", "Dubois", "Enqvist", "Fournel",
            "Grabowski", "Horvat", "Ivanek", "Jansen", "Kowalczyk",
            "Lindqvist", "Moretti", "Novak", "Pellegrin", "Rehnberg",
            "Vasilescu"
        ]
    },
    "africa": {
        "first": [
            "Abdou", "Bakary", "Chidi", "Demba", "Ebo", "Femi", "Gebre",
            "Hamidou", "Ismaël", "Jabari", "Kofi", "Ladji", "Moussa",
            "Nnamdi", "Oumar", "Tendai"
        ],
        "last": [
            "Adebanjo", "Bangoura", "Camara", "Diabaté", "Ekwueme",
            "Fashola", "Gnagbo", "Hlongwane", "Kamara", "Mensah", "Ndlovu",
            "Okonkwo", "Sowe", "Tembo", "Yirenkyi", "Zulu"
        ]
    },
    "asia": {
        "first": [
            "Akira", "Bao", "Chao", "Daichi", "Eunho", "Farhan", "Giang",
            "Haruto", "Irfan", "Jun", "Kenta", "Minh", "Naveen", "Ren",
            "Sungmin", "Tariq"
        ],
        "last": [
            "Aoyama", "Bae", "Chaudhry", "Dang", "Fujimori", "Gunawan",
            "Hoang", "Ishikawa", "Jeong", "Kobayashi", "Lim", "Nakagawa",
            "Phan", "Rahmani", "Siddiqui", "Watanabe"
        ]
    },
    "norteamerica": {
        "first": [
            "Aiden", "Brock", "Caleb", "Darnell", "Efraín", "Hunter",
            "Isaiah", "Jalen", "Keaton", "Lamar", "Marlon", "Nolan",
            "Osvaldo", "Preston", "Tyrese", "Wyatt"
        ],
        "last": [
            "Abbott", "Bradshaw", "Calloway", "Esquivel", "Fairbanks",
            "Garrison", "Holloway", "Jaramillo", "Kessler", "Lockhart",
            "Montague", "Navarrete", "Pruitt", "Whitaker", "Zamudio",
            "Ashford"
        ]
    }
}


# ======================================================
# COPA DE LOS CONFINES
# ======================================================

# Campeones de ligas lejanas: los rivales de la copa intercontinental
CONFINES_CLUBS = (
    "Albatros del Fin del Mundo", "Faro de Ultramar",
    "Cóndores de la Cordillera Blanca", "Mareas de Puerto Lejano",
    "Centinelas del Desierto Rojo", "Auroras del Norte", "Tigres del Monzón",
    "Volcanes de Isla Brava", "Leones del Altiplano",
    "Delfines de Bahía Austral",
    "Nómades de la Estepa", "Gaviotas del Cabo Tormenta",
    "Jaguares de la Selva Alta", "Halcones de Tierra Santa",
    "Corsarios del Mar Quieto", "Pioneros de la Frontera Helada",
    "Zorros del Oasis Dorado", "Guardianes del Glaciar",
    "Lobos de las Cumbres", "Navegantes del Archipiélago"
)


# ======================================================
# NACIONALIDADES (v30)
# ======================================================

# Países plausibles por apellido de cada pozo regional. Es solo una tabla:
# la nacionalidad se elige con un hash del nombre (ver guess_country en
# game.py), así que no gasta tiradas del rng del juego.
SURNAME_COUNTRIES = {
    # sudamerica
    "Quispe": ("BO", "PE"), "Mamani": ("BO", "PE"),
    "Barbosa": ("BR",), "Pacheco": ("PE", "BR", "CL"),
    "Arboleda": ("CO", "EC"), "Cuesta": ("CO", "VE"),
    "Teixeira": ("BR",), "Moreira": ("BR", "UY"),
    "Chalá": ("EC",), "Ayoví": ("EC",),
    "Villagra": ("PY", "AR"), "Sanabria": ("PY", "BO"),
    "Olivares": ("CL", "VE"), "Bejarano": ("CO", "PE"),
    "Farías": ("PY", "UY", "VE"), "Montiel": ("PY", "AR"),
    # europa
    "Albrecht": ("DE", "AT"), "Bianchetti": ("IT", "CH"),
    "Dubois": ("FR", "BE"), "Enqvist": ("SE", "FI"),
    "Fournel": ("FR",), "Grabowski": ("PL",), "Horvat": ("HR", "RS"),
    "Ivanek": ("CZ", "HR"), "Jansen": ("NL", "BE"),
    "Kowalczyk": ("PL",), "Lindqvist": ("SE", "NO"),
    "Moretti": ("IT",), "Novak": ("CZ", "HR", "RS"),
    "Pellegrin": ("FR", "IT"), "Rehnberg": ("SE", "DK"),
    "Vasilescu": ("RS", "GR", "UA"),
    # africa
    "Adebanjo": ("NG",), "Bangoura": ("GN",), "Camara": ("GN", "ML", "SN"),
    "Diabaté": ("ML", "CI"), "Ekwueme": ("NG",), "Fashola": ("NG",),
    "Gnagbo": ("CI",), "Hlongwane": ("ZA",), "Kamara": ("GN", "SN", "ML"),
    "Mensah": ("GH",), "Ndlovu": ("ZA",), "Okonkwo": ("NG",),
    "Sowe": ("SN", "GH"), "Tembo": ("TZ", "ZA", "CD"),
    "Yirenkyi": ("GH",), "Zulu": ("ZA",),
    # asia
    "Aoyama": ("JP",), "Bae": ("KR",), "Chaudhry": ("IN",),
    "Dang": ("CN",), "Fujimori": ("JP",), "Gunawan": ("IN", "AU"),
    "Hoang": ("CN",), "Ishikawa": ("JP",), "Jeong": ("KR",),
    "Kobayashi": ("JP",), "Lim": ("KR", "CN"), "Nakagawa": ("JP",),
    "Phan": ("CN",), "Rahmani": ("IR", "SA"), "Siddiqui": ("IN", "AE"),
    "Watanabe": ("JP",),
    # norteamerica
    "Abbott": ("US", "CA"), "Bradshaw": ("US", "CA"),
    "Calloway": ("US", "JM"), "Esquivel": ("MX", "HN"),
    "Fairbanks": ("US", "CA"), "Garrison": ("US", "CA"),
    "Holloway": ("US", "JM"), "Jaramillo": ("MX", "PA"),
    "Kessler": ("US", "CA"), "Lockhart": ("CA", "US"),
    "Montague": ("CA", "JM"), "Navarrete": ("MX", "GT"),
    "Pruitt": ("US",), "Whitaker": ("US", "CA"),
    "Zamudio": ("MX", "CR"), "Ashford": ("US", "CA")
}
