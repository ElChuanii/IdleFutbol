# ======================================================
# CLUBES REALES POR DIVISIÓN
# ======================================================
# Las divisiones 8 a 5 son la pirámide de tu país (8 = la más baja),
# la 4 y la 3 son clubes de tu continente, la 2 y la 1 el mundo entero.
# Un país sin datos (o con una categoría sin datos) cae en los nombres
# generados de names.py.


# ======================================================
# CONTINENTES
# ======================================================

import zlib

from crests import PLAIN_NAME_COUNTRY

CONTINENT_NAMES = {
    "sudamerica": "Sudamérica",
    "europa": "Europa",
    "norteamerica": "Norteamérica",
    "africa": "África",
    "asia": "Asia y Oceanía"
}

COUNTRY_CONTINENT = {}

for _continent, _codes in (
    ("sudamerica", "AR UY CL PY BO PE CO VE EC BR"),
    ("norteamerica", "MX CR US CA HN GT PA JM DO"),
    ("europa", (
        "ES IT FR DE NL PT BE IE ENG SCO WAL RU TR GR HR RS PL UA CH AT "
        "CZ DK SE NO FI"
    )),
    ("africa", "NG MA EG DZ TN SN GH CM CI ZA KE TZ RW CD ML GN"),
    ("asia", "JP CN KR SA QA IR IN AU AE NZ")
):
    for _code in _codes.split():
        COUNTRY_CONTINENT[_code] = _continent


# ======================================================
# PIRÁMIDES NACIONALES
# ======================================================

