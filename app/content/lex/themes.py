#!/usr/bin/env python3
"""Lugʻat soʻzlarini mavzuga (kategoriyaga) ajratish qoidalari.

Manbalar ketma-ketligi (aniqdan umumiyga):
  1. Wiktionary senses[].topics      — eng aniq (medicine, botany, chess…)
  2. Wiktionary senses[].categories  — mazmunli yorliqlar (Birds, Pharmaceutical drugs…)
  3. WordNet lexicographer file      — har bir WordNet soʻzida bor (noun.animal → hayvonot)
  4. Taʼrif ichidagi kalit soʻzlar   — qolgan soʻzlar uchun
  5. Soʻz turkumi                    — soʻnggi chora
"""
import re

# kod → oʻzbekcha nom (ruscha/inglizchasi ilovadagi I18 jadvalida)
THEMES = [
    ("tib", "Tibbiyot"), ("biol", "Biologiya"), ("hayv", "Hayvonot"), ("osim", "Oʻsimliklar"),
    ("kim", "Kimyo"), ("fiz", "Fizika"), ("mat", "Matematika"), ("astr", "Astronomiya"),
    ("geog", "Geografiya va geologiya"), ("tex", "Texnika va sanoat"),
    ("komp", "Kompyuter va elektronika"), ("tran", "Transport"), ("harb", "Harbiy ish"),
    ("huq", "Huquq"), ("siy", "Siyosat va davlat"), ("iqt", "Iqtisod va biznes"),
    ("tar", "Tarix"), ("din", "Din va mifologiya"), ("fals", "Falsafa"), ("psix", "Psixologiya"),
    ("til", "Tilshunoslik"), ("adab", "Adabiyot"), ("san", "Sanʼat va arxitektura"),
    ("muz", "Musiqa"), ("medi", "Kino, teatr va matbuot"), ("spor", "Sport"),
    ("oyin", "Oʻyin va koʻngilochar"), ("ovq", "Ovqat va ichimlik"),
    ("qish", "Qishloq xoʻjaligi"), ("kiy", "Kiyim va moda"), ("uy", "Uy va roʻzgʻor"),
    ("tana", "Tana aʼzolari"), ("odam", "Odam va kasblar"), ("jam", "Jamiyat va taʼlim"),
    ("hiss", "Hissiyot va holat"), ("hara", "Harakat"), ("fikr", "Fikr va bilim"),
    ("mulo", "Muloqot"), ("vaqt", "Vaqt"), ("olch", "Miqdor va oʻlchov"),
    ("shak", "Shakl va xususiyat"), ("buyu", "Buyum va asbob"), ("tabi", "Tabiat hodisalari"),
    ("jara", "Jarayon va hodisa"), ("ibor", "Iboralar va frazeologiya"), ("umum", "Umumiy"),
]
CODES = {c for c, _ in THEMES}

# WordNet lexicographer file raqami → mavzu
WN2T = {0: "shak", 1: "shak", 2: "shak", 3: "umum", 4: "jara", 5: "hayv", 6: "buyu",
        7: "shak", 8: "tana", 9: "fikr", 10: "mulo", 11: "jara", 12: "hiss", 13: "ovq",
        14: "jam", 15: "geog", 16: "hiss", 17: "tabi", 18: "odam", 19: "tabi", 20: "osim",
        21: "iqt", 22: "jara", 23: "olch", 24: "shak", 25: "shak", 26: "hiss", 27: "kim",
        28: "vaqt", 29: "tana", 30: "jara", 31: "fikr", 32: "mulo", 33: "spor", 34: "ovq",
        35: "hara", 36: "jara", 37: "hiss", 38: "hara", 39: "fikr", 40: "iqt", 41: "jam",
        42: "shak", 43: "tabi", 44: "shak"}

