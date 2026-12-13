"""Content and settings from the Panchakarma practitioner review (6 Dec 2026).

ASSUMPTIONS holds our recommended answers to the open clinical questions. Harsha and the
reviewer are checking them; change a value here and the app follows. Nothing in this file
suggests a dose or a drug.
"""

# ---- Open clinical questions: recommended answers, pending Harsha and the reviewer.
ASSUMPTIONS = {
    # Q1. Blood in a vega raises a high alert for the Vaidya (record only, no drug advice).
    "blood_in_vega_alerts": True,
    # Q2. Show the classical vega counts next to the grade buttons, as a reference. The Vaidya picks.
    "show_classical_vega_counts": True,
    # Q3. First Samsarjana meal: "dinner" on the procedure day (Harsha, 2 Dec) or "lunch" (reviewer, 6 Dec).
    "first_meal": "dinner",
    # Q4. No stool this morning: the patient waits, the take button stays off, the Vaidya is told.
    "no_stool_holds_dose": True,
    # Q5. "Semi-solid" stool counts toward the soft, unformed stool readiness sign.
    "semi_solid_is_unformed": True,
    # Q6. Sleep is recorded for the Vaidya; poor sleep raises no alert.
    "poor_sleep_alerts": False,
    # Q7. BP: the log reminds the nurse when the last reading is older than this many minutes. No thresholds.
    "bp_reminder_min": 15,
    # Q8. Consent: photo/video clause is a separate optional tick; Marathi offered; the Vaidya countersigns.
    "media_clause_optional": True,
    # Q10. Time to hunger is shown to the Vaidya as a trend only. The app never suggests a dose.
    "hunger_trend_only": True,
}

# ---- Vega log (nurse view). Types per procedure. Q1: list pending Harsha.
VEGA_TYPES = {
    "vamana": [("aushadha", "Medicine (aushadha)"), ("kapha", "Kapha"), ("pitta", "Pitta"),
               ("kapha_pitta", "Kapha and pitta mixed"), ("pana", "Milk or juice drunk (ākaṇṭha pāna)"), ("other", "Other")],
    "virechana": [("mala", "Stool (mala)"), ("pitta", "Pitta"), ("kapha", "Kapha"), ("aushadha", "Medicine (aushadha)"),
                  ("watery", "Watery"), ("other", "Other")],
}

# Vaigiki shuddhi: classical number of vegas per grade. CS Si 1/13 (vamana), CS Si 1/14 (virechana).
VEGA_REFERENCE = {
    "vamana": {"pravara": 8, "madhyama": 6, "avara": 4, "end": "Pittānta (ends with pitta)", "source": "Ca.8.1.13"},
    "virechana": {"pravara": 30, "madhyama": 20, "avara": 10, "end": "Kaphānta (ends with kapha)", "source": "Ca.8.1.14"},
}