NATIONAL_LEAGUES = {
    "UY": {
        5: {
            "name": "Primera División",
            "clubs": [
                "Nacional", "Peñarol", "Danubio", "Defensor Sporting",
                "Liverpool", "Wanderers", "River Plate", "Cerro Largo",
                "Boston River", "Plaza Colonia", "Racing", "Progreso",
                "Fénix", "Montevideo City Torque", "Albion", "Juventud"
            ]
        },
        6: {
            "name": "Segunda División",
            "clubs": [
                "Cerro", "Rentistas", "Sud América", "Central Español",
                "Deportivo Maldonado", "Miramar Misiones", "Atenas",
                "Villa Española", "Rampla Juniors", "Tacuarembó",
                "Uruguay Montevideo", "Oriental", "Canadian", "Salus",
                "Villa Teresa", "Bella Vista"
            ]
        },
        7: {
            "name": "Primera División Amateur",
            "clubs": [
                "Basáñez", "Colón", "Lito", "Sportivo Cerrito", "Rocha",
                "Frontera Rivera", "Durazno", "Paso de la Arena",
                "Huracán Buceo", "Paysandú Bella Vista", "Deportivo Colonia",
                "Treinta y Tres"
            ]
        },
        8: {
            "name": "Divisional C",
            "clubs": [
                "Aguada", "Villa Muñoz", "Cordón", "Colegiales", "Capurro",
                "Bohemios", "Unión Atlética", "Libertad", "Carrasco Polo",
                "Juventud Unida", "La Luz", "Cerrito"
            ]
        }
    },
    "AR": {
        5: {
            "name": "Liga Profesional",
            "clubs": [
                "Boca Juniors", "River Plate", "Racing Club", "Independiente",
                "San Lorenzo", "Estudiantes de La Plata", "Vélez Sarsfield",
                "Lanús", "Talleres", "Belgrano", "Newell's Old Boys",
                "Rosario Central", "Argentinos Juniors", "Huracán",
                "Defensa y Justicia", "Banfield", "Tigre", "Platense",
                "Central Córdoba", "Gimnasia La Plata", "Godoy Cruz", "Unión",
                "Colón", "Sarmiento", "Instituto", "Barracas Central",
                "Atlético Tucumán", "Independiente Rivadavia",
                "Deportivo Riestra", "Aldosivi"
            ]
        },
        6: {
            "name": "Primera Nacional",
            "clubs": [
                "Quilmes", "Atlanta", "Chacarita Juniors",
                "Ferro Carril Oeste",
                "Nueva Chicago", "All Boys", "Almirante Brown",
                "Brown de Adrogué", "Temperley", "Gimnasia de Jujuy",
                "Güemes", "San Martín de Tucumán", "San Martín de San Juan",
                "Mitre", "Estudiantes de Río Cuarto", "Alvarado",
                "Racing de Córdoba", "Deportivo Morón", "Agropecuario",
                "Patronato", "Chaco For Ever", "Ciudad de Bolívar",
                "Defensores de Belgrano", "Deportivo Madryn", "Maipú"
            ]
        },
        7: {
            "name": "Primera B Metropolitana",
            "clubs": [
                "Acassuso", "Argentino de Quilmes", "Colegiales",
                "Comunicaciones", "Defensores Unidos", "Deportivo Armenio",
                "Deportivo Merlo", "Estudiantes de Buenos Aires",
                "Excursionistas", "Flandria", "Fénix", "Ituzaingó",
                "Lamadrid", "Laferrere", "Los Andes", "Midland", "Sacachispas",
                "San Miguel", "Sportivo Italiano", "Talleres de Remedios",
                "UAI Urquiza", "Villa Dálmine"
            ]
        },
        8: {
            "name": "Primera C",
            "clubs": [
                "Argentino de Merlo", "Berazategui", "Cambaceres",
                "Centro Español", "Claypole", "Deportivo Español", "Dock Sud",
                "El Porvenir", "Liniers", "Luján", "Muñiz",
                "Sportivo Barracas",
                "Victoriano Arenas", "Yupanqui", "Real Pilar", "Atlas",
                "San Martín de Burzaco", "Central Ballester",
                "Deportivo Paraguayo"
            ]
        }
    },
    "BR": {
        5: {
            "name": "Série A",
            "clubs": [
                "Flamengo", "Fluminense", "Vasco da Gama", "Botafogo",
                "Palmeiras", "Corinthians", "São Paulo", "Santos", "Grêmio",
                "Internacional", "Cruzeiro", "Atlético Mineiro", "Bahia",
                "Fortaleza", "Athletico Paranaense", "Bragantino", "Vitória",
                "Juventude", "Mirassol", "Sport"
            ]
        },
        6: {
            "name": "Série B",
            "clubs": [
                "Coritiba", "Goiás", "Avaí", "Chapecoense", "Paysandu",
                "Operário", "Ceará", "América Mineiro", "Novorizontino",
                "Vila Nova", "Criciúma", "Remo", "Ponte Preta", "Guarani",
                "Botafogo-SP", "CRB", "Amazonas", "Atlético Goianiense"
            ]
        }
    },
    "ES": {
        5: {
            "name": "La Liga",
            "clubs": [
                "Real Madrid", "Barcelona", "Atlético de Madrid", "Sevilla",
                "Real Betis", "Real Sociedad", "Athletic Club", "Villarreal",
                "Valencia", "Celta de Vigo", "Getafe", "Osasuna",
                "Rayo Vallecano", "Mallorca", "Girona", "Alavés", "Espanyol",
                "Levante", "Elche", "Real Oviedo"
            ]
        },
        6: {
            "name": "Segunda División",
            "clubs": [
                "Deportivo La Coruña", "Sporting de Gijón",
                "Racing de Santander",
                "Real Zaragoza", "Real Valladolid", "Las Palmas", "Málaga",
                "Granada", "Almería", "Cádiz", "Eibar", "Burgos", "Albacete",
                "Cartagena", "Huesca", "Mirandés", "Tenerife", "Castellón",
                "Leganés"
            ]
        }
    },
    "IT": {
        5: {
            "name": "Serie A",
            "clubs": [
                "Inter", "Milan", "Juventus", "Napoli", "Roma", "Lazio",
                "Atalanta", "Fiorentina", "Bologna", "Torino", "Udinese",
                "Genoa", "Cagliari", "Lecce", "Hellas Verona", "Parma", "Como",
                "Sassuolo", "Cremonese", "Pisa"
            ]
        },
        6: {
            "name": "Serie B",
            "clubs": [
                "Palermo", "Sampdoria", "Venezia", "Bari", "Spezia", "Empoli",
                "Monza", "Frosinone", "Modena", "Cesena", "Catanzaro",
                "Reggiana", "Brescia", "Cittadella", "Südtirol", "Carrarese",
                "Mantova", "Padova", "Juve Stabia", "Pescara"
            ]
        }
    },
    "ENG": {
        5: {
            "name": "Premier League",
            "clubs": [
                "Arsenal", "Chelsea", "Liverpool", "Manchester City",
                "Manchester United", "Tottenham", "Newcastle United",
                "Aston Villa", "West Ham", "Brighton", "Everton", "Fulham",
                "Crystal Palace", "Brentford", "Wolverhampton",
                "Nottingham Forest", "Bournemouth", "Leeds United", "Burnley",
                "Sunderland"
            ]
        },
        6: {
            "name": "Championship",
            "clubs": [
                "Leicester City", "Southampton", "Norwich City",
                "Sheffield United", "Sheffield Wednesday", "Middlesbrough",
                "Stoke City", "Swansea City", "West Bromwich Albion",
                "Watford",
                "Coventry City", "Blackburn Rovers", "Bristol City",
                "Millwall",
                "Preston North End", "Derby County", "Hull City",
                "Queens Park Rangers", "Portsmouth", "Birmingham City",
                "Ipswich Town", "Oxford United", "Plymouth Argyle",
                "Luton Town"
            ]
        }
    },
    "DE": {
        5: {
            "name": "Bundesliga",
            "clubs": [
                "Bayern Múnich", "Borussia Dortmund", "Bayer Leverkusen",
                "RB Leipzig", "Eintracht Frankfurt", "Stuttgart",
                "Borussia Mönchengladbach", "Wolfsburg", "Werder Bremen",
                "Friburgo", "Hoffenheim", "Mainz", "Augsburg", "Unión Berlín",
                "Hamburgo", "Colonia", "Heidenheim", "St. Pauli"
            ]
        },
        6: {
            "name": "2. Bundesliga",
            "clubs": [
                "Schalke 04", "Hertha Berlín", "Hannover 96", "Núremberg",
                "Fortuna Düsseldorf", "Kaiserslautern", "Karlsruhe",
                "Hansa Rostock", "Greuther Fürth", "Paderborn", "Magdeburgo",
                "Eintracht Braunschweig", "Darmstadt", "Holstein Kiel",
                "Elversberg", "Preußen Münster", "Arminia Bielefeld", "Bochum",
                "Dynamo Dresde"
            ]
        }
    },
    "FR": {
        5: {
            "name": "Ligue 1",
            "clubs": [
                "PSG", "Marsella", "Lyon", "Mónaco", "Lille", "Niza", "Rennes",
                "Lens", "Estrasburgo", "Nantes", "Toulouse", "Brest", "Reims",
                "Angers", "Le Havre", "Auxerre", "Lorient", "Metz", "Paris FC"
            ]
        },
        6: {
            "name": "Ligue 2",
            "clubs": [
                "Saint-Étienne", "Burdeos", "Montpellier", "Guingamp",
                "Amiens",
                "Caen", "Grenoble", "Rodez", "Pau", "Laval", "Troyes",
                "Red Star", "Clermont", "Dunkerque", "Annecy", "Bastia"
            ]
        }
    },
    "MX": {
        5: {
            "name": "Liga MX",
            "clubs": [
                "América", "Chivas", "Cruz Azul", "Pumas", "Tigres",
                "Monterrey", "Toluca", "Pachuca", "Santos Laguna", "León",
                "Atlas", "Necaxa", "Puebla", "Querétaro", "Mazatlán", "Juárez",
                "San Luis", "Tijuana"
            ]
        },
        6: {
            "name": "Liga de Expansión",
            "clubs": [
                "Atlante", "Tapatío", "Celaya", "Leones Negros", "Tepatitlán",
                "Cancún", "Dorados", "Venados", "Tampico Madero",
                "Correcaminos",
                "Mineros de Zacatecas", "Atlético La Paz",
                "Alebrijes de Oaxaca"
            ]
        }
    },
    "CL": {
        5: {
            "name": "Primera División",
            "clubs": [
                "Colo-Colo", "Universidad de Chile", "Universidad Católica",
                "Cobreloa", "Huachipato", "Unión Española", "Palestino",
                "Audax Italiano", "Everton", "Ñublense", "Coquimbo Unido",
                "O'Higgins", "Cobresal", "Deportes Iquique",
                "Deportes La Serena",
                "Unión La Calera"
            ]
        },
        6: {
            "name": "Primera B",
            "clubs": [
                "Santiago Wanderers", "Deportes Temuco",
                "Deportes Antofagasta",
                "Rangers", "Magallanes", "San Luis", "Santiago Morning",
                "Deportes Copiapó", "Deportes Recoleta", "Deportes Concepción",
                "San Marcos de Arica", "Unión San Felipe",
                "Deportes Puerto Montt",
                "Barnechea"
            ]
        }
    },
    "PY": {
        5: {
            "name": "División de Honor",
            "clubs": [
                "Olimpia", "Cerro Porteño", "Libertad", "Guaraní", "Nacional",
                "Sol de América", "Sportivo Luqueño", "Sportivo Ameliano",
                "Sportivo Trinidense", "Tacuary", "12 de Octubre",
                "General Caballero", "Recoleta", "Resistencia"
            ]
        },
        6: {
            "name": "División Intermedia",
            "clubs": [
                "Rubio Ñu", "River Plate", "Independiente",
                "Atlético Colegiales",
                "Martín Ledesma", "Fernando de la Mora", "Presidente Hayes",
                "Deportivo Santaní", "Deportivo Capiatá",
                "Sportivo San Lorenzo",
                "Guaireña", "3 de Febrero"
            ]
        }
    },
    "CO": {
        5: {
            "name": "Liga BetPlay",
            "clubs": [
                "Atlético Nacional", "Millonarios", "América de Cali",
                "Deportivo Cali", "Independiente Santa Fe", "Junior",
                "Once Caldas", "Deportes Tolima", "Independiente Medellín",
                "Atlético Bucaramanga", "Deportivo Pereira", "Envigado",
                "Águilas Doradas", "Alianza", "Fortaleza CEIF", "Boyacá Chicó",
                "La Equidad", "Jaguares", "Pasto"
            ]
        },
        6: {
            "name": "Torneo BetPlay",
            "clubs": [
                "Cúcuta Deportivo", "Atlético Huila", "Real Cartagena",
                "Deportes Quindío", "Unión Magdalena", "Llaneros",
                "Barranquilla FC", "Tigres", "Patriotas", "Real Santander",
                "Valledupar", "Bogotá FC"
            ]
        }
    },
    "PT": {
        5: {
            "name": "Primeira Liga",
            "clubs": [
                "Benfica", "Porto", "Sporting", "Braga",
                "Vitória de Guimarães",
                "Famalicão", "Estoril", "Gil Vicente", "Rio Ave", "Moreirense",
                "Arouca", "Casa Pia", "Santa Clara", "Nacional",
                "Estrela da Amadora", "Alverca", "Tondela", "AVS"
            ]
        },
        6: {
            "name": "Liga Portugal 2",
            "clubs": [
                "Boavista", "Marítimo", "Belenenses", "Académica", "Farense",
                "Vizela", "Chaves", "Paços de Ferreira", "Penafiel", "Leixões",
                "Feirense", "Mafra", "Torreense", "Académico de Viseu",
                "Oliveirense", "Portimonense", "Desportivo das Aves",
                "União de Leiria"
            ]
        }
    },
    "NL": {
        5: {
            "name": "Eredivisie",
            "clubs": [
                "Ajax", "PSV", "Feyenoord", "AZ", "Twente", "Utrecht",
                "Go Ahead Eagles", "Heerenveen", "Sparta Rotterdam", "NEC",
                "Fortuna Sittard", "Groningen", "PEC Zwolle", "Heracles",
                "NAC Breda", "Willem II", "Excelsior", "Volendam"
            ]
        },
        6: {
            "name": "Eerste Divisie",
            "clubs": [
                "Roda JC", "De Graafschap", "ADO La Haya", "Cambuur",
                "Vitesse",
                "Almere City", "Dordrecht", "Emmen", "Den Bosch",
                "MVV Maastricht", "RKC Waalwijk", "Telstar", "Helmond Sport",
                "VVV-Venlo", "TOP Oss", "Eindhoven"
            ]
        }
    },
    "US": {
        5: {
            "name": "MLS",
            "clubs": [
                "LA Galaxy", "LAFC", "Inter Miami", "Seattle Sounders",
                "Portland Timbers", "New York Red Bulls", "New York City FC",
                "Atlanta United", "Orlando City", "Columbus Crew",
                "Philadelphia Union", "DC United", "FC Dallas",
                "Houston Dynamo",
                "Sporting Kansas City", "Real Salt Lake", "Minnesota United",
                "Nashville SC", "Austin FC", "Colorado Rapids",
                "San Jose Earthquakes", "Chicago Fire",
                "New England Revolution",
                "Charlotte FC", "FC Cincinnati"
            ]
        },
        6: {
            "name": "USL Championship",
            "clubs": [
                "Louisville City", "Tampa Bay Rowdies", "Phoenix Rising",
                "Sacramento Republic", "Pittsburgh Riverhounds",
                "Detroit City",
                "Indy Eleven", "San Antonio FC", "Charleston Battery",
                "Birmingham Legion", "Memphis 901", "Rhode Island FC",
                "Hartford Athletic", "El Paso Locomotive", "Oakland Roots",
                "Orange County SC", "Colorado Springs Switchbacks",
                "Miami FC", "New Mexico United", "Las Vegas Lights"
            ]
        }
    }
}