# wiktextract topics → mavzu. Qiymat: (kod, muhimlik) — 1 aniq, 5 juda umumiy.
_T = {
    "tib": ("medicine pathology anatomy pharmacology pharmacy dentistry surgery psychiatry "
            "oncology cardiology neurology immunology epidemiology nursing veterinary "
            "obstetrics ophthalmology orthopedics dermatology physiology toxicology "
            "health medical-sciences disease symptoms".split()),
    "biol": ("biology microbiology genetics biochemistry cytology bacteriology virology "
             "molecular-biology evolutionary-theory biotechnology mycology ecology "
             "taxonomy histology embryology bioengineering".split()),
    "hayv": ("zoology entomology ornithology ichthyology herpetology malacology arachnology "
             "animals birds fish insects mammals reptiles amphibians invertebrates "
             "carcinology helminthology".split()),
    "osim": "botany phycology horticulture-plants plants flowers trees fungi algae".split(),
    "kim": ("chemistry organic-chemistry inorganic-chemistry physical-chemistry biochemistry-sub "
            "analytical-chemistry electrochemistry chemical-element chemical-elements "
            "petrochemistry crystallography materials-science".split()),
    "fiz": ("physics electromagnetism optics mechanics thermodynamics nuclear-physics "
            "quantum-mechanics particle-physics acoustics astrophysics-sub relativity "
            "electricity electronics-physics energy radiation hydrology-physics".split()),
    "mat": ("mathematics geometry algebra arithmetic statistics logic calculus topology "
            "trigonometry probability set-theory number-theory graph-theory mathematical-analysis "
            "combinatorics group-theory linear-algebra".split()),
    "astr": "astronomy astrophysics cosmology astronautics planetology uranography".split(),
    "geog": ("geography geology mineralogy meteorology climatology oceanography seismology "
             "topography cartography volcanology geomorphology petrology hydrology "
             "paleontology speleology glaciology".split()),
    "tex": ("engineering electrical-engineering mechanical-engineering civil-engineering "
            "manufacturing construction metallurgy mining industry machining welding "
            "textiles-industry plumbing carpentry masonry tools-industry robotics "
            "automation hydraulics pneumatics".split()),
    "komp": ("computing programming internet computer-science software hardware networking "
             "databases cryptography artificial-intelligence video-games-tech telecommunications "
             "electronics computer-graphics information-theory web-design data-management "
             "operating-systems".split()),
    "tran": ("transport railways rail-transport automotive aviation aeronautics nautical "
             "aerospace shipping navigation road-transport cycling-transport trucking "
             "sailing ship".split()),
    "harb": ("military war weaponry firearms ballistics army navy-military air-force "
             "artillery fortification martial-arts-military armour".split()),
    "huq": "law legal criminology jurisprudence copyright patent tax-law court police".split(),
    "siy": ("politics government monarchy nobility diplomacy heraldry bureaucracy elections "
            "international-relations communism socialism fascism anarchism administration".split()),
    "iqt": ("business economics finance accounting banking marketing insurance commerce trade "
            "management advertising retail investment stock-market cryptocurrencies "
            "real-estate labour-economics".split()),
    "tar": "history archaeology historical prehistory antiquity middle-ages genealogy".split(),
    "din": ("religion christianity islam judaism buddhism hinduism theology mysticism mythology "
            "occult catholicism orthodoxy protestantism paganism sikhism taoism shinto "
            "bible demonology angelology astrology".split()),
    "fals": "philosophy ethics metaphysics epistemology aesthetics ontology dialectic".split(),
    "psix": "psychology psychoanalysis psychotherapy cognitive-science neuroscience".split(),
    "til": ("linguistics grammar phonology morphology semantics syntax typography orthography "
            "lexicography phonetics pragmatics etymology-topic translation-studies rhetoric-lang "
            "writing-systems".split()),
    "adab": "literature poetry fiction narratology prosody rhetoric drama folklore".split(),
    "san": ("arts architecture painting sculpture design photography visual-art crafts "
            "pottery calligraphy graphic-design interior-design fine-arts ornament".split()),
    "muz": "music dance musical-instruments opera singing ballet musicology".split(),
    "medi": ("film television theater entertainment broadcasting media journalism publishing "
             "printing cinematography radio news animation comics".split()),
    "spor": ("sports ball-games cricket baseball football basketball soccer tennis golf hockey "
             "rugby athletics swimming boxing wrestling martial-arts gymnastics skiing "
             "cycling climbing motorsports volleyball american-football skating rowing "
             "fencing archery-sport weightlifting bodybuilding surfing".split()),
    "oyin": ("games card-games board-games video-games gambling hobbies chess poker toys "
             "puzzles role-playing-games dominoes billiards darts bridge-game recreation "
             "collectibles".split()),
    "ovq": ("food cooking cuisine beverages drinks alcoholic-beverages baking confectionery "
            "dairy meat vegetables fruits spices tea coffee wine beer brewing gastronomy "
            "restaurants nutrition".split()),
    "qish": ("agriculture farming horticulture forestry fishing hunting animal-husbandry "
             "viticulture beekeeping aquaculture gardening irrigation veterinary-farm "
             "livestock dairy-farming".split()),
    "kiy": "clothing fashion textiles sewing footwear knitting jewelry cosmetics tailoring".split(),
    "uy": "furniture household tableware housekeeping domestic cleaning".split(),
    "tana": "anatomy-body body body-parts skeleton muscles organs".split(),
    "odam": "occupations people kinship family names-people demography".split(),
    "jam": ("sociology human-sciences social-science anthropology education ethnography "
            "social-sciences pedagogy university school charity welfare".split()),
    "hiss": "emotions feelings psychology-emotion mood".split(),
    "vaqt": "time calendar chronology horology".split(),
    "olch": "units-of-measure measurement metrology currency numismatics weights".split(),
    "tabi": "nature weather environment natural-phenomena climate".split(),
}
TOPIC2T = {}
for code, lst in _T.items():
    for t in lst:
        TOPIC2T[t] = (code, 1)
