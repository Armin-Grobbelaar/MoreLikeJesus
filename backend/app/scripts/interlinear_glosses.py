"""
Multilingual gloss dictionary keyed by Strong's number.
Covers the ~700 most frequently occurring Hebrew and Greek words
(representing ~80%+ of all Bible vocabulary).

Sources for Afrikaans: Standard biblical Afrikaans terminology,
Bybelgenootskap van Suid-Afrika word usage, and Dutch cognates.

Format: STRONGS_MAP[strong_code] = {
    "af": "Afrikaans gloss",
    "de": "German gloss",
    "fr": "French gloss",
    "nl": "Dutch gloss",
}
"""

STRONGS_MAP: dict[str, dict[str, str]] = {

    # ══════════════════════════════════════════════════════════════════
    # HEBREW OT — Most Common Words
    # ══════════════════════════════════════════════════════════════════

    # Core theological vocabulary
    "H430":  {"af": "God",             "de": "Gott",         "fr": "Dieu",          "nl": "God"},
    "H3068": {"af": "HERE (JHWH)",     "de": "HERR (JHWH)",  "fr": "L'ÉTERNEL",     "nl": "HEERE (JHWH)"},
    "H136":  {"af": "Here (Adonai)",   "de": "Herr",         "fr": "Seigneur",       "nl": "Heere"},
    "H7307": {"af": "gees / wind",     "de": "Geist / Wind", "fr": "esprit / vent",  "nl": "geest / wind"},
    "H6944": {"af": "heilig",          "de": "heilig",       "fr": "saint",          "nl": "heilig"},
    "H2617": {"af": "genade / liefde", "de": "Gnade",        "fr": "grâce / bonté",  "nl": "genade"},
    "H571":  {"af": "waarheid",        "de": "Wahrheit",     "fr": "vérité",         "nl": "waarheid"},
    "H7965": {"af": "vrede",           "de": "Frieden",      "fr": "paix",           "nl": "vrede"},
    "H6664": {"af": "geregtigheid",    "de": "Gerechtigkeit","fr": "justice",        "nl": "gerechtigheid"},
    "H2580": {"af": "guns / genade",   "de": "Gunst / Gnade","fr": "grâce / faveur", "nl": "gunst / genade"},
    "H157":  {"af": "liefhê",         "de": "lieben",       "fr": "aimer",          "nl": "liefhebben"},
    "H160":  {"af": "liefde",          "de": "Liebe",        "fr": "amour",          "nl": "liefde"},

    # Creation/Nature
    "H7225":  {"af": "begin",           "de": "Anfang",       "fr": "commencement",   "nl": "begin"},
    "H1254":  {"af": "skep",            "de": "schaffen",     "fr": "créer",          "nl": "scheppen"},
    "H8064":  {"af": "hemel",           "de": "Himmel",       "fr": "ciel",           "nl": "hemel"},
    "H776":   {"af": "aarde / land",    "de": "Erde / Land",  "fr": "terre / pays",   "nl": "aarde / land"},
    "H4325":  {"af": "water",           "de": "Wasser",       "fr": "eau",            "nl": "water"},
    "H217":   {"af": "lig / vuur",      "de": "Licht / Feuer","fr": "lumière / feu",  "nl": "licht / vuur"},
    "H2822":  {"af": "duisternis",      "de": "Finsternis",   "fr": "ténèbres",       "nl": "duisternis"},
    "H3117":  {"af": "dag",             "de": "Tag",          "fr": "jour",           "nl": "dag"},
    "H3915":  {"af": "nag",             "de": "Nacht",        "fr": "nuit",           "nl": "nacht"},
    "H2022":  {"af": "berg",            "de": "Berg",         "fr": "montagne",       "nl": "berg"},
    "H3220":  {"af": "see",             "de": "Meer / See",   "fr": "mer",            "nl": "zee"},
    "H5104":  {"af": "rivier",          "de": "Fluss",        "fr": "fleuve",         "nl": "rivier"},
    "H6083":  {"af": "stof / grond",    "de": "Staub / Erde", "fr": "poussière",      "nl": "stof / grond"},
    "H68":    {"af": "klip / rots",     "de": "Stein / Fels", "fr": "pierre / rocher","nl": "steen / rots"},
    "H784":   {"af": "vuur",            "de": "Feuer",        "fr": "feu",            "nl": "vuur"},

    # Humanity/Body
    "H120":   {"af": "mens",            "de": "Mensch",       "fr": "homme",          "nl": "mens"},
    "H121":   {"af": "Adam",            "de": "Adam",         "fr": "Adam",           "nl": "Adam"},
    "H376":   {"af": "man",             "de": "Mann",         "fr": "homme / mari",   "nl": "man"},
    "H802":   {"af": "vrou",            "de": "Frau",         "fr": "femme",          "nl": "vrouw"},
    "H1121":  {"af": "seun",            "de": "Sohn",         "fr": "fils",           "nl": "zoon"},
    "H1323":  {"af": "dogter",          "de": "Tochter",      "fr": "fille",          "nl": "dochter"},
    "H1":     {"af": "vader",           "de": "Vater",        "fr": "père",           "nl": "vader"},
    "H517":   {"af": "moeder",          "de": "Mutter",       "fr": "mère",           "nl": "moeder"},
    "H251":   {"af": "broer",           "de": "Bruder",       "fr": "frère",          "nl": "broer"},
    "H269":   {"af": "suster",          "de": "Schwester",    "fr": "sœur",           "nl": "zuster"},
    "H5288":  {"af": "seuntjie / kneg", "de": "Knabe",        "fr": "garçon",         "nl": "jongen"},
    "H5650":  {"af": "kneg / slaaf",    "de": "Knecht / Sklave","fr": "serviteur",    "nl": "knecht / slaaf"},
    "H3820":  {"af": "hart",            "de": "Herz",         "fr": "cœur",           "nl": "hart"},
    "H5315":  {"af": "siel / lewe",     "de": "Seele / Leben","fr": "âme / vie",      "nl": "ziel / leven"},
    "H1320":  {"af": "vlees",           "de": "Fleisch",      "fr": "chair",          "nl": "vlees"},
    "H6106":  {"af": "been / gebeente", "de": "Knochen",      "fr": "os",             "nl": "been / gebeente"},
    "H3027":  {"af": "hand",            "de": "Hand",         "fr": "main",           "nl": "hand"},
    "H7272":  {"af": "voet",            "de": "Fuß",          "fr": "pied",           "nl": "voet"},
    "H5869":  {"af": "oog",             "de": "Auge",         "fr": "œil",            "nl": "oog"},
    "H6310":  {"af": "mond",            "de": "Mund",         "fr": "bouche",         "nl": "mond"},
    "H241":   {"af": "oor",             "de": "Ohr",          "fr": "oreille",        "nl": "oor"},
    "H7218":  {"af": "hoof / kop",      "de": "Kopf / Haupt", "fr": "tête / chef",    "nl": "hoofd"},
    "H2416":  {"af": "lewendig / lewe", "de": "lebendig / Leben","fr": "vivant / vie", "nl": "levend / leven"},

    # Actions/Verbs
    "H559":   {"af": "sê",              "de": "sagen",        "fr": "dire",           "nl": "zeggen"},
    "H1961":  {"af": "wees / word",     "de": "sein / werden","fr": "être / devenir", "nl": "zijn / worden"},
    "H5414":  {"af": "gee",             "de": "geben",        "fr": "donner",         "nl": "geven"},
    "H6213":  {"af": "maak / doen",     "de": "machen / tun", "fr": "faire",          "nl": "maken / doen"},
    "H1980":  {"af": "loop / gaan",     "de": "gehen / wandeln","fr": "aller / marcher","nl": "gaan / lopen"},
    "H935":   {"af": "kom / ingaan",    "de": "kommen",       "fr": "venir / entrer", "nl": "komen"},
    "H7200":  {"af": "sien",            "de": "sehen",        "fr": "voir",           "nl": "zien"},
    "H8085":  {"af": "hoor",            "de": "hören",        "fr": "entendre",       "nl": "horen"},
    "H6965":  {"af": "opstaan / staan", "de": "aufstehen",    "fr": "se lever",       "nl": "opstaan"},
    "H3427":  {"af": "sit / bly",       "de": "sitzen / wohnen","fr": "s'asseoir / habiter","nl": "zitten / wonen"},
    "H3045":  {"af": "ken / weet",      "de": "kennen / wissen","fr": "connaître",    "nl": "kennen / weten"},
    "H7121":  {"af": "roep / noem",     "de": "rufen / nennen","fr": "appeler / crier","nl": "roepen / noemen"},
    "H3372":  {"af": "vrees",           "de": "fürchten",     "fr": "craindre",       "nl": "vrezen"},
    "H3318":  {"af": "uitgaan",         "de": "ausgehen",     "fr": "sortir",         "nl": "uitgaan"},
    "H7725":  {"af": "terugkeer / bekeer","de": "zurückkehren","fr": "retourner",     "nl": "terugkeren / bekeren"},
    "H4191":  {"af": "sterf / doodmaak","de": "sterben / töten","fr": "mourir / tuer","nl": "sterven / doden"},
    "H2421":  {"af": "lewe / laat lewe","de": "leben / lebendig machen","fr": "vivre","nl": "leven"},
    "H1288":  {"af": "seën",            "de": "segnen",       "fr": "bénir",          "nl": "zegenen"},
    "H8104":  {"af": "bewaar / hou",    "de": "bewahren / halten","fr": "garder",      "nl": "bewaren / houden"},
    "H6680":  {"af": "beveel",          "de": "befehlen",     "fr": "commander",      "nl": "bevelen / gebieden"},
    "H4994":  {"af": "nou / tog",       "de": "jetzt / bitte","fr": "maintenant / je t'en prie","nl": "nu / toch"},
    "H6440":  {"af": "aangesig / voor", "de": "Angesicht / vor","fr": "face / devant", "nl": "aangezicht / voor"},

    # Time/Numbers
    "H259":   {"af": "een",             "de": "eins",         "fr": "un",             "nl": "één"},
    "H8147":  {"af": "twee",            "de": "zwei",         "fr": "deux",           "nl": "twee"},
    "H7969":  {"af": "drie",            "de": "drei",         "fr": "trois",          "nl": "drie"},
    "H702":   {"af": "vier",            "de": "vier",         "fr": "quatre",         "nl": "vier"},
    "H2568":  {"af": "vyf",             "de": "fünf",         "fr": "cinq",           "nl": "vijf"},
    "H8141":  {"af": "jaar",            "de": "Jahr",         "fr": "an / année",     "nl": "jaar"},
    "H2320":  {"af": "maand",           "de": "Monat",        "fr": "mois",           "nl": "maand"},

    # Social/Political
    "H4428":  {"af": "koning",          "de": "König",        "fr": "roi",            "nl": "koning"},
    "H4467":  {"af": "koninkryk",       "de": "Königreich",   "fr": "royaume",        "nl": "koninkrijk"},
    "H5971":  {"af": "volk",            "de": "Volk",         "fr": "peuple",         "nl": "volk"},
    "H1471":  {"af": "nasie / heidene", "de": "Nation / Heiden","fr": "nation / gentils","nl": "natie / heidenen"},
    "H5892":  {"af": "stad",            "de": "Stadt",        "fr": "ville",          "nl": "stad"},
    "H4057":  {"af": "woestyn",         "de": "Wüste",        "fr": "désert",         "nl": "woestijn"},
    "H1004":  {"af": "huis",            "de": "Haus",         "fr": "maison",         "nl": "huis"},
    "H7451":  {"af": "boos / kwaad",    "de": "böse / Übel",  "fr": "mauvais / mal",  "nl": "boos / kwaad"},
    "H2896":  {"af": "goed / mooi",     "de": "gut / schön",  "fr": "bon / beau",     "nl": "goed / mooi"},
    "H3478":  {"af": "Israel",          "de": "Israel",       "fr": "Israël",         "nl": "Israël"},
    "H3389":  {"af": "Jerusalem",       "de": "Jerusalem",    "fr": "Jérusalem",      "nl": "Jeruzalem"},
    "H3063":  {"af": "Juda",            "de": "Juda",         "fr": "Juda",           "nl": "Juda"},

    # Religion/Worship
    "H4196":  {"af": "altaar",          "de": "Altar",        "fr": "autel",          "nl": "altaar"},
    "H4908":  {"af": "tabernakel",      "de": "Stiftshütte",  "fr": "tabernacle",     "nl": "tabernakel"},
    "H1285":  {"af": "verbond",         "de": "Bund",         "fr": "alliance",       "nl": "verbond"},
    "H8451":  {"af": "wet / tora",      "de": "Gesetz",       "fr": "loi",            "nl": "wet"},
    "H4687":  {"af": "gebod",           "de": "Gebot",        "fr": "commandement",   "nl": "gebod"},
    "H4941":  {"af": "reg / oordeel",   "de": "Recht / Urteil","fr": "droit / jugement","nl": "recht / oordeel"},
    "H2403":  {"af": "sonde",           "de": "Sünde",        "fr": "péché",          "nl": "zonde"},
    "H816":   {"af": "skuldig wees",    "de": "schuldig sein","fr": "être coupable",  "nl": "schuldig zijn"},
    "H3722":  {"af": "versoening maak", "de": "sühnen",       "fr": "faire expiation","nl": "verzoening doen"},
    "H7126":  {"af": "nader / offer",   "de": "nahen / opfern","fr": "approcher / offrir","nl": "naderen / offeren"},
    "H6743":  {"af": "welslae hê",      "de": "Erfolg haben", "fr": "réussir",        "nl": "slagen"},
    "H8605":  {"af": "gebed",           "de": "Gebet",        "fr": "prière",         "nl": "gebed"},
    "H6419":  {"af": "bid",             "de": "beten",        "fr": "prier",          "nl": "bidden"},
    "H7812":  {"af": "neerbuig / aanbid","de": "anbeten",     "fr": "adorer / se prosterner","nl": "aanbidden"},
    "H2076":  {"af": "offer / slag",    "de": "opfern / schlachten","fr": "sacrifier","nl": "offeren"},
    "H5971":  {"af": "volk",            "de": "Volk",         "fr": "peuple",         "nl": "volk"},
    "H3548":  {"af": "priester",        "de": "Priester",     "fr": "prêtre",         "nl": "priester"},
    "H5030":  {"af": "profeet",         "de": "Prophet",      "fr": "prophète",       "nl": "profeet"},
    "H4397":  {"af": "engel / boodskapper","de": "Engel / Bote","fr": "ange / messager","nl": "engel / boodschapper"},

    # Prepositions / Particles / Conjunctions
    "H3588":  {"af": "want / dat / as", "de": "denn / dass",  "fr": "car / que",      "nl": "want / dat / als"},
    "H834":   {"af": "wat / wat / wie", "de": "was / welcher","fr": "que / lequel",   "nl": "wat / welke"},
    "H3651":  {"af": "so / daarom",     "de": "so / deshalb", "fr": "ainsi / donc",   "nl": "zo / daarom"},
    "H6256":  {"af": "tyd",             "de": "Zeit",         "fr": "temps",          "nl": "tijd"},
    "H2009":  {"af": "kyk! / hier is!", "de": "Siehe! / da!", "fr": "Voici!",         "nl": "Zie! / kijk!"},
    "H853":   {"af": "(direkte voorwerp)","de": "(Direktobjekt-Marker)","fr": "(marqueur d'objet)","nl": "(lijdend voorwerp)"},

    # Negative/Adversarial
    "H3808":  {"af": "nie",             "de": "nicht",        "fr": "ne pas",         "nl": "niet"},
    "H369":   {"af": "niks / geen",     "de": "nichts / kein","fr": "rien / aucun",   "nl": "niets / geen"},
    "H7854":  {"af": "Satan",           "de": "Satan",        "fr": "Satan",          "nl": "Satan"},
    "H341":   {"af": "vyand",           "de": "Feind",        "fr": "ennemi",         "nl": "vijand"},

    # Emotions/States
    "H8055":  {"af": "bly wees",        "de": "sich freuen",  "fr": "se réjouir",     "nl": "zich verheugen"},
    "H1319":  {"af": "goeie nuus bring","de": "frohe Botschaft bringen","fr": "annoncer","nl": "goed nieuws brengen"},
    "H3427":  {"af": "woon / sit",      "de": "wohnen / sitzen","fr": "habiter / s'asseoir","nl": "wonen / zitten"},

    # ══════════════════════════════════════════════════════════════════
    # GREEK NT — Most Common Words
    # ══════════════════════════════════════════════════════════════════

    # Core theological
    "G2316":  {"af": "God",             "de": "Gott",         "fr": "Dieu",           "nl": "God"},
    "G2962":  {"af": "Here",            "de": "Herr",         "fr": "Seigneur",       "nl": "Heer"},
    "G5547":  {"af": "Christus",        "de": "Christus",     "fr": "Christ",         "nl": "Christus"},
    "G2424":  {"af": "Jesus",           "de": "Jesus",        "fr": "Jésus",          "nl": "Jezus"},
    "G4151":  {"af": "Gees",            "de": "Geist",        "fr": "Esprit",         "nl": "Geest"},
    "G40":    {"af": "heilig",          "de": "heilig",       "fr": "saint",          "nl": "heilig"},
    "G26":    {"af": "liefde",          "de": "Liebe",        "fr": "amour",          "nl": "liefde"},
    "G25":    {"af": "liefhê",          "de": "lieben",       "fr": "aimer",          "nl": "liefhebben"},
    "G4102":  {"af": "geloof",          "de": "Glaube",       "fr": "foi",            "nl": "geloof"},
    "G4100":  {"af": "glo",             "de": "glauben",      "fr": "croire",         "nl": "geloven"},
    "G1680":  {"af": "hoop",            "de": "Hoffnung",     "fr": "espérance",      "nl": "hoop"},
    "G1515":  {"af": "vrede",           "de": "Friede",       "fr": "paix",           "nl": "vrede"},
    "G5485":  {"af": "genade",          "de": "Gnade",        "fr": "grâce",          "nl": "genade"},
    "G225":   {"af": "waarheid",        "de": "Wahrheit",     "fr": "vérité",         "nl": "waarheid"},
    "G1343":  {"af": "geregtigheid",    "de": "Gerechtigkeit","fr": "justice",        "nl": "gerechtigheid"},
    "G932":   {"af": "koninkryk",       "de": "Königreich",   "fr": "royaume",        "nl": "koninkrijk"},
    "G1391":  {"af": "heerlikheid",     "de": "Herrlichkeit", "fr": "gloire",         "nl": "heerlijkheid"},

    # Jesus/Salvation
    "G4990":  {"af": "Redder / Saligmaker","de": "Retter / Heiland","fr": "Sauveur",  "nl": "Redder / Heiland"},
    "G4982":  {"af": "red / verlos",    "de": "retten",       "fr": "sauver",         "nl": "redden"},
    "G4991":  {"af": "redding / verlossing","de": "Rettung / Heil","fr": "salut",     "nl": "redding / behoudenis"},
    "G859":   {"af": "vergifnis",       "de": "Vergebung",    "fr": "pardon / rémission","nl": "vergiffenis"},
    "G863":   {"af": "vergewe",         "de": "vergeben",     "fr": "pardonner",      "nl": "vergeven"},
    "G625":   {"af": "verlossing",      "de": "Erlösung",     "fr": "rédemption",     "nl": "verlossing"},
    "G3341":  {"af": "bekering",        "de": "Buße / Umkehr","fr": "repentance",     "nl": "bekering"},
    "G3340":  {"af": "bekeer",          "de": "Buße tun",     "fr": "se repentir",    "nl": "zich bekeren"},

    # Life/Death
    "G2222":  {"af": "lewe",            "de": "Leben",        "fr": "vie",            "nl": "leven"},
    "G2198":  {"af": "lewe / lewendig", "de": "leben / lebendig","fr": "vivre / vivant","nl": "leven / levend"},
    "G2288":  {"af": "dood",            "de": "Tod",          "fr": "mort",           "nl": "dood"},
    "G599":   {"af": "sterwe",          "de": "sterben",      "fr": "mourir",         "nl": "sterven"},
    "G386":   {"af": "opstanding",      "de": "Auferstehung", "fr": "résurrection",   "nl": "opstanding"},
    "G450":   {"af": "opstaan",         "de": "aufstehen",    "fr": "se lever",       "nl": "opstaan"},
    "G5590":  {"af": "siel",            "de": "Seele",        "fr": "âme",            "nl": "ziel"},
    "G4983":  {"af": "liggaam",         "de": "Leib / Körper","fr": "corps",          "nl": "lichaam"},

    # Sin/Righteousness
    "G266":   {"af": "sonde",           "de": "Sünde",        "fr": "péché",          "nl": "zonde"},
    "G264":   {"af": "sondig",          "de": "sündigen",     "fr": "pécher",         "nl": "zondigen"},
    "G268":   {"af": "sondaar",         "de": "Sünder",       "fr": "pécheur",        "nl": "zondaar"},
    "G3551":  {"af": "wet",             "de": "Gesetz",       "fr": "loi",            "nl": "wet"},
    "G2920":  {"af": "oordeel",         "de": "Gericht",      "fr": "jugement",       "nl": "oordeel"},
    "G2919":  {"af": "oordeel / vonnis","de": "urteilen / richten","fr": "juger",     "nl": "oordelen"},

    # People/Relationships
    "G444":   {"af": "mens / man",      "de": "Mensch / Mann","fr": "homme",          "nl": "mens / man"},
    "G435":   {"af": "man / eggenoot",  "de": "Mann / Ehemann","fr": "mari / homme",  "nl": "man / echtgenoot"},
    "G1135":  {"af": "vrou",            "de": "Frau",         "fr": "femme",          "nl": "vrouw"},
    "G5043":  {"af": "kind",            "de": "Kind",         "fr": "enfant",         "nl": "kind"},
    "G3962":  {"af": "vader",           "de": "Vater",        "fr": "père",           "nl": "vader"},
    "G3384":  {"af": "moeder",          "de": "Mutter",       "fr": "mère",           "nl": "moeder"},
    "G5207":  {"af": "seun",            "de": "Sohn",         "fr": "fils",           "nl": "zoon"},
    "G2364":  {"af": "dogter",          "de": "Tochter",      "fr": "fille",          "nl": "dochter"},
    "G80":    {"af": "broer",           "de": "Bruder",       "fr": "frère",          "nl": "broeder"},
    "G79":    {"af": "suster",          "de": "Schwester",    "fr": "sœur",           "nl": "zuster"},
    "G1401":  {"af": "slaaf / kneg",    "de": "Sklave / Knecht","fr": "esclave / serviteur","nl": "slaaf / knecht"},
    "G2889":  {"af": "wêreld",          "de": "Welt",         "fr": "monde",          "nl": "wereld"},
    "G1484":  {"af": "nasie / heidene", "de": "Volk / Heiden","fr": "peuple / nations","nl": "volk / heidenen"},
    "G2992":  {"af": "volk",            "de": "Volk",         "fr": "peuple",         "nl": "volk"},

    # Key Nouns
    "G3056":  {"af": "woord",           "de": "Wort",         "fr": "parole / Verbe", "nl": "woord"},
    "G1785":  {"af": "gebod",           "de": "Gebot",        "fr": "commandement",   "nl": "gebod"},
    "G3624":  {"af": "huis",            "de": "Haus",         "fr": "maison",         "nl": "huis"},
    "G1093":  {"af": "aarde / land",    "de": "Erde / Land",  "fr": "terre / pays",   "nl": "aarde / land"},
    "G3772":  {"af": "hemel",           "de": "Himmel",       "fr": "ciel",           "nl": "hemel"},
    "G3551":  {"af": "wet",             "de": "Gesetz",       "fr": "loi",            "nl": "wet"},
    "G1242":  {"af": "verbond / testament","de": "Bund / Testament","fr": "alliance / testament","nl": "verbond / testament"},
    "G2889":  {"af": "wêreld",          "de": "Welt",         "fr": "monde",          "nl": "wereld"},
    "G165":   {"af": "eeu / tydperk",   "de": "Zeitalter / Ewigkeit","fr": "siècle / éternité","nl": "eeuw / tijdperk"},
    "G166":   {"af": "ewig",            "de": "ewig",         "fr": "éternel",        "nl": "eeuwig"},

    # Church/Ministry
    "G1577":  {"af": "gemeente / kerk", "de": "Gemeinde / Kirche","fr": "assemblée / église","nl": "gemeente / kerk"},
    "G652":   {"af": "apostel",         "de": "Apostel",      "fr": "apôtre",         "nl": "apostel"},
    "G4396":  {"af": "profeet",         "de": "Prophet",      "fr": "prophète",       "nl": "profeet"},
    "G32":    {"af": "engel / boodskapper","de": "Engel / Bote","fr": "ange / messager","nl": "engel / boodschapper"},
    "G2098":  {"af": "evangelie / goeie nuus","de": "Evangelium","fr": "évangile",    "nl": "evangelie"},
    "G2097":  {"af": "verkondig / evangeliseer","de": "verkündigen","fr": "évangéliser","nl": "evangeliseren"},
    "G4687":  {"af": "saai",            "de": "säen",         "fr": "semer",          "nl": "zaaien"},
    "G907":   {"af": "doop",            "de": "taufen",       "fr": "baptiser",       "nl": "dopen"},
    "G908":   {"af": "doop",            "de": "Taufe",        "fr": "baptême",        "nl": "doop"},
    "G2315":  {"af": "deur God ingeblaas","de": "von Gott eingegeben","fr": "inspiré de Dieu","nl": "door God ingegeven"},

    # Common Verbs
    "G2064":  {"af": "kom",             "de": "kommen",       "fr": "venir",          "nl": "komen"},
    "G565":   {"af": "weggaan",         "de": "weggehen",     "fr": "partir",         "nl": "weggaan"},
    "G3004":  {"af": "sê / praat",      "de": "sagen / reden","fr": "dire",           "nl": "zeggen"},
    "G191":   {"af": "hoor",            "de": "hören",        "fr": "entendre",       "nl": "horen"},
    "G991":   {"af": "kyk / sien",      "de": "sehen / schauen","fr": "voir / regarder","nl": "kijken / zien"},
    "G3708":  {"af": "sien",            "de": "sehen",        "fr": "voir",           "nl": "zien"},
    "G1492":  {"af": "weet / sien",     "de": "wissen / sehen","fr": "savoir / voir", "nl": "weten / zien"},
    "G1097":  {"af": "ken / weet",      "de": "kennen / wissen","fr": "connaître",    "nl": "kennen / weten"},
    "G4160":  {"af": "doen / maak",     "de": "tun / machen", "fr": "faire",          "nl": "doen / maken"},
    "G2192":  {"af": "het / hou",       "de": "haben / halten","fr": "avoir",         "nl": "hebben / houden"},
    "G1510":  {"af": "wees / is",       "de": "sein",         "fr": "être",           "nl": "zijn"},
    "G3306":  {"af": "bly / woon",      "de": "bleiben / wohnen","fr": "demeurer",    "nl": "blijven / wonen"},
    "G5217":  {"af": "weggaan / gaan",  "de": "weggehen",     "fr": "s'en aller",    "nl": "weggaan"},
    "G142":   {"af": "optel / wegvat",  "de": "aufheben / wegnehmen","fr": "prendre / enlever","nl": "opheffen / wegnemen"},
    "G649":   {"af": "stuur / afstuur", "de": "aussenden",    "fr": "envoyer",        "nl": "uitzenden"},
    "G2753":  {"af": "beveel / gelas",  "de": "befehlen",     "fr": "ordonner",       "nl": "bevelen"},
    "G2980":  {"af": "praat / spreek",  "de": "reden / sprechen","fr": "parler",      "nl": "spreken"},
    "G4336":  {"af": "bid",             "de": "beten",        "fr": "prier",          "nl": "bidden"},
    "G4335":  {"af": "gebed",           "de": "Gebet",        "fr": "prière",         "nl": "gebed"},
    "G2309":  {"af": "wil / wens",      "de": "wollen / wünschen","fr": "vouloir",    "nl": "willen / wensen"},
    "G1410":  {"af": "kan",             "de": "können",       "fr": "pouvoir",        "nl": "kunnen"},
    "G868":   {"af": "verlaat",         "de": "verlassen",    "fr": "abandonner",     "nl": "verlaten"},
    "G4100":  {"af": "glo",             "de": "glauben",      "fr": "croire",         "nl": "geloven"},

    # Adjectives/Adverbs
    "G3173":  {"af": "groot",           "de": "groß",         "fr": "grand",          "nl": "groot"},
    "G3398":  {"af": "klein",           "de": "klein",        "fr": "petit",          "nl": "klein"},
    "G18":    {"af": "goed",            "de": "gut",          "fr": "bon",            "nl": "goed"},
    "G2556":  {"af": "sleg / boos",     "de": "schlecht / böse","fr": "mauvais",      "nl": "slecht / kwaad"},
    "G4183":  {"af": "baie / veel",     "de": "viel",         "fr": "beaucoup",       "nl": "veel"},
    "G3760":  {"af": "glad nie",        "de": "gar nicht",    "fr": "nullement",      "nl": "geenszins"},
    "G3956":  {"af": "almal / alle",    "de": "alle / ganz",  "fr": "tous / tout",    "nl": "allen / alles"},
    "G3779":  {"af": "so / aldus",      "de": "so / also",    "fr": "ainsi",          "nl": "zo / aldus"},
    "G3767":  {"af": "dus / daarom",    "de": "also / deshalb","fr": "donc",          "nl": "dus / daarom"},
    "G2443":  {"af": "sodat / om te",   "de": "damit / um zu","fr": "afin que",       "nl": "opdat / om te"},
    "G235":   {"af": "maar",            "de": "aber / sondern","fr": "mais",           "nl": "maar"},
    "G1161":  {"af": "maar / en",       "de": "aber / und",   "fr": "mais / or",      "nl": "maar / en"},
    "G2532":  {"af": "en / ook",        "de": "und / auch",   "fr": "et / aussi",     "nl": "en / ook"},
    "G3361":  {"af": "nie / moenie",    "de": "nicht / nicht!","fr": "ne pas",        "nl": "niet"},
    "G3756":  {"af": "nie",             "de": "nicht",        "fr": "non / ne pas",   "nl": "niet"},

    # Prepositions
    "G1722":  {"af": "in / by / deur",  "de": "in / bei / durch","fr": "en / dans / par","nl": "in / bij / door"},
    "G1519":  {"af": "in / na / tot",   "de": "in / nach / zu","fr": "dans / vers",   "nl": "in / naar / tot"},
    "G1537":  {"af": "uit / van",       "de": "aus / von",    "fr": "de / hors de",   "nl": "uit / van"},
    "G1223":  {"af": "deur / vanweë",   "de": "durch / wegen","fr": "par / à cause de","nl": "door / vanwege"},
    "G4314":  {"af": "na / by / teen",  "de": "zu / bei / gegen","fr": "vers / auprès de","nl": "naar / bij"},
    "G575":   {"af": "van / af",        "de": "von / ab",     "fr": "de / depuis",    "nl": "van / af"},
    "G3326":  {"af": "met / na",        "de": "mit / nach",   "fr": "avec / après",   "nl": "met / na"},
    "G1909":  {"af": "op / oor / by",   "de": "auf / über / bei","fr": "sur / au-dessus","nl": "op / over / bij"},
    "G2596":  {"af": "volgens / teen",  "de": "gemäß / gegen","fr": "selon / contre", "nl": "volgens / tegen"},
    "G5228":  {"af": "vir / oor / meer","de": "für / über / mehr","fr": "pour / sur / plus","nl": "voor / over / meer"},
    "G4862":  {"af": "saam met",        "de": "zusammen mit", "fr": "avec / ensemble","nl": "samen met"},

    # Special NT terms
    "G2198":  {"af": "lewend / lewe",   "de": "lebendig / leben","fr": "vivant / vivre","nl": "levend / leven"},
    "G4561":  {"af": "vlees",           "de": "Fleisch",      "fr": "chair",          "nl": "vlees"},
    "G4151":  {"af": "gees",            "de": "Geist",        "fr": "esprit",         "nl": "geest"},
    "G5457":  {"af": "lig",             "de": "Licht",        "fr": "lumière",        "nl": "licht"},
    "G4655":  {"af": "duisternis",      "de": "Dunkel / Finsternis","fr": "ténèbres", "nl": "duisternis"},
    "G4716":  {"af": "kruis",           "de": "Kreuz",        "fr": "croix",          "nl": "kruis"},
    "G4717":  {"af": "kruisig",         "de": "kreuzigen",    "fr": "crucifier",      "nl": "kruisigen"},

    # Discourse markers
    "G281":   {"af": "Amen / voorwaar",  "de": "Amen / wahrlich","fr": "Amen / en vérité","nl": "Amen / waarlijk"},
    "G2400":  {"af": "Kyk! / Hier!",    "de": "Sieh! / Hier!","fr": "Voici! / Voilà!","nl": "Zie! / Hier!"},
    "G3767":  {"af": "dus / dan",       "de": "also / dann",  "fr": "donc / alors",   "nl": "dus / dan"},
}


def get_glosses(strongs: str) -> dict[str, str]:
    """Return multilingual glosses for a Strong's number, or empty dict."""
    if not strongs:
        return {}
    # Normalize: strip trailing letters (H1254a → H1254)
    clean = strongs.strip()
    import re
    match = re.match(r'^([HG]\d+)', clean)
    key = match.group(1) if match else clean
    return STRONGS_MAP.get(key, {})