# ======================================================
# CLUBES CONTINENTALES (4 = medios, 3 = los mejores)
# ======================================================

CONTINENTAL_CLUBS = {
    "sudamerica": {
        3: [
            "Boca Juniors", "River Plate", "Flamengo", "Palmeiras", "Peñarol",
            "Nacional", "São Paulo", "Independiente", "Racing Club", "Santos",
            "Corinthians", "Olimpia", "Colo-Colo", "Atlético Nacional",
            "Atlético Mineiro", "Fluminense", "Internacional", "Grêmio",
            "Estudiantes de La Plata", "Cerro Porteño", "Universidad de Chile",
            "Millonarios", "LDU Quito", "Barcelona SC", "Botafogo", "Cruzeiro",
            "San Lorenzo", "Vélez Sarsfield"
        ],
        4: [
            "Rosario Central", "Lanús", "Talleres", "Belgrano",
            "Argentinos Juniors", "Huracán", "Defensor Sporting", "Danubio",
            "Libertad", "Guaraní", "Universidad Católica", "Cobreloa",
            "Junior",
            "América de Cali", "Deportivo Cali", "Independiente Santa Fe",
            "Emelec", "Independiente del Valle", "Deportivo Quito", "Bolívar",
            "The Strongest", "Alianza Lima", "Sporting Cristal",
            "Universitario",
            "Melgar", "Caracas", "Deportivo Táchira", "Vasco da Gama", "Bahia",
            "Fortaleza", "Athletico Paranaense", "Wanderers",
            "Oriente Petrolero",
            "Deportes Tolima", "Once Caldas", "Unión Española", "Palestino",
            "Sol de América"
        ]
    },
    "europa": {
        3: [
            "Benfica", "Porto", "Sporting", "Ajax", "PSV", "Feyenoord",
            "Sevilla", "Valencia", "Villarreal", "Real Sociedad",
            "Athletic Club",
            "Roma", "Lazio", "Atalanta", "Fiorentina", "Newcastle United",
            "Aston Villa", "West Ham", "RB Leipzig", "Eintracht Frankfurt",
            "Marsella", "Lyon", "Mónaco", "Lille", "Celtic", "Rangers",
            "Galatasaray", "Fenerbahçe", "Besiktas", "Olympiacos",
            "Anderlecht",
            "Club Brugge", "Shakhtar Donetsk", "Dinamo Zagreb",
            "Estrella Roja",
            "Salzburgo", "Spartak Moscú", "Zenit", "CSKA Moscú"
        ],
        4: [
            "Real Betis", "Celta de Vigo", "Espanyol", "Deportivo La Coruña",
            "Sporting de Gijón", "Braga", "Vitória de Guimarães", "Boavista",
            "Twente", "AZ", "Utrecht", "Standard Lieja", "Gent", "Genk",
            "Aberdeen", "Hearts", "Hibernian", "Leeds United", "Everton",
            "Wolverhampton", "Brighton", "Crystal Palace", "Leicester City",
            "Sheffield United", "Bologna", "Torino", "Genoa", "Sampdoria",
            "Udinese", "Stuttgart", "Wolfsburg", "Werder Bremen", "Hamburgo",
            "Schalke 04", "Hertha Berlín", "Nantes", "Lens", "Rennes", "Niza",
            "Saint-Étienne", "Burdeos", "Slavia Praga", "Sparta Praga",
            "Viktoria Plzeň", "Legia Varsovia", "Lech Poznań", "Dinamo Kiev",
            "Rapid Viena", "Young Boys", "Midtjylland", "Brøndby", "Malmö",
            "Rosenborg", "PAOK", "AEK Atenas", "Partizán", "Hajduk Split"
        ]
    },
    "norteamerica": {
        3: [
            "América", "Chivas", "Cruz Azul", "Pumas", "Tigres", "Monterrey",
            "LAFC", "LA Galaxy", "Seattle Sounders", "Inter Miami", "Toluca",
            "Pachuca", "Atlanta United", "Saprissa", "Alajuelense",
            "Herediano",
            "Motagua", "Olimpia de Honduras", "Comunicaciones", "Toronto FC",
            "New York City FC", "Columbus Crew"
        ],
        4: [
            "Santos Laguna", "León", "Atlas", "Necaxa", "Puebla", "Querétaro",
            "Tijuana", "Portland Timbers", "Real Salt Lake", "DC United",
            "Orlando City", "Philadelphia Union", "Houston Dynamo",
            "Sporting Kansas City", "FC Dallas", "Minnesota United",
            "Nashville SC", "Austin FC", "Cartaginés", "Municipal",
            "Real España", "Marathón", "Forge FC", "Cavalry FC", "Pacific FC",
            "Tauro", "Plaza Amador", "Waterhouse", "Cibao FC", "CF Montréal",
            "Vancouver Whitecaps"
        ]
    },
    "africa": {
        3: [
            "Al Ahly", "Zamalek", "Wydad Casablanca", "Raja Casablanca",
            "Espérance de Túnez", "Mamelodi Sundowns", "TP Mazembe",
            "Kaizer Chiefs", "Orlando Pirates", "Enyimba", "Étoile du Sahel",
            "Club Africain", "ES Sétif", "JS Kabylie", "USM Alger",
            "Asante Kotoko", "Hearts of Oak", "Pyramids", "Simba SC",
            "Young Africans"
        ],
        4: [
            "Horoya", "Jaraaf", "Diambars", "Stade Malien", "AS FAR",
            "RS Berkane", "Maghreb de Fès", "CS Sfaxien", "CR Belouizdad",
            "MC Alger", "Rayon Sports", "APR", "Gor Mahia", "AFC Leopards",
            "Stellenbosch", "SuperSport United", "Cape Town City",
            "Kano Pillars", "Rivers United", "Remo Stars", "Plateau United",
            "ASEC Mimosas", "Africa Sports", "Coton Sport", "Union Douala",
            "Medeama", "Aduana Stars", "Bechem United", "Dreams FC", "Al Masry"
        ]
    },
    "asia": {
        3: [
            "Al Hilal", "Al Nassr", "Al Ittihad", "Al Ahli", "Al Sadd",
            "Al Duhail", "Persepolis", "Esteghlal", "Urawa Reds",
            "Kashima Antlers", "Yokohama F. Marinos", "Vissel Kobe",
            "Gamba Osaka", "Cerezo Osaka", "Jeonbuk Motors", "Ulsan HD",
            "FC Seoul", "Pohang Steelers", "Suwon Bluewings", "Shanghai Port",
            "Shandong Taishan", "Beijing Guoan", "Melbourne City", "Sydney FC",
            "Western Sydney Wanderers", "Melbourne Victory"
        ],
        4: [
            "Sanfrecce Hiroshima", "Nagoya Grampus", "Kawasaki Frontale",
            "FC Tokyo", "Consadole Sapporo", "Júbilo Iwata", "Shimizu S-Pulse",
            "Daegu FC", "Incheon United", "Gangwon", "Al Shabab", "Al Fateh",
            "Al Taawoun", "Al Wahda", "Al Ain", "Al Jazira", "Shabab Al Ahli",
            "Sharjah", "Al Rayyan", "Al Gharafa", "Al Arabi", "Sepahan",
            "Tractor", "Foolad", "Mumbai City", "Mohun Bagan", "East Bengal",
            "Kerala Blasters", "Bengaluru FC", "Auckland FC", "Brisbane Roar",
            "Perth Glory", "Adelaide United", "Central Coast Mariners",
            "Wellington Phoenix", "Shanghai Shenhua"
        ]
    }
}