# juda umumiy mavzular — faqat aniqrogʻi topilmasa
for t, code in {"sciences": "umum", "natural-sciences": "biol", "physical-sciences": "fiz",
                "human-sciences": "jam", "applied-sciences": "tex", "lifestyle": "umum",
                "hobbies": "oyin", "games": "oyin", "arts": "san", "media": "medi",
                "business": "iqt", "government": "siy", "transport": "tran",
                "entertainment": "medi", "engineering": "tex", "sports": "spor",
                "food-and-drink": "ovq", "heading": "umum", "communications": "mulo",
                "biology": "biol", "medicine": "tib", "chemistry": "kim",
                "mathematics": "mat", "computing": "komp"}.items():
    TOPIC2T.setdefault(t, (code, 1))
    if t in ("sciences", "natural-sciences", "physical-sciences", "human-sciences",
             "applied-sciences", "lifestyle", "heading"):
        TOPIC2T[t] = (TOPIC2T[t][0], 5)

# mazmunli kategoriya nomlari → mavzu (soʻz boʻlagi boʻyicha)
CAT2T = [
    (r"\b(bird|duck|owl|parrot|penguin)", "hayv"),
    (r"\b(fish|shark|mollusc|crustacean|insect|beetle|butterfl|spider|moth|ant\b|bee\b)", "hayv"),
    (r"\b(mammal|rodent|primate|carnivoran|cat|dog|horse|cattle|sheep|whale|bat\b)", "hayv"),
    (r"\b(reptile|snake|lizard|turtle|amphibian|frog|dinosaur|animal)", "hayv"),
    (r"\b(plant|tree|flower|grass|fern|moss|fungus|mushroom|orchid|seed|leaf|crop)", "osim"),
    (r"\b(disease|disorder|syndrome|symptom|drug|medicat|pharmac|anatom|surger|medic)", "tib"),
    (r"\b(acid|chemical|compound|element|mineral|salt|oxide|polymer|isotope)", "kim"),
    (r"\b(food|dish|cuisine|dessert|bread|cheese|fruit|vegetable|meat|soup|sauce|spice)", "ovq"),
    (r"\b(drink|beverage|wine|beer|cocktail|liquor|tea|coffee)", "ovq"),
    (r"\b(cloth|garment|dress|shoe|hat|fabric|textile|fashion|jewel)", "kiy"),
    (r"\b(tool|machine|device|instrument|vehicle|weapon|furniture|container|appliance)", "buyu"),
    (r"\b(gait|motion|movement)", "hara"),
    (r"\b(music|instrument of|song|dance|opera)", "muz"),
    (r"\b(sport|game|football|cricket|baseball|chess|card)", "spor"),
    (r"\b(occupation|profession|people|person|worker|official|title|rank)", "odam"),
    (r"\b(place|city|town|country|river|mountain|island|geograph|region)", "geog"),
    (r"\b(law|legal|crime|court)", "huq"),
    (r"\b(religio|church|deity|god|saint|myth|biblical)", "din"),
    (r"\b(comput|software|internet|program)", "komp"),
    (r"\b(math|number|geometr|unit)", "mat"),
    (r"\b(time|month|day|year|calendar)", "vaqt"),
    (r"\b(emotion|feeling)", "hiss"),
    (r"\b(colour|color|shape|size|quality)", "shak"),
]
CAT2T = [(re.compile(p, re.I), c) for p, c in CAT2T]

