"""Curated verse cards and the glossary that bridge English questions to Sanskrit verses.

Every card points at a SARIT verse ID that exists in data/verses.json (checked by tests).
"gist" is a short plain-English summary written by the AYUVERSE team for retrieval and display.
It is NOT a published translation; the clinical lead (BAMS) reviews each one.
"""

CARDS = [
    # Snehapana: readiness signs
    {"id": "Ca.1.13.57", "topic": "oleation-signs", "gist": "Signs of inadequate oleation (asnigdha): hard, dry, knotted stool; vata not moving downward; weak digestion; roughness and dryness of the body.",
     "tags": "inadequate oleation not enough asnigdha dry stool hard stool snehapana signs"},
    {"id": "Ca.1.13.58", "topic": "oleation-signs", "gist": "Signs of adequate oleation (samyak snigdha): flatus moves downward, digestive fire is strong, stool is oily and unformed, the body becomes soft and unctuous.",
     "tags": "adequate proper complete oleation samyak snigdha lakshana readiness signs snehapana ready stop"},
    {"id": "Ca.1.13.59", "topic": "oleation-signs", "gist": "Signs of excessive oleation (atisnigdha): pallor, heaviness, sluggishness, undigested stool, drowsiness, loss of taste, nausea.",
     "tags": "excessive over oleation atisnigdha too much ghee pallor heaviness nausea drowsiness"},
    {"id": "Ah.1.16.30", "topic": "oleation-signs", "gist": "Ashtanga Hridaya: oleate until proper oleation appears or the sneha becomes habitual; signs include downward movement of vata, kindled agni, oily unformed stool.",
     "tags": "ashtanga hridaya signs proper oleation samyak snigdha"},
    {"id": "Ah.1.16.31", "topic": "oleation-signs", "gist": "Ashtanga Hridaya adds aversion to sneha (snehodvega) and tiredness (klama) as signs of proper oleation; in excess, pallor and discharge from nose, mouth and anus.",
     "tags": "ashtanga hridaya aversion to ghee tiredness klama snehodvega proper oleation excess"},
    # Duration, dose, timing
    {"id": "Ca.1.13.51", "topic": "duration", "gist": "Oleation is carried to its limit in three nights at the least and seven nights at the most.",
     "tags": "how many days duration snehapana three seven days maximum minimum"},
    {"id": "Ca.1.13.65", "topic": "duration", "gist": "A person with soft bowels (mridu koshtha) is oleated in three nights of plain sneha; one with hard bowels (krura koshtha) in seven nights.",
     "tags": "koshtha mridu krura soft hard bowel days duration three seven"},
    {"id": "Ca.8.1.6", "topic": "duration", "gist": "The oleated person is to be given sudation; oleation lasts at least three days and at most seven.",
     "tags": "three days minimum seven days maximum oleation svedana duration"},
    {"id": "Ah.1.16.29", "topic": "duration", "gist": "Ashtanga Hridaya: take plain sneha for three days with soft bowels and seven days with hard bowels.",
     "tags": "ashtanga hridaya days koshtha soft hard three seven"},
    {"id": "Ah.1.16.17", "topic": "dose", "gist": "Ashtanga Hridaya: dose sizes are judged by how long the sneha takes to digest (about two, four or eight yamas).",
     "tags": "dose matra digestion time hours yama"},
    {"id": "Ah.1.16.18", "topic": "dose", "gist": "Ashtanga Hridaya: doses are small, medium and large, and a smaller trial dose (hrasiyasi) is given first after assessing the doshas.",
     "tags": "dose matra hrasiyasi test dose trial dose first dose small medium large"},
    {"id": "Ca.1.13.61", "topic": "timing", "gist": "For cleansing (shodhana), drink the sneha after the previous night's food has digested; for pacifying (shamana), take it at mealtime when hungry.",
     "tags": "when time of day morning hour empty stomach taken dose timing shodhana shamana digested"},
    {"id": "Ah.1.16.19", "topic": "timing", "gist": "Ashtanga Hridaya: for cleansing, take a large plain dose once yesterday's food is digested.",
     "tags": "when time of day morning hour empty stomach taken dose timing shodhana digested"},
    {"id": "Ca.1.13.22", "topic": "anupana", "gist": "Warm water is drunk after ghee; soup after oil; rice-water after animal fat or marrow; or warm water after any of them.",
     "tags": "what to drink after ghee warm water anupana"},
    # Conduct and diet during snehapana
    {"id": "Ca.1.13.60", "topic": "conduct", "gist": "The day before drinking sneha, eat liquid, warm, non-heavy food in proper measure, not too oily and not mixed.",
     "tags": "diet day before snehapana food dinner light warm"},
    {"id": "Ca.1.13.62", "topic": "conduct", "gist": "Use warm water for everything, keep celibacy, sleep only at night, and do not hold back stool, urine, flatus or belching.",
     "tags": "conduct do advice warm water celibacy sleep night urges during snehapana"},
    {"id": "Ca.1.13.63", "topic": "conduct", "gist": "Avoid exercise, loud speech, anger, grief, cold and sun; stay out of wind; use a comfortable bed and seat.",
     "tags": "avoid conduct exercise anger grief cold sun wind during snehapana restrictions"},
    {"id": "Ca.1.13.64", "topic": "conduct", "gist": "Eating oily food on top of sneha, or breaking the regimen, causes severe disease.",
     "tags": "warning breaking regimen oily food severe disease"},
    {"id": "Ah.1.16.26", "topic": "conduct", "gist": "Ashtanga Hridaya: use warm water, keep celibacy, sleep at night, do not hold urges; avoid exercise, anger, grief, cold and sun.",
     "tags": "ashtanga hridaya conduct do avoid during snehapana"},
    {"id": "Ah.1.16.27", "topic": "conduct", "gist": "Ashtanga Hridaya: also avoid wind, riding, travel, long walks, much talking, sitting too long, very low or high pillows, day sleep, smoke and dust.",
     "tags": "avoid travel riding day sleep smoke dust pillow restrictions"},
    {"id": "Ah.1.16.28", "topic": "conduct", "gist": "Ashtanga Hridaya: keep these restrictions for as many days afterwards as the days sneha was taken.",
     "tags": "how long restrictions after snehapana same number of days"},
    {"id": "Ca.1.13.82", "topic": "vicharana", "gist": "Sneha mixed into food (vicharana) suits those who dislike sneha, are used to it, have soft bowels, cannot bear hardship, or drink alcohol daily.",
     "tags": "vicharana sneha mixed in food aversion dislike ghee cannot drink"},
    # Who should not be oleated
    {"id": "Ca.1.13.53", "topic": "contraindication", "gist": "Oleation is not advised for those who need drying therapy, other than for cleansing, and for those with greatly increased kapha and fat.",
     "tags": "who should not snehapana contraindication kapha meda obese"},
    {"id": "Ca.1.13.54", "topic": "contraindication", "gist": "Not to be oleated: those with discharges from mouth or anus, constantly weak digestion, thirst, fainting, pregnant women, dryness of the palate.",
     "tags": "who should not contraindication pregnant pregnancy weak digestion fainting thirst"},
    {"id": "Ca.1.13.55", "topic": "contraindication", "gist": "Not to be oleated: aversion to food, vomiting, abdominal disease, ama, poisoning, weakness, exhaustion, intoxication.",
     "tags": "who should not contraindication vomiting weak exhausted intoxication"},
    {"id": "Ca.1.13.56", "topic": "contraindication", "gist": "Nor during nasal or enema therapy; in these people snehapana causes severe disease.",
     "tags": "who should not contraindication nasya basti"},
    # Complications
    {"id": "Ca.1.13.70", "topic": "complications", "gist": "With strong digestion and pitta in the grahani, ingested sneha is burnt up quickly by the digestive fire.",
     "tags": "complications strong agni pitta burning thirst"},
    {"id": "Ca.1.13.75", "topic": "complications", "gist": "Improper snehapana causes drowsiness, nausea, distension, fever, stiffness, loss of sensation, skin disease, itching, pallor, oedema, piles, loss of appetite, thirst.",
     "tags": "complications improper snehapana side effects nausea fever itching"},
    {"id": "Ca.1.13.76", "topic": "complications", "gist": "It can also cause abdominal disease, grahani disorders, heaviness, speech impairment, colic and ama disorders.",
     "tags": "complications improper snehapana colic heaviness"},
    # Bridging to the procedure
    {"id": "Ca.1.13.80", "topic": "gap", "gist": "Take the purgative after a gap of three nights from oleation, eating liquid, warm, unctuous food with meat soup and rice in those three days.",
     "tags": "gap virechana after snehapana three days purgation"},
    {"id": "Ca.1.13.81", "topic": "gap", "gist": "For emesis, take the emetic after a gap of one day, eating the same way.",
     "tags": "gap vamana after snehapana one day emesis"},
    {"id": "Ca.8.1.8", "topic": "vamana-prep", "gist": "After oleation and sudation, the doshas are excited with village, marshy and aquatic meat soups and milk before emesis.",
     "tags": "day before vamana food diet kapha excite utkleshana"},
    {"id": "Ca.8.1.15", "topic": "vamana-signs", "gist": "Signs of proper emesis (samyag vamana): kapha comes out first, then pitta, then vata, in that order. For purgation, count the bouts after the first two or three that carry stool.",
     "tags": "signs proper vamana emesis samyak vamita samyag yoga well done successful kapha pitta vata order bouts virechana count"},
    {"id": "Ca.8.1.14", "topic": "vamana-grade", "gist": "Grading of cleansing by bouts and quantity; emesis should end with pitta, purgation with kapha.",
     "tags": "vamana grade pravara madhyama avara vega antiki pitta end"},
    # After the procedure
    {"id": "Ca.8.1.11", "topic": "samsarjana", "gist": "After cleansing, take peya, vilepi, plain and seasoned soup, and meat soup, three, two or one meal-times each, by the grade of cleansing.",
     "tags": "samsarjana krama diet after vamana virechana peya vilepi yusha meals annakala"},
    {"id": "Ah.1.18.29", "topic": "samsarjana", "gist": "Ashtanga Hridaya: take peya, vilepi, plain and seasoned yusha and rasa for three, two or one meal-times by superior, medium or minor cleansing.",
     "tags": "samsarjana ashtanga hridaya diet after cleansing meals"},
    {"id": "Ca.8.1.54", "topic": "parihara", "gist": "The restriction period is twice the time the therapy took; avoid sitting or standing too long, much talking, riding, day sleep, sex and holding urges.",
     "tags": "restrictions after shodhana how long parihara twice avoid"},
    {"id": "Ca.8.1.26", "topic": "parihara", "gist": "After purgation, avoid niruha basti for seven days, and after niruha avoid purgation.",
     "tags": "after virechana basti seven days"},
    {"id": "Ca.8.1.20", "topic": "parihara", "gist": "Excess purgation causes loss of sleep and strength; on the ninth day after a mixed diet, give ghee or an oil enema.",
     "tags": "ninth day after virechana ghee anuvasana"},
    # Who should not have the procedure
    {"id": "Ca.8.2.8", "topic": "contraindication-procedure", "gist": "Not fit for emesis (avamya): the injured, wasted, very obese or thin, children, the old, the weak, exhausted, thirsty, hungry, pregnant women, those with heart disease, and others.",
     "tags": "who should not vamana contraindication child children pregnant heart disease elderly"},
    {"id": "Ca.8.2.11", "topic": "contraindication-procedure", "gist": "Not fit for purgation (avirechya): the delicate, those with anal injury or prolapse, bleeding downward, weak digestion, indigestion, new fever, and others.",
     "tags": "who should not virechana contraindication purgation"},
]

# English to Sanskrit query expansion for searching the full corpus
GLOSSARY = {
    "oleation": "sneha snehana snigdha", "ghee": "ghṛta sarpis sneha", "oil": "taila",
    "vomiting": "vamana chardi", "emesis": "vamana", "purgation": "virecana", "virechana": "virecana",
    "diet": "āhāra anna peyā", "gruel": "peyā vilepī", "digestion": "agni jīrṇa pāka",
    "fever": "jvara", "pregnant": "garbhiṇī", "child": "bāla", "heart": "hṛdroga",
    "restriction": "parihāra", "sleep": "svapna nidrā", "stool": "purīṣa varcas", "thirst": "tṛṣṇā",
}

# Texts NOT in the corpus: questions about them must abstain
NOT_IN_CORPUS = ["bhela", "kashyapa", "harita", "sharngadhara", "bhavaprakasha", "madhava nidana", "chakradatta"]