# ---- About Panchakarma (patient app). Draft for Harsha to approve.
PANCHAKARMA = {
    "verse": "Ca.1.2.15",
    "en": {
        "title": "What is Panchakarma?",
        "body": "Panchakarma is Ayurveda's set of five cleansing therapies: Vamana (therapeutic vomiting), Virechana (therapeutic purging), "
                "two kinds of Basti (medicated enema) and Nasya (medicine through the nose). They remove the doshas that have built up "
                "in the body, so that later treatment works better. Your Vaidya has chosen {procedure} for you. It happens in three stages, "
                "and Saathi guides you through each one.",
        "stages": [
            {"key": "purva", "name": "Pūrvakarma · Preparation", "where": "At home, 3 to 7 days",
             "text": "Snehapana: a small dose of medicated ghee every morning, raised day by day, then oil massage and steam. Your Vaidya checks your readiness signs every day."},
            {"key": "pradhana", "name": "Pradhāna karma · Main procedure", "where": "At the clinic, 1 day",
             "vamana": "Vamana: you drink milk or sugarcane juice, then a medicine that makes you vomit. The clinic team watches you, your pulse and your blood pressure throughout.",
             "virechana": "Virechana: you take a medicine that makes you pass stools several times. The clinic team watches you, your pulse and your blood pressure throughout."},
            {"key": "paschat", "name": "Paścāt karma · Recovery", "where": "At home, 3 to 7 days",
             "text": "Samsarjana: a step-by-step diet, from thin rice gruel back to normal food, while your digestion recovers. Keep the do and avoid list."},
        ],
    },
    "hi": {
        "title": "पंचकर्म क्या है?",
        "body": "पंचकर्म आयुर्वेद की पाँच शोधन चिकित्साएँ हैं: वमन (औषधि से उल्टी), विरेचन (औषधि से दस्त), दो प्रकार की बस्ति (औषधीय एनीमा) "
                "और नस्य (नाक से औषधि)। ये शरीर में जमा दोषों को बाहर निकालती हैं, जिससे आगे का उपचार बेहतर काम करता है। आपके वैद्य जी ने आपके लिए "
                "{procedure} चुना है। यह तीन चरणों में होता है, और साथी हर चरण में आपका साथ देगा।",
        "stages": [
            {"key": "purva", "name": "पूर्वकर्म · तैयारी", "where": "घर पर, 3 से 7 दिन",
             "text": "स्नेहपान: हर सुबह औषधीय घी की थोड़ी मात्रा, जो रोज़ बढ़ती है; फिर तेल मालिश और भाप। वैद्य जी रोज़ तैयारी के लक्षण देखते हैं।"},
            {"key": "pradhana", "name": "प्रधान कर्म · मुख्य प्रक्रिया", "where": "क्लिनिक में, 1 दिन",
             "vamana": "वमन: आप दूध या गन्ने का रस पीते हैं, फिर उल्टी कराने वाली औषधि। क्लिनिक की टीम पूरे समय आपकी नाड़ी और रक्तचाप देखती है।",
             "virechana": "विरेचन: आप ऐसी औषधि लेते हैं जिससे कई बार दस्त होते हैं। क्लिनिक की टीम पूरे समय आपकी नाड़ी और रक्तचाप देखती है।"},
            {"key": "paschat", "name": "पश्चात् कर्म · स्वास्थ्य लाभ", "where": "घर पर, 3 से 7 दिन",
             "text": "संसर्जन क्रम: पतली पेया से धीरे-धीरे सामान्य भोजन तक का आहार, जब तक पाचन ठीक हो। करने और न करने की सूची का पालन करें।"},
        ],
    },
}

PROCEDURE_NAME = {"en": {"vamana": "Vamana", "virechana": "Virechana"}, "hi": {"vamana": "वमन", "virechana": "विरेचन"}}

def stage_of(phase):
    return {"snehapana": "purva", "bridge": "purva", "samsarjana": "paschat"}.get(phase)

def panchakarma_info(course, lang):
    L = PANCHAKARMA.get(lang) or PANCHAKARMA["en"]
    proc = course.get("procedure", "vamana")
    name = PROCEDURE_NAME.get(lang, PROCEDURE_NAME["en"]).get(proc, proc.title())
    stages = []
    for s in L["stages"]:
        stages.append({"key": s["key"], "name": s["name"], "where": s["where"], "text": s.get("text") or s.get(proc) or s.get("vamana")})
    return {"title": L["title"], "body": L["body"].format(procedure=name), "stages": stages,
            "current": stage_of(course.get("phase")), "verse_id": PANCHAKARMA["verse"]}

# ---- Consent. Clauses follow the Ayurveda hospital patient consent form the reviewer shared
# (Marathi original, translated by the team; Harsha to check). Two consents: before Snehapana, before Vamana.
CONSENT_KINDS = ("snehapana", "vamana")

TREATMENT = {
    "snehapana": {"en": "Snehapana (ghee), svedana (oil massage and steam), {procedure} at the clinic, and the Samsarjana recovery diet",
                  "hi": "स्नेहपान (घी), स्वेदन (तेल मालिश और भाप), क्लिनिक में {procedure}, और संसर्जन आहार",
                  "mr": "स्नेहपान (तूप), स्वेदन (तेल मालिश व वाफ), दवाखान्यात {procedure}, आणि संसर्जन आहार"},
    "vamana": {"en": "{procedure} at the clinic tomorrow, and the Samsarjana recovery diet after it",
               "hi": "कल क्लिनिक में {procedure}, और उसके बाद संसर्जन आहार",
               "mr": "उद्या दवाखान्यात {procedure}, आणि त्यानंतर संसर्जन आहार"},
}