# taʼrif ichidagi kalit soʻzlar → mavzu (qolgan soʻzlar uchun)
GLOSS2T = [
    (r"\b(a |any )?(genus|species|family|subfamily|order) of (bird|fish|insect|mammal|reptile|animal|moth|beetle|crustacean|mollusc)", "hayv"),
    (r"\b(genus|species|family) of (plant|tree|flower|grass|fern|fungus|moss|herb)", "osim"),
    (r"\b(bird|fish|insect|mammal|reptile|amphibian|rodent|mollusc|crustacean|arachnid|worm|snake|lizard|beetle|butterfly|moth)\b", "hayv"),
    (r"\b(plant|tree|shrub|flower|grass|herb|fungus|mushroom|seaweed|vine|weed)\b", "osim"),
    (r"\b(disease|illness|infection|inflammation|tumou?r|cancer|syndrome|disorder|medicine|drug|surgical|patient|symptom|therapy|diagnos)", "tib"),
    (r"\b(muscle|bone|nerve|artery|vein|organ|tissue|gland|joint|skull|limb)\b", "tana"),
    (r"\b(chemical|compound|acid|salt|mineral|element|molecule|isotope|oxide|alloy|solvent)\b", "kim"),
    (r"\b(food|dish|meal|bread|cake|soup|sauce|cheese|fruit|vegetable|meat|drink|beverage|wine|beer|cooking|cooked|cook)\b", "ovq"),
    (r"\b(garment|clothing|dress|shirt|trousers|shoe|boot|hat|cloth|fabric|textile|yarn)\b", "kiy"),
    (r"\b(tool|instrument|device|machine|apparatus|implement|utensil|container|vessel)\b", "buyu"),
    (r"\b(vehicle|car|ship|boat|aircraft|train|railway|road|flight|voyage)\b", "tran"),
    (r"\b(computer|software|program|data|digital|internet|network|electronic|algorithm)\b", "komp"),
    (r"\b(soldier|army|military|war|weapon|gun|rifle|sword|battle|troop)\b", "harb"),
    (r"\b(law|legal|court|crime|criminal|judge|statute|contract|liabilit)", "huq"),
    (r"\b(money|price|cost|payment|bank|trade|business|market|profit|tax|economic|financ)", "iqt"),
    (r"\b(government|state|political|parliament|minister|election|king|queen|empire)\b", "siy"),
    (r"\b(god|religio|church|prayer|sacred|holy|spirit|myth|temple|priest)", "din"),
    (r"\b(music|musical|song|melody|singing|singer|sings|sang|dance|dancing|rhythm|orchestra)\b", "muz"),
    (r"\b(sport|game|player|team|match|ball|race|competition|tournament)\b", "spor"),
    (r"\b(person who|one who|someone who|a man|a woman|a child|people who)\b", "odam"),
    (r"\b(city|town|village|country|region|river|mountain|island|lake|sea|ocean|rock|soil|geolog)", "geog"),
    (r"\b(language|word|grammar|sentence|letter|speech|pronunciation|verb|noun)\b", "til"),
    (r"\b(book|poem|story|novel|literary|poet|poetry|author)\b", "adab"),
    (r"\b(film|movie|television|theatre|theater|newspaper|magazine|broadcast|press)\b", "medi"),
    (r"\b(building|house|room|wall|roof|door|window|architect|furniture)\b", "uy"),
    (r"\b(farm|crop|harvest|soil cultivation|livestock|cattle|agricultur|garden)", "qish"),
    (r"\b(star|planet|moon|galaxy|orbit|comet|astronom)", "astr"),
    (r"\b(number|quantity|unit|measure|amount|degree|percentage|rate of)\b", "olch"),
    (r"\b(time|period|moment|day|month|year|hour|season|date)\b", "vaqt"),
    (r"\b(feeling|emotion|love|fear|anger|joy|sad|happy|anxiety|mood)\b", "hiss"),
    (r"\b(move|moves|moving|walk|run|jump|fly|throw|push|pull|carry|travel)\b", "hara"),
    (r"\b(say|speak|tell|ask|talk|announce|express|communicate|communication)\b", "mulo"),
    (r"\b(think|know|believe|understand|learn|remember|idea|knowledge|opinion|mind)\b", "fikr"),
    (r"\b(colour|color|shape|size|form|appearance|quality|characteristic|having |relating to|pertaining to)", "shak"),
    (r"\b(act of|process of|state of|condition of|result of|event)\b", "jara"),
    (r"\b(weather|rain|snow|wind|storm|cloud|temperature|natural)\b", "tabi"),
    (r"\b(school|student|teacher|education|society|social|community|family)\b", "jam"),
]
GLOSS2T = [(re.compile(p, re.I), c) for p, c in GLOSS2T]