# ======================================================
# CLUBES DEL MUNDO (2 = grandes, 1 = la élite)
# ======================================================

WORLD_CLUBS = {
    2: [
        "Benfica", "Porto", "Sporting", "Ajax", "PSV", "Feyenoord", "Roma",
        "Lazio", "Atalanta", "Newcastle United", "Aston Villa", "Sevilla",
        "Villarreal", "Real Sociedad", "Athletic Club", "RB Leipzig",
        "Marsella", "Lyon", "Mónaco", "Celtic", "Galatasaray", "Fenerbahçe",
        "Olympiacos", "Palmeiras", "Peñarol", "Nacional", "Independiente",
        "Racing Club", "Santos", "São Paulo", "Corinthians",
        "Atlético Mineiro",
        "Fluminense", "Colo-Colo", "América", "Chivas", "Cruz Azul",
        "Al Hilal",
        "Al Nassr", "Al Ahly", "Zamalek", "Urawa Reds", "Inter Miami",
        "LA Galaxy"
    ],
    1: [
        "Real Madrid", "Barcelona", "Manchester City", "Bayern Múnich",
        "Liverpool", "PSG", "Inter", "Juventus", "Manchester United", "Milan",
        "Arsenal", "Chelsea", "Atlético de Madrid", "Borussia Dortmund",
        "Boca Juniors", "River Plate", "Flamengo", "Napoli",
        "Bayer Leverkusen", "Tottenham"
    ]
}