EXPLAIN = {
    "snehapana": {
        "en": "For the next 3 to 7 days you will take a dose of medicated ghee every morning, set by your Vaidya. After that comes oil massage and steam, "
              "then {procedure} at the clinic, then a recovery diet at home. Saathi reminds you, asks a few questions each day, and sends your answers to your Vaidya. "
              "You can ask questions or stop at any time.",
        "hi": "अगले 3 से 7 दिन आप हर सुबह वैद्य जी द्वारा तय मात्रा में औषधीय घी लेंगे। उसके बाद तेल मालिश और भाप, फिर क्लिनिक में {procedure}, "
              "फिर घर पर संसर्जन आहार। साथी आपको याद दिलाएगा, रोज़ कुछ प्रश्न पूछेगा और आपके उत्तर वैद्य जी को भेजेगा। आप कभी भी प्रश्न पूछ सकते हैं या रोक सकते हैं।",
        "mr": "पुढील 3 ते 7 दिवस तुम्ही रोज सकाळी वैद्यांनी ठरवलेल्या मात्रेत औषधी तूप घ्याल. त्यानंतर तेल मालिश व वाफ, मग दवाखान्यात {procedure}, "
              "आणि घरी संसर्जन आहार. साथी तुम्हाला आठवण करून देईल, रोज काही प्रश्न विचारेल व तुमची उत्तरे वैद्यांना पाठवेल. तुम्ही कधीही प्रश्न विचारू शकता किंवा थांबवू शकता.",
    },
    "vamana": {
        "en": "Tomorrow at the clinic you will drink milk or sugarcane juice and then a medicine that makes you vomit, under supervision. "
              "You may feel tired, thirsty or dizzy for a few hours. The clinic team watches your pulse and blood pressure throughout. "
              "You can ask questions or stop at any time.",
        "hi": "कल क्लिनिक में आप दूध या गन्ने का रस पिएँगे, फिर निगरानी में उल्टी कराने वाली औषधि लेंगे। कुछ घंटे थकान, प्यास या चक्कर लग सकते हैं। "
              "क्लिनिक की टीम पूरे समय आपकी नाड़ी और रक्तचाप देखती है। आप कभी भी प्रश्न पूछ सकते हैं या रोक सकते हैं।",
        "mr": "उद्या दवाखान्यात तुम्ही दूध किंवा उसाचा रस प्याल, मग देखरेखीखाली उलटी करवणारे औषध घ्याल. काही तास थकवा, तहान किंवा चक्कर येऊ शकते. "
              "दवाखान्याची टीम संपूर्ण वेळ तुमची नाडी व रक्तदाब तपासते. तुम्ही कधीही प्रश्न विचारू शकता किंवा थांबवू शकता.",
    },
}