POS2T = {"verb": "hara", "adj": "shak", "adv": "shak", "name": "odam", "num": "olch",
         "prep": "shak", "conj": "shak", "pron": "odam", "det": "shak", "intj": "mulo",
         "phrase": "mulo", "noun": "umum"}


def theme2(topics=(), cats=(), wnfile=None, glosses=(), pos=None):
    """(mavzu kodi, ishonch darajasi): 1 — Wiktionary mavzusi/kategoriyasi, 2 — WordNet,
    3 — taʼrif kalit soʻzi, 4 — soʻz turkumi boʻyicha taxmin («umum» ham shu darajada)."""
    best = None
    for t in topics or ():
        hit = TOPIC2T.get(t)
        if hit and (best is None or hit[1] < best[1]):
            best = (hit[0], hit[1])
    if best and best[1] <= 1:
        return best[0], 1
    for c in cats or ():
        for rx, code in CAT2T:
            if rx.search(c):
                return code, 1
    if best:
        return best[0], 2
    if wnfile is not None and wnfile in WN2T:
        return WN2T[wnfile], 2
    for g in glosses or ():
        for rx, code in GLOSS2T:
            if rx.search(g):
                return code, 3
    return POS2T.get(pos, "umum"), 4


def theme(topics=(), cats=(), wnfile=None, glosses=(), pos=None):
    """Mavzu kodini qaytaradi (hech boʻlmasa «umum»)."""
    return theme2(topics, cats, wnfile, glosses, pos)[0]