# ======================================================
# PAÍS DE CADA CLUB (listas continentales y mundiales)
# ======================================================
# nombre -> código de país. Parte de crests.PLAIN_NAME_COUNTRY y suma el
# resto. Los nombres repetidos entre países (Nacional, Olimpia, Municipal,
# Comunicaciones, Hearts...) quedan con el club más famoso de la lista.

_EXTRA_CLUB_COUNTRY = {
    "GR": (
        "AEK Atenas", "Olympiacos", "PAOK",
    ),
    "KE": (
        "AFC Leopards", "Gor Mahia",
    ),
    "RW": (
        "APR", "Rayon Sports",
    ),
    "MA": (
        "AS FAR", "RS Berkane", "Maghreb de Fès", "Raja Casablanca",
        "Wydad Casablanca",
    ),
    "CI": (
        "ASEC Mimosas", "Africa Sports",
    ),
    "SCO": (
        "Aberdeen", "Celtic", "Hearts", "Hibernian",
    ),
    "AU": (
        "Adelaide United", "Central Coast Mariners", "Melbourne City",
        "Melbourne Victory", "Perth Glory", "Sydney FC",
        "Western Sydney Wanderers", "Brisbane Roar",
    ),
    "GH": (
        "Aduana Stars", "Asante Kotoko", "Bechem United", "Dreams FC",
        "Hearts of Oak", "Medeama",
    ),
    "SA": (
        "Al Ahli", "Al Fateh", "Al Hilal", "Al Ittihad", "Al Nassr",
        "Al Shabab", "Al Taawoun",
    ),
    "AE": (
        "Al Ain", "Al Jazira", "Al Wahda", "Shabab Al Ahli", "Sharjah",
    ),
    "EG": (
        "Al Ahly", "Al Masry", "Pyramids", "Zamalek",
    ),
    "QA": (
        "Al Arabi", "Al Duhail", "Al Gharafa", "Al Rayyan", "Al Sadd",
    ),
    "CR": (
        "Alajuelense", "Cartaginés", "Herediano", "Saprissa",
    ),
    "PE": (
        "Alianza Lima", "Melgar", "Sporting Cristal", "Universitario",
    ),
    "BE": (
        "Anderlecht", "Club Brugge", "Genk", "Gent", "Standard Lieja",
    ),
    "NZ": (
        "Auckland FC", "Wellington Phoenix",
    ),
    "EC": (
        "Barcelona SC", "Deportivo Quito", "Emelec",
        "Independiente del Valle", "LDU Quito",
    ),
    "NG": (
        "Enyimba", "Kano Pillars", "Plateau United", "Remo Stars",
        "Rivers United",
    ),
    "BO": (
        "Bolívar", "Oriente Petrolero", "The Strongest",
    ),
    "IN": (
        "Bengaluru FC", "East Bengal", "Kerala Blasters", "Mohun Bagan",
        "Mumbai City",
    ),
    "CN": (
        "Beijing Guoan", "Shandong Taishan", "Shanghai Port",
        "Shanghai Shenhua",
    ),
    "TR": (
        "Besiktas", "Fenerbahçe", "Galatasaray",
    ),
    "DK": (
        "Brøndby", "Midtjylland",
    ),
    "CA": (
        "CF Montréal", "Cavalry FC", "Forge FC", "Pacific FC", "Toronto FC",
        "Vancouver Whitecaps",
    ),
    "DZ": (
        "CR Belouizdad", "ES Sétif", "JS Kabylie", "MC Alger", "USM Alger",
    ),
    "TN": (
        "CS Sfaxien", "Club Africain", "Espérance de Túnez",
        "Étoile du Sahel",
    ),
    "RU": (
        "CSKA Moscú", "Spartak Moscú", "Zenit",
    ),
    "ZA": (
        "Cape Town City", "Kaizer Chiefs", "Mamelodi Sundowns",
        "Orlando Pirates", "Stellenbosch", "SuperSport United",
    ),
    "VE": (
        "Caracas", "Deportivo Táchira",
    ),
    "JP": (
        "Cerezo Osaka", "Consadole Sapporo", "FC Tokyo", "Gamba Osaka",
        "Júbilo Iwata", "Kashima Antlers", "Kawasaki Frontale",
        "Nagoya Grampus", "Sanfrecce Hiroshima", "Shimizu S-Pulse",
        "Urawa Reds", "Vissel Kobe", "Yokohama F. Marinos",
    ),
    "DO": (
        "Cibao FC",
    ),
    "GT": (
        "Comunicaciones", "Municipal",
    ),
    "CM": (
        "Coton Sport", "Union Douala",
    ),
    "KR": (
        "Daegu FC", "FC Seoul", "Gangwon", "Incheon United",
        "Jeonbuk Motors", "Pohang Steelers", "Suwon Bluewings", "Ulsan HD",
    ),
    "SN": (
        "Diambars", "Jaraaf",
    ),
    "UA": (
        "Dinamo Kiev", "Shakhtar Donetsk",
    ),
    "HR": (
        "Dinamo Zagreb", "Hajduk Split",
    ),
    "IR": (
        "Esteghlal", "Foolad", "Persepolis", "Sepahan", "Tractor",
    ),
    "RS": (
        "Estrella Roja", "Partizán",
    ),
    "GN": (
        "Horoya",
    ),
    "HN": (
        "Marathón", "Motagua", "Olimpia de Honduras", "Real España",
    ),
    "JM": (
        "Waterhouse",
    ),
    "PA": (
        "Tauro", "Plaza Amador",
    ),
    "PL": (
        "Legia Varsovia", "Lech Poznań",
    ),
    "SE": (
        "Malmö",
    ),
    "NO": (
        "Rosenborg",
    ),
    "AT": (
        "Rapid Viena", "Salzburgo",
    ),
    "CZ": (
        "Slavia Praga", "Sparta Praga", "Viktoria Plzeň",
    ),
    "CH": (
        "Young Boys",
    ),
    "TZ": (
        "Simba SC", "Young Africans",
    ),
    "CD": (
        "TP Mazembe",
    ),
    "ML": (
        "Stade Malien",
    ),
}