FORM = {
    "en": {"title": "Patient consent",
           "intro": "I, {name}, give my consent to {vaidya}, and to the assistants they choose, to give me the treatment below for the illness stated below.",
           "illness": "Illness", "treatment": "Treatment",
           "clauses": [("no_guarantee", "I accept that the success of this treatment cannot be guaranteed, and that no guarantee has been given."),
                       ("not_safe", "I have been clearly told that no snehana, svedana, Panchakarma or other treatment is completely safe, and that it can put my life at risk."),
                       ("extra", "The Vaidya has told me that, if needed, some other Panchakarma or treatment beyond the one above may have to be done.")],
           "media": "Optional: I allow photos and video of my procedure to be recorded and used, without my name, for teaching and research.",
           "read_self": "I have read this form myself.",
           "read_to_me": "This form was read out to me and explained in a language I understand.",
           "final": "I give my full consent to the treatment stated above."},
    "hi": {"title": "रोगी सहमति पत्र",
           "intro": "मैं, {name}, {vaidya} और उनके द्वारा चुने गए सहायकों को, नीचे लिखी बीमारी के लिए नीचे लिखा उपचार देने की सहमति देता/देती हूँ।",
           "illness": "बीमारी", "treatment": "उपचार",
           "clauses": [("no_guarantee", "मैं मानता/मानती हूँ कि इस उपचार की सफलता की गारंटी नहीं दी जा सकती, और कोई गारंटी नहीं दी गई है।"),
                       ("not_safe", "मुझे स्पष्ट बताया गया है कि कोई भी स्नेहन, स्वेदन, पंचकर्म या अन्य उपचार पूरी तरह सुरक्षित नहीं होता, और इससे जान को खतरा हो सकता है।"),
                       ("extra", "वैद्य जी ने मुझे बताया है कि ज़रूरत पड़ने पर ऊपर लिखे उपचार के अलावा कोई अन्य पंचकर्म या उपचार करना पड़ सकता है।")],
           "media": "वैकल्पिक: मैं अपनी प्रक्रिया की फ़ोटो और वीडियो लेने और उन्हें, मेरे नाम के बिना, शिक्षा और शोध के लिए उपयोग करने की अनुमति देता/देती हूँ।",
           "read_self": "मैंने यह पत्र स्वयं पढ़ा है।",
           "read_to_me": "यह पत्र मुझे पढ़कर सुनाया गया और मेरी समझ की भाषा में समझाया गया।",
           "final": "मैं ऊपर लिखे उपचार के लिए पूरी सहमति देता/देती हूँ।"},
    "mr": {"title": "रुग्ण संमतीपत्रक",
           "intro": "मी, {name}, {vaidya} यांना व त्यांनी निवडलेल्या त्यांच्या सहायकांना माझ्यावर खाली नमूद केलेल्या व्याधीवर खाली नमूद केलेले उपचार करण्यास संमती देत आहे.",
           "illness": "शारीरिक किंवा मानसिक व्याधी", "treatment": "वैद्यकीय उपचाराचा तपशील",
           "clauses": [("no_guarantee", "या उपचाराच्या यशाची खात्री देता येणार नाही व दिलेली नाही हे मला मान्य आहे."),
                       ("not_safe", "कोणतेही स्नेहन, स्वेदन, पंचकर्म आणि शमनोपचार संपूर्णतः सुरक्षित नसतात आणि त्यामुळे जिवाला धोका होण्याची स्पष्ट कल्पना मला दिली गेली आहे."),
                       ("extra", "वर नमूद केलेल्या उपचारांशिवाय गरज पडल्यास काही पंचकर्म वा इतर उपाययोजना करावी लागते, याची कल्पना वैद्याने मला दिली आहे.")],
           "media": "ऐच्छिक: माझ्या उपचाराचे छायाचित्रण व चलचित्रण करण्यास आणि ते, माझ्या नावाशिवाय, शिक्षण व संशोधनासाठी वापरण्यास मी मान्यता देत आहे.",
           "read_self": "वरील संमतीपत्र मी वाचले आहे.",
           "read_to_me": "वरील संमतीपत्र मला वाचून दाखवले आहे व मला समजेल अशा भाषेत समजावून सांगण्यात आले आहे.",
           "final": "मी वरील नमूद उपचारांसाठी पूर्ण संमती देत आहे."},
}

CLAUSE_KEYS = [k for k, _ in FORM["en"]["clauses"]]
PROCEDURE_NAME["mr"] = {"vamana": "वमन", "virechana": "विरेचन"}

def consent_form(kind, course, patient, lang):
    L = lang if lang in FORM else "en"
    F = FORM[L]
    proc = PROCEDURE_NAME[L].get(course.get("procedure", "vamana"), course.get("procedure", ""))
    illness = ", ".join(d["display"] for d in patient.get("diagnosis", [])) or "–"
    return {"kind": kind, "lang": L, "title": F["title"], "clinic": course.get("clinic"), "vaidya": course.get("vaidya"),
            "intro": F["intro"], "illness_label": F["illness"], "illness": illness,
            "treatment_label": F["treatment"], "treatment": TREATMENT[kind][L].format(procedure=proc),
            "explain": EXPLAIN[kind][L].format(procedure=proc),
            "clauses": [{"key": k, "text": t} for k, t in F["clauses"]], "media": F["media"],
            "read_self": F["read_self"], "read_to_me": F["read_to_me"], "final": F["final"],
            "media_optional": ASSUMPTIONS["media_clause_optional"]}