# oʻquv bazasi (deck_*.json) mavzulari → umumiy mavzu kodi
DECK2T = [
    (r"^(set phrases|idioms|phrasal verbs|collocations|linking words|prepositions|pronouns|"
     r"conjunctions|determiners|modal and auxiliary|question words|negation|adverbs of degree|"
     r"discourse markers|emphasis and hedging|language and words|meaning and explanation|"
     r"informal and slang|up and down)", "til"),
    (r"(conversation|requests and offers|greetings|telling and informing|agreeing|persuading|"
     r"questions and answers|promises and warnings|phone and messages|secrets and gossip|"
     r"polite formulas|exclamations|praise and criticism|news and journalism|"
     r"writing and letters|marketing and advertising)", "mulo"),
    (r"(books and literature)", "adab"),
    (r"(film and television|theatre and dance|photography|cameras and audio|celebrities)", "medi"),
    (r"^music", "muz"),
    (r"(painting and art|culture and heritage|buildings and architecture)", "san"),
    (r"(positive character|negative character|behaviour|happiness|sadness|anger|fear and anxiety|"
     r"stress and worry|calm and relief|like and dislike|love and|hope and desire|pride and shame|"
     r"surprise|physical states|sleep and rest|relaxation|mental health)", "hiss"),
    (r"(thinking and reasoning|knowledge and understanding|opinions and beliefs|certainty|"
     r"possibility and probability|memory|attention and focus|imagination and ideas|"
     r"decisions and choices|true and false|existence and reality|research|"
     r"inventions and discoveries)", "fikr"),
    (r"(movement|body actions|holding and moving things|direction|speed|distance|"
     r"starting and stopping|giving and taking|using and handling)", "hara"),
    (r"(illness and symptoms|medicine and treatment|hospitals and doctors|injuries|"
     r"pharmacy and drugs|hygiene and care)", "tib"),
    (r"^diet and nutrition", "ovq"),
    (r"^fitness and exercise", "spor"),
    (r"^body parts", "tana"),
    (r"(wild animals|pets and farm animals|birds and insects|sea creatures)", "hayv"),
    (r"(plants and trees|garden)", "osim"),
    (r"(cooking|dishes and meals|fruit and vegetables|meat and fish|sweets and baking|groceries|"
     r"restaurants and cafes|dairy and bread|kitchen|taste and flavour|drinks)", "ovq"),
    (r"(clothes|wearing and dressing|fashion and beauty|fabrics and sewing|shoes|"
     r"accessories and jewellery|appearance|beauty and ugliness)", "kiy"),
    (r"(rooms and parts of a house|furniture|appliances|household chores|stationery|"
     r"containers and objects|renting and property|daily routine)", "uy"),
    (r"(tools and repairs|making and building|materials)", "buyu"),
    (r"(cars and driving|trains and buses|roads and traffic|air travel|ships and boats|"
     r"luggage and documents|tourism and sightseeing|holidays and vacations|"
     r"hotels and accommodation|directions)", "tran"),
    (r"(computers|internet|software and apps|data and security|mobile devices|"
     r"artificial intelligence)", "komp"),
    (r"(engineering and machines|industry and production|energy and power)", "tex"),
    (r"(crime and police|law and justice|rights and freedom|rules and systems|"
     r"freedom and limits)", "huq"),
    (r"(politics and government|international relations|war and peace|public services)", "siy"),
    (r"(economy|business and trade|shopping|prices and costs|payments|banking|"
     r"saving and spending|wealth and poverty|loans and debt|taxes and bills|"
     r"companies and organisations|management and leadership|career|office work|"
     r"pay and conditions|unemployment and labour|job applications|"
     r"meetings and projects|jobs and professions)", "iqt"),
    (r"(school|university|studying and learning|teaching|exams and tests|qualifications|"
     r"school subjects|community|social problems|social roles|family|"
     r"friends and relationships|connections and relationships|people in general|"
     r"age and life stages|religion and beliefs|traditions and customs|"
     r"events and festivals|parties and celebrations|helping and supporting)", "jam"),
    (r"(weather|environment and ecology|natural disasters|water and sea|landscape|"
     r"city and places|countries and nationalities|countryside and villages|"
     r"areas and spaces|position and location|rocks and minerals)", "geog"),
    (r"(space and astronomy)", "astr"),
    (r"^science", "biol"),
    (r"^mathematics", "mat"),
    (r"(numbers|measurement|quantity and amount|size and shape|temperature and texture)", "olch"),
    (r"^colours", "shak"),
    (r"(team sports|individual sports|competition and winning|outdoor activities)", "spor"),
    (r"(games|hobbies|social media)", "oyin"),
    (r"(duration|frequency|order and sequence|past and future|time of day|days and dates|"
     r"seasons and months)", "vaqt"),
    (r"(farming)", "qish"),
    (r"^history", "tar"),
    (r"(change and development|problems and solutions|cause and effect|success and failure|"
     r"trying and achieving|plans and intentions|purpose and value)", "jara"),
    (r"(good and bad|similar and different|importance|skills and abilities|strong and weak|"
     r"easy and difficult|new and old|clean and dirty|risk and safety|power and control|"
     r"looking and seeing)", "shak"),
]
DECK2T = [(re.compile(p, re.I), c) for p, c in DECK2T]


def deck_theme(t):
    """Oʻquv bazasi mavzusidan umumiy mavzu kodi (topilmasa None)."""
    if not t:
        return None
    for rx, code in DECK2T:
        if rx.search(t):
            return code
    for rx, code in CAT2T:
        if rx.search(t):
            return code
    return None


# grammatik sinf mavzulari: soʻzning shu turdagi kartasi boʻlsa, u birinchi navbatda grammatik
# birlik («have» — modal/yordamchi feʼl, «of» — predlog), boshqa kartalari qanchalik koʻp boʻlmasin
GRAMMAR_DECK = re.compile(r"^(modal and auxiliary|pronouns|prepositions|determiners|conjunctions|"
                          r"linking words|question words|negation|discourse markers)", re.I)