CLUB_COUNTRY = dict(PLAIN_NAME_COUNTRY)

for _code, _names in _EXTRA_CLUB_COUNTRY.items():
    for _name in _names:
        CLUB_COUNTRY[_name] = _code


# ======================================================
# CONSULTAS
# ======================================================

def national_tier(country, division):
    """La categoría nacional ({"name", "clubs"}) o None."""

    return NATIONAL_LEAGUES.get(country, {}).get(division)


def country_continent(country):

    return COUNTRY_CONTINENT.get(country, "europa")


def club_pool(country, division):
    """Los clubes reales de una división para un país, o None si no hay."""

    if division >= 5:

        tier = national_tier(country, division)

        return list(tier["clubs"]) if tier else None

    if division >= 3:

        return list(CONTINENTAL_CLUBS[country_continent(country)][division])

    return list(WORLD_CLUBS[division])


def tier_label(country, country_name, division, game_name):
    """(nombre corto, nombre largo) de la división, o None si usa los
    nombres del juego."""

    if division >= 5:

        tier = national_tier(country, division)

        if tier is None:
            return None

        return tier["name"], tier["name"] + " · " + country_name

    if division >= 3:

        return (
            game_name,
            game_name + " · " + CONTINENT_NAMES[country_continent(country)]
        )

    return None


def continent_countries(continent):
    """Códigos de país de un continente, ordenados (para sorteos
    deterministas)."""

    return sorted(
        code for code, cont in COUNTRY_CONTINENT.items() if cont == continent
    )


def team_country(name, league_country, division):
    """País de un club. En las categorías nacionales (5 a 8) es el de la
    liga; en las demás, el del club real y, si el nombre es generado, uno
    determinista (hash propio, no toca ningún rng) entre los países del
    continente (divisiones 3 y 4) o de todo el mundo (1 y 2)."""

    if division >= 5:
        return league_country

    real = CLUB_COUNTRY.get(name)

    if real is not None:
        return real

    if division >= 3:
        codes = continent_countries(country_continent(league_country))
    else:
        codes = sorted(COUNTRY_CONTINENT)

    return codes[zlib.crc32(name.encode("utf-8")) % len(codes)]
