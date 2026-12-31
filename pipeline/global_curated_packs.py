"""Worldwide, multi-region curated knowledge sets with explicit authoritative source citations
and bilingual Arabic/English/French variants.

Ensures balanced representation across Africa, Asia, Europe, North America,
South America, Middle East & Arab World, and Oceania across non-geographic and
cultural categories alike (food, drinks, desserts, cars, sports, traditions,
mythology, tech, landmarks, flags, currencies, wildlife, professions, anatomy).
"""

from __future__ import annotations

from authoritative_knowledge import ans, q_item
from thin_categories_expansion import build_thin_category_packs


def _pack(
    qid: str,
    cat: str,
    diff: str,
    prompt_ar: str,
    entries: list[tuple],
    sources: list[str],
    explanation: str = "",
) -> dict:
    answers = []
    for e in entries:
        if len(e) == 2:
            ar, en = e
            al = []
        else:
            ar, en, al = e[0], e[1], e[2]
        answers.append(ans(ar, en, al))
    return q_item(qid, cat, diff, prompt_ar, answers, sources, explanation)


def build_global_curated_packs() -> list[dict]:
    items: list[dict] = []

    # ------------------------------------------------------------------
    # FOOD, DESSERTS, DRINKS, COOKING (Worldwide Cuisine Representation)
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-food-africa", "food", "medium",
        "كم تقدر تذكر أطباقاً ومأكولات تقليدية من إفريقيا جنوب الصحراء؟",
        [
            ("أرز الجولوف (Jollof Rice)", "Jollof Rice", ["جولوف", "Jollof"]),
            ("الإنجيرا (Injera)", "Injera", ["انجيرا"]),
            ("الثيبوديين (Thieboudienne)", "Thieboudienne", ["تشيبودين"]),
            ("الفوفو (Fufu)", "Fufu", ["فوفو"]),
            ("الأوغالي (Ugali)", "Ugali", ["اوغالي"]),
            ("البوبوتي (Bobotie)", "Bobotie", ["بوبوتي"]),
            ("نياما تشوما (Nyama Choma)", "Nyama Choma", ["نياما تشوما"]),
            ("السويا (Suya)", "Suya", ["سويا"]),
            ("باني تشاو (Bunny Chow)", "Bunny Chow", ["باني تشاو"]),
            ("المافي (Mafe)", "Mafe", ["مافي", "حساء الفول السوداني"]),
            ("الأتيكي (Attieke)", "Attieke", ["اتيكي"]),
            ("ندولي (Ndole)", "Ndole", ["ندولي"]),
            ("دورو وات (Doro Wat)", "Doro Wat", ["دورو وات"]),
            ("كاشوبا (Cachupa)", "Cachupa", ["كاشوبا"]),
            ("إغوسي (Egusi Soup)", "Egusi Soup", ["شوربة إغوسي"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-food-latam", "food", "medium",
        "كم تقدر تذكر أطباقاً ومأكولات شهيرة من أمريكا الجنوبية؟",
        [
            ("الفيجوادا (Feijoada)", "Feijoada", ["فيجوادا"]),
            ("السيفيتشي (Ceviche)", "Ceviche", ["سيفيتشي", "سيبيشي"]),
            ("الأسادو (Asado)", "Asado", ["اسادو"]),
            ("الإمباناداس (Empanadas)", "Empanadas", ["امبانادا", "إمبانادا"]),
            ("الأريبا (Arepa)", "Arepa", ["اريبا", "أريباس"]),
            ("باو دي كيجو (خبز الجبن البرازيلي)", "Pao de Queijo", ["Pao de Queijo", "باو دي كيجو"]),
            ("الشوراسكو (Churrasco)", "Churrasco", ["شوراسكو"]),
            ("الموكيكا (Moqueca)", "Moqueca", ["موكيكا"]),
            ("لومو سالتادو (Lomo Saltado)", "Lomo Saltado", ["لومو سالتادو"]),
            ("بانديا بايسا (Bandeja Paisa)", "Bandeja Paisa", ["بانديا بايسا"]),
            ("بابيلون كريولو", "Pabellon Criollo", ["Pabellon Criollo"]),
            ("تشوريبان (Choripan)", "Choripan", ["تشوريبان"]),
            ("كوسينيا (Coxinha)", "Coxinha", ["كوسينيا"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-food-east-asia", "food", "easy",
        "كم تقدر تذكر أطباقاً ومأكولات شهيرة من شرق وجنوب شرق آسيا؟",
        [
            ("السوشي", "Sushi", ["Sushi"]),
            ("الرامن", "Ramen", ["Ramen"]),
            ("التيمبورا", "Tempura", ["Tempura"]),
            ("الكيمتشي", "Kimchi", ["Kimchi"]),
            ("البيبيمباب", "Bibimbap", ["Bibimbap"]),
            ("بط بكين", "Peking Duck", ["Peking Duck"]),
            ("الديم سام", "Dim Sum", ["Dim Sum"]),
            ("باد تاي", "Pad Thai", ["Pad Thai"]),
            ("فو الفيتنامي (Pho)", "Pho", ["Pho", "حساء فو"]),
            ("ريندانغ (Rendang)", "Rendang", ["Rendang"]),
            ("ناسي غورنغ", "Nasi Goreng", ["Nasi Goreng"]),
            ("لاكسا", "Laksa", ["Laksa"]),
            ("بولغوغي", "Bulgogi", ["Bulgogi"]),
            ("ساتاي", "Satay", ["Satay"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-food-south-asia", "food", "easy",
        "كم تقدر تذكر أطباقاً ومأكولات من جنوب آسيا (الهند وباكستان وبنغلاديش)؟",
        [
            ("البرياني", "Biryani", ["برياني"]),
            ("دجاج تندوري", "Tandoori Chicken", ["تندوري"]),
            ("دجاج بالزبدة (Butter Chicken)", "Butter Chicken", ["باتر تشيكن"]),
            ("السمبوسة", "Samosa", ["سمبوسك", "Samosa"]),
            ("خبز النان", "Naan", ["نان"]),
            ("ماسالا دوسا", "Masala Dosa", ["دوسا"]),
            ("تيكا ماسالا", "Chicken Tikka Masala", ["تيكا ماسالا"]),
            ("دال العدس (Dal)", "Dal", ["دال"]),
            ("الباني بوري (Pani Puri)", "Pani Puri", ["باني بوري"]),
            ("الكاري الهندي", "Curry", ["كاري"]),
            ("البلاو (Pulao)", "Pulao", ["بولاو"]),
            ("نهاري (Nihari)", "Nihari", ["نهاري"]),
            ("شاباتي (Chapati)", "Chapati", ["تشاباتي"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-food-arab-levant", "food", "easy",
        "كم تقدر تذكر أطباقاً عربية تقليدية من المشرق والخليج ووادي النيل والمغرب العربي؟",
        [
            ("المنسف الأردني", "Mansaf", ["منسف"]),
            ("المقلوبة", "Maqluba", ["مقلوبة"]),
            ("الكبسة", "Kabsa", ["كبسة"]),
            ("الكشري المصري", "Koshari", ["كشري"]),
            ("الفول المدمس", "Ful Medames", ["فول مدمس"]),
            ("الكسكسي المغاربي", "Couscous", ["كسكس", "كسكسي"]),
            ("الطاجين المغربي", "Tagine", ["طاجين"]),
            ("الحمص بالطحينة", "Hummus", ["حمص"]),
            ("الفلافل (الطعمية)", "Falafel", ["فلافل", "طعمية"]),
            ("الكبة الشامية", "Kibbeh", ["كبة"]),
            ("المسخن الفلسطيني", "Musakhan", ["مسخن"]),
            ("المسقوف العراقي", "Masgouf", ["مسقوف"]),
            ("المندي اليمني", "Mandi", ["مندي"]),
            ("المجدرة", "Mujadara", ["مجدرة"]),
            ("التبولة", "Tabbouleh", ["تبولة"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-food-oceania-na", "food", "hard",
        "كم تقدر تذكر مأكولات وأطباقاً معروفة في أوقيانوسيا وأمريكا الشمالية (خارج الولايات المتحدة وداخلها)؟",
        [
            ("البوتين الكندي (Poutine)", "Poutine", ["بوتين"]),
            ("شراب القيقب الكندي", "Maple Syrup", ["Maple Syrup"]),
            ("التاكو المكسيكي", "Tacos", ["تاكو"]),
            ("الغواكامولي", "Guacamole", ["جواكامولي"]),
            ("التاماليس", "Tamales", ["تامال"]),
            ("دجاج الجيرك الجامايكي", "Jerk Chicken", ["Jerk Chicken"]),
            ("هانغي الماوري (Hangi)", "Hangi", ["هانغي"]),
            ("فطيرة اللحم الأسترالية", "Australian Meat Pie", ["Meat Pie"]),
            ("فيجيميت (Vegemite)", "Vegemite", ["فيجيمايت"]),
            ("روبا فييخا الكوبية", "Ropa Vieja", ["Ropa Vieja"]),
            ("غالو بينتو الكوستاريكي", "Gallo Pinto", ["Gallo Pinto"]),
            ("الغامبو (Gumbo)", "Gumbo", ["غامبو"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-dessert-world", "desserts", "medium",
        "كم تقدر تذكر حلويات تقليدية مشهورة من قارات العالم المختلفة؟",
        [
            ("البافلوفا (أستراليا ونيوزيلندا)", "Pavlova", ["بافلوفا"]),
            ("كعكة اللامينغتون (أستراليا)", "Lamington", ["لامينغتون"]),
            ("الموتشي الياباني", "Mochi", ["موتشي"]),
            ("الجلاب جامون الهندي", "Gulab Jamun", ["غولاب جامون"]),
            ("البقلاوة", "Baklava", ["بقلاوة"]),
            ("الكنافة", "Knafeh", ["كنافة"]),
            ("التيراميسو الإيطالي", "Tiramisu", ["تيراميسو"]),
            ("البريغاديرو البرازيلي", "Brigadeiro", ["بريغاديرو"]),
            ("الألفاخور الأرجنتيني", "Alfajor", ["الفاجور", "ألفاخور"]),
            ("التشورو الإسباني واللاتيني", "Churros", ["تشوروس"]),
            ("التريس ليتشيس", "Tres Leches Cake", ["تريس ليتشيس"]),
            ("الماندازي الإفريقي (Mandazi)", "Mandazi", ["ماندازي"]),
            ("الكويك الإندونيسي والماليزي", "Kueh", ["كوي"]),
            ("ميلك تارت الجنوب إفريقي", "Melktert", ["ميلك تارت"]),
            ("الماكارون الفرنسي", "Macaron", ["ماكارون"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-drinks-world", "drinks", "easy",
        "كم تقدر تذكر مشروبات تقليدية وعالمية شهيرة من مختلف القارات؟",
        [
            ("شاي الماتشا الياباني", "Matcha", ["ماتشا"]),
            ("شاي الماسالا الهندي", "Masala Chai", ["تشاي ماسالا", "شاي كرك"]),
            ("اليربا ماتي (أمريكا الجنوبية)", "Yerba Mate", ["متة", "ماتي"]),
            ("الكركديه / البيساب الإفريقي", "Bissap", ["كركديه", "بيساب"]),
            ("شاي الرويبوس الجنوب إفريقي", "Rooibos", ["رويبوس"]),
            ("الأورتشاتا (المكسيك وإسبانيا)", "Horchata", ["هورشاتا"]),
            ("اللاسي الهندي", "Lassi", ["لاسي", "مانجو لاسي"]),
            ("الشاي المغاربي بالنعناع", "Maghrebi Mint Tea", ["أتاي", "شاي بالنعناع"]),
            ("القهوة العربية", "Arabic Coffee", ["قهوة عربية"]),
            ("القهوة التركية", "Turkish Coffee", ["قهوة تركية"]),
            ("شاي الفقاعات التايواني (Boba)", "Bubble Tea", ["بوبا", "Bubble Tea"]),
            ("الجلاب الشامي", "Jallab", ["جلاب"]),
            ("السحلب", "Sahlab", ["سحلب"]),
            ("الإسبريسو الإيطالي", "Espresso", ["إسبريسو"]),
            ("القهوة الإثيوبية (Buna)", "Ethiopian Coffee", ["بونا"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-cooking-spices", "cooking-recipes", "easy",
        "كم تقدر تذكر توابل وخلطات بهارات عالمية شهيرة في المطبخ الدولي؟",
        [
            ("الكركم", "Turmeric", ["كركم"]),
            ("الزعفران", "Saffron", ["زعفران"]),
            ("الهيل (الحبهان)", "Cardamom", ["هيل", "حبهان"]),
            ("القرفة", "Cinnamon", ["قرفة"]),
            ("الكمون", "Cumin", ["كمون"]),
            ("البابريكا", "Paprika", ["فلفل أحمر حلو"]),
            ("الزنجبيل", "Ginger", ["زنجبيل"]),
            ("غارام ماسالا (الهند)", "Garam Masala", ["غارام ماسالا"]),
            ("رأس الحانوت (المغرب العربي)", "Ras el Hanout", ["راس الحانوت"]),
            ("البربيري الإثيوبي (Berbere)", "Berbere", ["بربيري"]),
            ("الزعتر الشامي", "Za'atar", ["زعتر"]),
            ("الأوريغانو", "Oregano", ["اوريجانو"]),
            ("بهارات الخمسة الصينية", "Five-spice powder", ["Five-spice"]),
            ("السماق", "Sumac", ["سماق"]),
            ("القرنفل", "Cloves", ["قرنفل"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cooking-methods", "cooking-recipes", "medium",
        "كم تقدر تذكر طرق وتقنيات طهي مستخدمة في مطابخ العالم؟",
        [
            ("الشواء (Grilling)", "Grilling", ["شوي"]),
            ("السلق (Boiling)", "Boiling", ["سلق"]),
            ("الطهي بالبخار (Steaming)", "Steaming", ["تبخير"]),
            ("القلي العميق (Deep Frying)", "Deep Frying", ["قلي"]),
            ("التقليب السريع الصيني (Stir-Frying)", "Stir-Frying", ["ووك"]),
            ("الطهي البطيء (Slow Cooking)", "Slow Cooking", ["طهي بطيء"]),
            ("التدخين (Smoking)", "Smoking", ["تدخين الطعام"]),
            ("التخمير (Fermentation)", "Fermentation", ["تخمير"]),
            ("الخبز في الفرن (Baking)", "Baking", ["خبز"]),
            ("التحمير في المقلاة (Sauteing)", "Sauteing", ["تشويح"]),
            ("الطهي تحت التفريغ (Sous-vide)", "Sous-vide", ["سوفيد"]),
            ("التجفيف والتمليح", "Curing", ["تمليح"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # GLOBAL AUTOMOTIVE (Europe, Asia, Africa, Americas, Oceania)
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-car-brands-asia", "car-brands", "medium",
        "كم تقدر تذكر شركات سيارات صينية وكورية وهندية؟",
        [
            ("بي واي دي (BYD)", "BYD", ["BYD"]),
            ("جيلي (Geely)", "Geely", ["جيلي"]),
            ("شيري (Chery)", "Chery", ["شيري"]),
            ("شانجان (Changan)", "Changan", ["شانجان"]),
            ("جريت وول / هافال", "Great Wall Motors", ["Haval", "هافال"]),
            ("نيو (NIO)", "NIO", ["NIO"]),
            ("إكس بينج (XPeng)", "XPeng", ["XPeng"]),
            ("هيونداي (Hyundai)", "Hyundai", ["هونداي"]),
            ("كيا (Kia)", "Kia", ["Kia"]),
            ("جينيسيس (Genesis)", "Genesis", ["جينيسيس"]),
            ("سانغ يونغ / KGM", "KG Mobility", ["SsangYong", "سانغ يونغ"]),
            ("تاتا موتورز (الهند)", "Tata Motors", ["تاتا"]),
            ("ماهيندرا (الهند)", "Mahindra", ["ماهيندرا"]),
            ("ماروتي سوزوكي", "Maruti Suzuki", ["ماروتي"]),
            ("بروتون (ماليزيا)", "Proton", ["بروتون"]),
            ("فين فاست (فيتنام)", "VinFast", ["VinFast"]),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-car-brands-africa-mena-latam", "car-brands", "hard",
        "كم تقدر تذكر شركات ومصنّعي سيارات من إفريقيا والعالم العربي وتركيا وأمريكا اللاتينية وأستراليا؟",
        [
            ("واليسكار (تونس)", "Wallyscar", ["Wallyscar", "واليس"]),
            ("إينوسون (نيجيريا)", "Innoson Vehicle Manufacturing", ["Innoson", "IVM"]),
            ("كانتانكا (غانا)", "Kantanka Automobile", ["Kantanka"]),
            ("لاراقي (المغرب)", "Laraki", ["Laraki"]),
            ("النصر للسيارات (مصر)", "El Nasr Automotive", ["نصر"]),
            ("كييرا موتورز (أوغندا)", "Kiira Motors", ["Kiira"]),
            ("بيركين كارز (جنوب إفريقيا)", "Birkin Cars", ["Birkin"]),
            ("توغ (تركيا)", "Togg", ["TOGG"]),
            ("ترولر (البرازيل)", "Troller", ["Troller"]),
            ("غورغيل (البرازيل)", "Gurgel", ["Gurgel"]),
            ("ماستريتا (المكسيك)", "Mastretta", ["Mastretta"]),
            ("هولدن (أستراليا)", "Holden", ["Holden"]),
            ("برابهام أوتوموتيف (أستراليا)", "Brabham Automotive", ["Brabham"]),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-car-models-france", "car-models", "easy",
        "كم تقدر تذكر طرازات سيارات فرنسية شهيرة من بيجو ورينو وسيتروين؟",
        [
            ("بيجو 206", "Peugeot 206", ["206"]),
            ("بيجو 208", "Peugeot 208", ["208"]),
            ("بيجو 308", "Peugeot 308", ["308"]),
            ("بيجو 3008", "Peugeot 3008", ["3008"]),
            ("بيجو 404", "Peugeot 404", ["404"]),
            ("بيجو 504", "Peugeot 504", ["504"]),
            ("بيجو 508", "Peugeot 508", ["508"]),
            ("رينو كليو", "Renault Clio", ["كليو"]),
            ("رينو ميغان", "Renault Megane", ["ميغان"]),
            ("رينو كابتور", "Renault Captur", ["كابتور"]),
            ("رينو سيمبول", "Renault Symbol", ["سيمبول"]),
            ("رينو داستر", "Dacia Duster", ["داستر"]),
            ("سيتروين C3", "Citroen C3", ["C3"]),
            ("سيتروين C4", "Citroen C4", ["C4"]),
            ("سيتروين برلينغو", "Citroen Berlingo", ["برلينغو"]),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-car-models-china-india", "car-models", "medium",
        "كم تقدر تذكر طرازات سيارات آسيوية حديثة من BYD وشيري وMG وتاتا وماهيندرا وسوزوكي؟",
        [
            ("بي واي دي دولفين", "BYD Dolphin", ["Dolphin"]),
            ("بي واي دي سيل", "BYD Seal", ["Seal"]),
            ("بي واي دي أتو 3", "BYD Atto 3", ["Atto 3"]),
            ("شيري تيجو 7", "Chery Tiggo 7", ["Tiggo 7"]),
            ("شيري تيجو 8", "Chery Tiggo 8", ["Tiggo 8"]),
            ("إم جي ZS", "MG ZS", ["MG ZS"]),
            ("إم جي 4", "MG4", ["MG4"]),
            ("هافال H6", "Haval H6", ["H6"]),
            ("جيلي كولراي", "Geely Coolray", ["Coolray"]),
            ("تاتا نيكسون", "Tata Nexon", ["Nexon"]),
            ("تاتا نانو", "Tata Nano", ["Nano"]),
            ("ماهيندرا سكوربيو", "Mahindra Scorpio", ["Scorpio"]),
            ("ماهيندرا ثار", "Mahindra Thar", ["Thar"]),
            ("سوزوكي سويفت", "Suzuki Swift", ["سويفت"]),
            ("سوزوكي جيمني", "Suzuki Jimny", ["جيمني"]),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-motorsports-world", "motorsports", "medium",
        "كم تقدر تذكر سباقات وراليات وحلبات محركات شهيرة خارج أوروبا (في إفريقيا وآسيا والأمريكتين وأوقيانوسيا)؟",
        [
            ("رالي سفاري كينيا", "Safari Rally Kenya", ["رالي كينيا"]),
            ("رالي المغرب", "Rallye du Maroc", ["رالي المغرب"]),
            ("رالي داكار (أمريكا الجنوبية والسعودية سابقاً وحالياً)", "Dakar Rally", ["داكار"]),
            ("سباق سوزوكا 8 ساعات (اليابان)", "Suzuka 8 Hours", ["حلبة سوزوكا"]),
            ("حلبة إنترلاغوس (البرازيل)", "Interlagos", ["ساو باولو"]),
            ("حلبة باثورست 1000 (أستراليا)", "Bathurst 1000", ["Mount Panorama"]),
            ("حلبة ملبورن ألبرت بارك (أستراليا)", "Albert Park Circuit", ["ألبرت بارك"]),
            ("حلبة لوسيل الدولية (قطر)", "Lusail International Circuit", ["حلبة لوسيل"]),
            ("حلبة البحرين الدولية", "Bahrain International Circuit", ["الصخير"]),
            ("حلبة مرسى ياس (الإمارات)", "Yas Marina Circuit", ["ياس مارينا"]),
            ("سباق إنديانابوليس 500 (الولايات المتحدة)", "Indianapolis 500", ["Indy 500"]),
            ("حلبة جيل فيلنوف (كندا)", "Circuit Gilles Villeneuve", ["مونتريال"]),
            ("حلبة هيرمانوس رودريغيز (المكسيك)", "Autodromo Hermanos Rodriguez", ["المكسيك"]),
            ("حلبة كيالامي (جنوب إفريقيا)", "Kyalami", ["كيالامي"]),
        ],
        ["F1_JOLPICA", "WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # GLOBAL CULTURES, TRADITIONS, MYTHOLOGY, TECH, FLAGS, CURRENCIES
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-traditions-world", "world-traditions", "easy",
        "كم تقدر تذكر مهرجانات واحتفالات ثقافية وتقليدية كبرى حول العالم؟",
        [
            ("كرنفال ريو دي جانيرو (البرازيل)", "Rio Carnival", ["كرنفال ريو"]),
            ("ديوالي مهرجان الأنوار (الهند)", "Diwali", ["ديوالي"]),
            ("مهرجان سونغكران المائي (تايلاند)", "Songkran", ["سونغكران"]),
            ("رأس السنة الصينية القمرية", "Chinese New Year", ["السنة الصينية"]),
            ("موسم أزهار الكرز هانامي (اليابان)", "Hanami", ["هانامي"]),
            ("مهرجان تيمكات (إثيوبيا)", "Timkat", ["تيمكات"]),
            ("مهرجان دوربار (نيجيريا)", "Durbar Festival", ["دوربار"]),
            ("يوم الموتى ديا دي لوس مويرتوس (المكسيك)", "Day of the Dead", ["يوم الموتى"]),
            ("إنتي رايمي مهرجان الشمس (بيرو)", "Inti Raymi", ["إنتي رايمي"]),
            ("مهرجان قرطاج الدولي (تونس)", "Carthage International Festival", ["مهرجان قرطاج"]),
            ("أكتوبرفست (ألمانيا)", "Oktoberfest", ["اكتوبرفست"]),
            ("كرنفال البندقية (إيطاليا)", "Carnival of Venice", ["كرنفال فينيسيا"]),
            ("مهرجان غناوة وموسيقى العالم (المغرب)", "Gnaoua Festival", ["مهرجان الصويرة"]),
            ("عيد النوروز", "Nowruz", ["نوروز"]),
            ("مهرجان ماتاريكي (نيوزيلندا)", "Matariki", ["ماتاريكي"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-mythology-asia-latam-africa", "mythology", "medium",
        "كم تقدر تذكر شخصيات وكائنات أسطورية من تقاليد آسيا وإفريقيا وأمريكا اللاتينية وأوقيانوسيا؟",
        [
            ("كيتزالكواتل (الأزتيك والمكسيك)", "Quetzalcoatl", ["الثعبان ذو الريش"]),
            ("أنانسي العنكبوت الحكيم (غرب إفريقيا)", "Anansi", ["أنانسي"]),
            ("شانغو إله الرعد (اليوروبا / نيجيريا)", "Shango", ["شانغو"]),
            ("ماوي البطل الأسطوري (بولينيزيا ونيوزيلندا)", "Maui", ["ماوي"]),
            ("أماتيراسـو إلهة الشمس (اليابان)", "Amaterasu", ["أماتيراسو"]),
            ("سوسانو إله العواصف (اليابان)", "Susanoo", ["سوسانو"]),
            ("سون ووكونغ الملك القرد (الصين)", "Sun Wukong", ["الملك القرد"]),
            ("إندرا (الأساطير الهندية)", "Indra", ["إندرا"]),
            ("غارودا الطائر الأسطوري (جنوب وجنوب شرق آسيا)", "Garuda", ["غارودا"]),
            ("إل دورادو المدينة الذهبية الأسطورية (أمريكا الجنوبية)", "El Dorado", ["إلدورادو"]),
            ("بانيب (أساطير أستراليا الأصلية)", "Bunyip", ["بانيب"]),
            ("كوكولكان (المايا)", "Kukulkan", ["كوكولكان"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-tech-world", "internet-social-media", "easy",
        "كم تقدر تذكر منصات رقمية وتطبيقات تقنية ومالية كبرى من قارات العالم (إفريقيا وآسيا وأمريكا اللاتينية وأوروبا وأمريكا الشمالية)؟",
        [
            ("إم بيسا للدفع المحمول (كينيا وإفريقيا)", "M-Pesa", ["M-Pesa"]),
            ("وي شات (الصين)", "WeChat", ["WeChat"]),
            ("علي باي (الصين)", "Alipay", ["Alipay"]),
            ("تيك توك (الصين)", "TikTok", ["TikTok"]),
            ("لاين (اليابان)", "LINE", ["LINE"]),
            ("كاكاو توك (كوريا الجنوبية)", "KakaoTalk", ["KakaoTalk"]),
            ("غراب (سنغافورة وجنوب شرق آسيا)", "Grab", ["Grab"]),
            ("غوجيك (إندونيسيا)", "Gojek", ["Gojek"]),
            ("ميركادو ليبري (الأرجنتين وأمريكا اللاتينية)", "Mercado Libre", ["Mercado Libre"]),
            ("نو بانك (البرازيل)", "Nubank", ["Nubank"]),
            ("شوبيفاي (كندا)", "Shopify", ["Shopify"]),
            ("سبوتيفاي (السويد)", "Spotify", ["Spotify"]),
            ("تلغرام", "Telegram", ["Telegram"]),
            ("كريم (الإمارات والشرق الأوسط)", "Careem", ["Careem"]),
            ("فليبكارت (الهند)", "Flipkart", ["Flipkart"]),
            ("جوميا (إفريقيا)", "Jumia", ["Jumia"]),
            ("أتلاسيان (أستراليا)", "Atlassian", ["Atlassian"]),
            ("كانفا (أستراليا)", "Canva", ["Canva"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-currencies-africa", "currencies", "medium",
        "كم تقدر تذكر عملات رسمية لدول قارة إفريقيا؟",
        [
            ("النايرا النيجيرية", "Nigerian Naira", ["نايرا", "NGN"]),
            ("الراند الجنوب إفريقي", "South African Rand", ["راند", "ZAR"]),
            ("الشلن الكيني", "Kenyan Shilling", ["شلن كيني", "KES"]),
            ("البير الإثيوبي", "Ethiopian Birr", ["بير", "ETB"]),
            ("السيدي الغاني", "Ghanaian Cedi", ["سيدي", "GHS"]),
            ("الفرنك الإفريقي (CFA)", "CFA Franc", ["فرنك سيفا", "XOF", "XAF"]),
            ("الكواشا الزامبية", "Zambian Kwacha", ["كواشا", "ZMW"]),
            ("الأرياري المدغشقري", "Malagasy Ariary", ["أرياري", "MGA"]),
            ("الشلن التنزاني", "Tanzanian Shilling", ["شلن تنزاني", "TZS"]),
            ("الشلن الأوغندي", "Ugandan Shilling", ["شلن أوغندي", "UGX"]),
            ("البولا البوتسوانية", "Botswana Pula", ["بولا", "BWP"]),
            ("الكوانزا الأنغولية", "Angolan Kwanza", ["كوانزا", "AOA"]),
            ("المتيكال الموزمبيقي", "Mozambican Metical", ["متيكال", "MZN"]),
            ("الدينار التونسي", "Tunisian Dinar", ["دينار تونسي", "TND"]),
            ("الدرهم المغربي", "Moroccan Dirham", ["درهم مغربي", "MAD"]),
            ("الجنيه المصري", "Egyptian Pound", ["جنيه مصري", "EGP"]),
        ],
        ["REST_COUNTRIES"],
    ))

    items.append(_pack(
        "glob-currencies-asia-latam", "currencies", "medium",
        "كم تقدر تذكر عملات رسمية لدول آسيا وأمريكا الجنوبية وأوقيانوسيا؟",
        [
            ("الين الياباني", "Japanese Yen", ["ين", "JPY"]),
            ("اليوان الصيني", "Chinese Yuan", ["رنمينبي", "CNY"]),
            ("الروبية الهندية", "Indian Rupee", ["روبية", "INR"]),
            ("الوون الكوري الجنوبي", "South Korean Won", ["وون", "KRW"]),
            ("الروبية الإندونيسية", "Indonesian Rupiah", ["روبية إندونيسية", "IDR"]),
            ("البات التايلاندي", "Thai Baht", ["بات", "THB"]),
            ("الرينغيت الماليزي", "Malaysian Ringgit", ["رينغيت", "MYR"]),
            ("الريال البرازيلي", "Brazilian Real", ["ريال برازيلي", "BRL"]),
            ("البيزو الأرجنتيني", "Argentine Peso", ["بيزو أرجنتيني", "ARS"]),
            ("السول البيروفي", "Peruvian Sol", ["سول", "PEN"]),
            ("البيزو الكولومبي", "Colombian Peso", ["بيزو كولومبي", "COP"]),
            ("البيزو التشيلي", "Chilean Peso", ["بيزو تشيلي", "CLP"]),
            ("الدولار الأسترالي", "Australian Dollar", ["AUD"]),
            ("الدولار النيوزيلندي", "New Zealand Dollar", ["NZD"]),
            ("الليرة التركية", "Turkish Lira", ["TRY"]),
        ],
        ["REST_COUNTRIES"],
    ))

    items.append(_pack(
        "glob-animals-world-regions", "animals-of-the-world", "easy",
        "كم تقدر تذكر حيوانات برية مميزة في إفريقيا وآسيا وأمريكا الجنوبية وأوقيانوسيا؟",
        [
            ("الفيل الإفريقي", "African Elephant", ["الفيل"]),
            ("الأسد الإفريقي", "Lion", ["الأسد"]),
            ("الزرافة", "Giraffe", ["زرافة"]),
            ("وحيد القرن", "Rhinoceros", ["كركدن"]),
            ("فرس النهر", "Hippopotamus", ["سيد قشطة"]),
            ("الباندا العملاقة (الصين)", "Giant Panda", ["الباندا"]),
            ("النمر البنغالي (الهند)", "Bengal Tiger", ["النمر"]),
            ("إنسان الغاب (إندونيسيا وماليزيا)", "Orangutan", ["أورانغوتان"]),
            ("الكنغر (أستراليا)", "Kangaroo", ["كنغر"]),
            ("الكوالا (أستراليا)", "Koala", ["كوالا"]),
            ("طائر الكيوي (نيوزيلندا)", "Kiwi", ["كيوي"]),
            ("اليغور / الجاغوار (أمريكا الجنوبية)", "Jaguar", ["جاغوار"]),
            ("اللاما (الأنديز)", "Llama", ["لاما"]),
            ("الكابيبارا (أمريكا الجنوبية)", "Capybara", ["كابيبارا"]),
            ("الكسلان (أمريكا الجنوبية والوسطى)", "Sloth", ["كسلان"]),
            ("البيسون الأمريكي والكندي", "American Bison", ["بيسون"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sports-world-events", "sports", "medium",
        "كم تقدر تذكر بطولات وأحداثاً رياضية إقليمية وقارية حول العالم؟",
        [
            ("كأس الأمم الإفريقية (AFCON)", "Africa Cup of Nations", ["كان", "AFCON"]),
            ("كوبا أمريكا (أمريكا الجنوبية)", "Copa America", ["Copa America"]),
            ("كأس آسيا", "AFC Asian Cup", ["كأس أمم آسيا"]),
            ("بطولة أمم أوروبا (اليورو)", "UEFA European Championship", ["اليورو"]),
            ("كأس الكونكاكاف الذهبية (أمريكا الشمالية)", "CONCACAF Gold Cup", ["Gold Cup"]),
            ("كأس أوقيانوسيا للأمم", "OFC Nations Cup", ["أوقيانوسيا"]),
            ("الألعاب الإفريقية", "African Games", ["All-Africa Games"]),
            ("الألعاب الآسيوية", "Asian Games", ["الآسياد"]),
            ("دورة الألعاب الأمريكية (بان أم)", "Pan American Games", ["Pan Am Games"]),
            ("ألعاب الكومنولث", "Commonwealth Games", ["الكومنولث"]),
            ("ألعاب البحر الأبيض المتوسط", "Mediterranean Games", ["الألعاب المتوسطية"]),
            ("بطولة الرجبي العالمية", "Rugby World Cup", ["كأس العالم للرجبي"]),
            ("كأس العالم للكريكيت", "Cricket World Cup", ["الكريكيت"]),
            ("طواف فرنسا للدراجات", "Tour de France", ["تور دو فرانس"]),
        ],
        ["FIFA_UEFA", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arab-tunisia-spread", "general-knowledge", "medium",
        "كم تقدر تذكر معالم وإنجازات ومواقع ثقافية بارزة في شمال إفريقيا والعالم العربي؟",
        [
            ("الأهرامات وأبو الهول (مصر)", "Pyramids of Giza", ["أهرامات الجيزة"]),
            ("مكتبة الإسكندرية (مصر)", "Bibliotheca Alexandrina", ["مكتبة الإسكندرية"]),
            ("مدينة البتراء (الأردن)", "Petra", ["البتراء"]),
            ("قرطاج والجم والقيروان (تونس)", "Carthage", ["قرطاج", "الجم"]),
            ("فاس ومراكش العتيقتان (المغرب)", "Fez and Marrakech", ["فاس", "مراكش"]),
            ("قصبة الجزائر وتيمقاد (الجزائر)", "Casbah of Algiers", ["القصبة", "تيمقاد"]),
            ("تدمر ودمشق القديمة (سوريا)", "Palmyra", ["تدمر"]),
            ("بابل وأور (العراق)", "Babylon", ["بابل"]),
            ("العلا ومدائن صالح (السعودية)", "AlUla Hegra", ["العلا", "الحجر"]),
            ("بعلبك وجبيل (لبنان)", "Baalbek", ["بعلبك"]),
            ("الأهرامات النوبية في البجراوية (السودان)", "Meroe Pyramids", ["مروي"]),
            ("شَنقيط التاريخية (موريتانيا)", "Chinguetti", ["شنقيط"]),
        ],
        ["UNESCO", "TUNISIA_INS"],
    ))

    # ------------------------------------------------------------------
    # GLOBAL LANGUAGES, LANDMARKS, FASHION, FLAGS, SPACE, ANATOMY
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-lang-africa", "languages-words", "medium",
        "كم تقدر تذكر لغات محلية أو رسمية كبرى متحدثة في قارة إفريقيا؟",
        [
            ("السواحلية", "Swahili", ["Swahili"]),
            ("اليوروبا", "Yoruba", ["Yoruba"]),
            ("الهوسا", "Hausa", ["Hausa"]),
            ("الأمهرية", "Amharic", ["Amharic"]),
            ("الأورومو", "Oromo", ["Oromo"]),
            ("الزولو", "Zulu", ["Zulu"]),
            ("الإيغبو", "Igbo", ["Igbo"]),
            ("الولوف", "Wolof", ["Wolof"]),
            ("الشونا", "Shona", ["Shona"]),
            ("التغرينية", "Tigrinya", ["Tigrinya"]),
            ("الأمازيغية", "Berber / Amazigh", ["Tamazight"]),
            ("الملغاشية", "Malagasy", ["Malagasy"]),
            ("اللينغالا", "Lingala", ["Lingala"]),
            ("الصومالية", "Somali", ["Somali"]),
            ("الأكان (توي)", "Akan", ["Twi"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-lang-asia-americas", "languages-words", "medium",
        "كم تقدر تذكر لغات كبرى في آسيا وأمريكا اللاتينية وأوقيانوسيا؟",
        [
            ("الماندرين الصينية", "Mandarin Chinese", ["الصينية"]),
            ("الهندية", "Hindi", ["Hindi"]),
            ("البنغالية", "Bengali", ["Bengali"]),
            ("اليابانية", "Japanese", ["Japanese"]),
            ("الكورية", "Korean", ["Korean"]),
            ("الأردية", "Urdu", ["Urdu"]),
            ("الإندونيسية والملايوية", "Indonesian", ["Malay"]),
            ("الفيتنامية", "Vietnamese", ["Vietnamese"]),
            ("التايلاندية", "Thai", ["Thai"]),
            ("التاغالوغية (الفلبينية)", "Tagalog", ["Filipino"]),
            ("الكيتشوا (الأنديز / بيرو)", "Quechua", ["Quechua"]),
            ("الغوارانية (باراغواي)", "Guarani", ["Guarani"]),
            ("الناهواتل (المكسيك)", "Nahuatl", ["Nahuatl"]),
            ("الماورية (نيوزيلندا)", "Maori", ["Maori"]),
            ("الفارسية", "Persian", ["Persian"]),
            ("التركية", "Turkish", ["Turkish"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-latam-oceania", "famous-landmarks", "easy",
        "كم تقدر تذكر معالم طبيعية وتاريخية شهيرة في إفريقيا وأمريكا الجنوبية وأوقيانوسيا؟",
        [
            ("شلالات فيكتوريا (زامبيا وزيمبابوي)", "Victoria Falls", ["شلالات فيكتوريا"]),
            ("جبل كليمنجارو (تنزانيا)", "Mount Kilimanjaro", ["كليمنجارو"]),
            ("سيرينغيتي (تنزانيا)", "Serengeti", ["سيرينغيتي"]),
            ("جبل الطاولة (جنوب إفريقيا)", "Table Mountain", ["تيبل ماونتن"]),
            ("تمبكتو (مالي)", "Timbuktu", ["تمبكتو"]),
            ("كنائس لاليبيلا الصخرية (إثيوبيا)", "Lalibela", ["لاليبيلا"]),
            ("ماتشو بيتشو (بيرو)", "Machu Picchu", ["ماتشو بيتشو"]),
            ("تمثال المسيح الفادي (ريو دي جانيرو، البرازيل)", "Christ the Redeemer", ["المسيح الفادي"]),
            ("شلالات إجوازو (الأرجنتين والبرازيل)", "Iguazu Falls", ["شلالات إجوازو"]),
            ("غابات الأمازون المطيرة", "Amazon Rainforest", ["الأمازون"]),
            ("جزر غالاباغوس (الإكوادور)", "Galapagos Islands", ["غالاباغوس"]),
            ("جزيرة الفصح / رابا نوي (تشيلي)", "Easter Island", ["رابا نوي"]),
            ("دار أوبرا سيدني (أستراليا)", "Sydney Opera House", ["أوبرا سيدني"]),
            ("أولورو / الصخرة الحمراء (أستراليا)", "Uluru", ["أولورو"]),
            ("الحاجز المرجاني العظيم (أستراليا)", "Great Barrier Reef", ["الحاجز المرجاني"]),
            ("ميلفورد ساوند (نيوزيلندا)", "Milford Sound", ["ميلفورد ساوند"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-fashion-world", "fashion", "medium",
        "كم تقدر تذكر أزياء وملابس تقليدية مشهورة من ثقافات قارات العالم؟",
        [
            ("الكيمونو الياباني", "Kimono", ["كيمونو"]),
            ("الساري الهندي", "Sari", ["ساري"]),
            ("الهانبوك الكوري", "Hanbok", ["هانبوك"]),
            ("الآو داي الفيتنامي (Ao Dai)", "Ao Dai", ["آو داي"]),
            ("الباتيك الإندونيسي والماليزي", "Batik", ["باتيك"]),
            ("قماش الكينتي الغاني (Kente)", "Kente cloth", ["كينتي"]),
            ("الداشيكي والبوبو في غرب إفريقيا", "Dashiki", ["داشيكي", "بوبو"]),
            ("الشوكا / الكانغا في شرق إفريقيا", "Kanga", ["كانغا"]),
            ("القفطان المغربي", "Moroccan Caftan", ["قفطان"]),
            ("الجبة والشاشية التونسية", "Jebba and Chechia", ["جبة تونسية", "شاشية"]),
            ("الجلابية والملاءة", "Jalabiya", ["جلابية"]),
            ("الثوب والشماغ الخليجي", "Thobe", ["ثوب", "شماغ"]),
            ("البونشو (أمريكا الجنوبية)", "Poncho", ["بونشو"]),
            ("السومبريرو والتشارو (المكسيك)", "Sombrero", ["سومبريرو"]),
            ("الكيلت الاسكتلندي", "Kilt", ["كيلت"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-flags-regions", "flags", "medium",
        "كم تقدر تذكر دولاً تشتهر أعلامها بألوان الوحدة الإفريقية (الأحمر والأصفر والأخضر)؟",
        [
            ("غانا", "Ghana"), ("إثيوبيا", "Ethiopia"), ("السنغال", "Senegal"), ("مالي", "Mali"),
            ("الكاميرون", "Cameroon"), ("غينيا", "Guinea"), ("بنين", "Benin"), ("توغو", "Togo"),
            ("جمهورية الكونغو", "Republic of the Congo"), ("بوركينا فاسو", "Burkina Faso"),
            ("ساو تومي وبرينسيبي", "Sao Tome and Principe"), ("زيمبابوي", "Zimbabwe"),
            ("موزمبيق", "Mozambique"), ("جنوب إفريقيا", "South Africa"), ("أنغولا", "Angola"),
        ],
        ["REST_COUNTRIES", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-flags-arab-pan", "flags", "medium",
        "كم تقدر تذكر دولاً تضم أعلامها ألوان الوحدة العربية (الأبيض والأسود والأخضر والأحمر)؟",
        [
            ("مصر", "Egypt"), ("العراق", "Iraq"), ("سوريا", "Syria"), ("الأردن", "Jordan"),
            ("فلسطين", "Palestine"), ("الكويت", "Kuwait"), ("الإمارات", "United Arab Emirates"),
            ("السودان", "Sudan"), ("ليبيا", "Libya"), ("اليمن", "Yemen"),
            ("الصحراء الغربية", "Western Sahara"), ("جزر القمر", "Comoros"),
        ],
        ["REST_COUNTRIES", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-flags-animals-emblems", "flags", "hard",
        "كم تقدر تذكر دولاً يظهر على علمها طائر أو حيوان أو شجرة أو سلاح؟",
        [
            ("المكسيك (نسر وثعبان)", "Mexico", ["المكسيك"]),
            ("لبنان (شجرة الأرز)", "Lebanon", ["لبنان"]),
            ("كندا (ورقة القيقب)", "Canada", ["كندا"]),
            ("إسبانيا (شعار الأعمدة)", "Spain", ["إسبانيا"]),
            ("السعودية (السيف)", "Saudi Arabia", ["السعودية"]),
            ("مصر (نسر صلاح الدين)", "Egypt", ["مصر"]),
            ("الإكوادور (الكندور)", "Ecuador", ["الإكوادور"]),
            ("بيرو (الفيكونيا وشجرة الكينا)", "Peru", ["بيرو"]),
            ("ألبانيا (النسر ذو الرأسين)", "Albania", ["ألبانيا"]),
            ("صربيا (النسر)", "Serbia", ["صربيا"]),
            ("بابوا غينيا الجديدة (طائر الجنة)", "Papua New Guinea", ["بابوا غينيا الجديدة"]),
            ("أوغندا (طائر الكركي المتوج)", "Uganda", ["أوغندا"]),
            ("زيمبابوي (طائر زيمبابوي)", "Zimbabwe", ["زيمبابوي"]),
            ("زامبيا (النسر الإفريقي)", "Zambia", ["زامبيا"]),
            ("سريلانكا (الأسد والسيف)", "Sri Lanka", ["سريلانكا"]),
            ("كينيا (الدرع والرماح)", "Kenya", ["كينيا"]),
            ("موزمبيق", "Mozambique", ["موزمبيق"]),
            ("أنغولا", "Angola", ["أنغولا"]),
        ],
        ["REST_COUNTRIES", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-space-agencies-world", "space-astronomy", "medium",
        "كم تقدر تذكر وكالات فضاء وطنية ودولية حول العالم؟",
        [
            ("ناسا (الولايات المتحدة)", "NASA", ["NASA"]),
            ("وكالة الفضاء الأوروبية (ESA)", "ESA", ["ESA"]),
            ("إدارة الفضاء الوطنية الصينية (CNSA)", "CNSA", ["CNSA"]),
            ("منظمة أبحاث الفضاء الهندية (ISRO)", "ISRO", ["ISRO"]),
            ("وكالة استكشاف الفضاء اليابانية (JAXA)", "JAXA", ["JAXA"]),
            ("روسكوزموس (روسيا)", "Roscosmos", ["Roscosmos"]),
            ("وكالة الإمارات للفضاء", "UAE Space Agency", ["مركز محمد بن راشد للفضاء"]),
            ("الهيئة السعودية للفضاء", "Saudi Space Agency", ["SSA"]),
            ("وكالة الفضاء الكندية (CSA)", "CSA", ["CSA"]),
            ("وكالة الفضاء الكورية (KASA)", "KASA", ["KARI"]),
            ("وكالة الفضاء البرازيلية (AEB)", "AEB", ["AEB"]),
            ("وكالة الفضاء الإيطالية (ASI)", "ASI", ["ASI"]),
            ("المركز الوطني للدراسات الفضائية (CNES - فرنسا)", "CNES", ["CNES"]),
            ("وكالة الفضاء الإفريقية (AfSA)", "African Space Agency", ["AfSA", "SANSA"]),
        ],
        ["NASA_IAU", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-human-body-systems", "human-body", "easy",
        "كم تقدر تذكر أجهزة حيوية رئيسية في جسم الإنسان؟",
        [
            ("الجهاز العصبي", "Nervous System"), ("الجهاز الدوري (القلب والأوعية)", "Circulatory System"),
            ("الجهاز التنفسي", "Respiratory System"), ("الجهاز الهضمي", "Digestive System"),
            ("الجهاز العضلي", "Muscular System"), ("الجهاز الهيكلي (العظمي)", "Skeletal System"),
            ("جهاز المناعة", "Immune System"), ("جهاز الغدد الصماء", "Endocrine System"),
            ("الجهاز البولي", "Urinary System"), ("الجهاز اللمفاوي", "Lymphatic System"),
            ("الجهاز التناسلي", "Reproductive System"), ("الجهاز اللحافي (الجلد والشعر)", "Integumentary System"),
        ],
        ["WHO_ANATOMY"],
    ))

    items.append(_pack(
        "glob-human-body-glands-blood", "human-body", "hard",
        "كم تقدر تذكر غدداً وهرمونات أساسية في جسم الإنسان؟",
        [
            ("الغدة النخامية", "Pituitary Gland"), ("الغدة الدرقية", "Thyroid Gland"),
            ("الغدة الكظرية", "Adrenal Gland"), ("البنكرياس", "Pancreas"),
            ("الغدة الصنوبرية", "Pineal Gland"), ("الغدة الزعترية", "Thymus"),
            ("الأنسولين", "Insulin"), ("الأدرينالين", "Adrenaline"),
            ("الكورتيزول", "Cortisol"), ("الميلاتونين", "Melatonin"),
            ("الدوبامين", "Dopamine"), ("السيروتونين", "Serotonin"),
            ("هرمون النمو", "Growth Hormone"), ("الأوكسيتوسين", "Oxytocin"),
        ],
        ["WHO_ANATOMY"],
    ))

    items.append(_pack(
        "glob-human-body-muscles-sense", "human-body", "medium",
        "كم تقدر تذكر عضلات وأجزاء من العين والأذن في جسم الإنسان؟",
        [
            ("العضلة ذات الرأسين (البايسبس)", "Biceps"), ("العضلة ثلاثية الرؤوس (الترايسبس)", "Triceps"),
            ("عضلة القلب", "Cardiac Muscle"), ("الحجاب الحاجز", "Diaphragm"),
            ("عضلة الساق (التوأمية)", "Gastrocnemius"), ("العضلة الرباعية للفخذ", "Quadriceps"),
            ("القرنية", "Cornea"), ("الشبكية", "Retina"), ("القزحية", "Iris"),
            ("بؤبؤ العين", "Pupil"), ("طبلة الأذن", "Eardrum"), ("القوقعة", "Cochlea"),
            ("العصب البصري", "Optic Nerve"), ("اللسان", "Tongue"),
        ],
        ["WHO_ANATOMY"],
    ))

    # ------------------------------------------------------------------
    # GLOBAL SCIENCE, INVENTIONS, MATHEMATICS, TECH (CROSS-CONTINENT)
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-sci-world-scientists", "science", "medium",
        "كم تقدر تذكر علماء وباحثين بارزين من آسيا وإفريقيا والعالم العربي وأمريكا اللاتينية؟",
        [
            ("ابن الهيثم (البصريات)", "Ibn al-Haytham", ["الحسن بن الهيثم"]),
            ("ابن سينا (الطب)", "Avicenna", ["ابن سينا"]),
            ("أحمد زويل (مصر - نوبل كيمياء)", "Ahmed Zewail", ["زويل"]),
            ("محمد عبد السلام (باكستان - نوبل فيزياء)", "Abdus Salam", ["عبد السلام"]),
            ("تشاندراسيخارا رامان (الهند - نوبل فيزياء)", "C. V. Raman", ["رامان"]),
            ("هيديوكي يوكاوا (اليابان - نوبل فيزياء)", "Hideki Yukawa", ["يوكاوا"]),
            ("تو يو يو (الصين - نوبل طب)", "Tu Youyou", ["تو يويو"]),
            ("وانغاري ماثاي (كينيا - نوبل)", "Wangari Maathai", ["وانغاري ماثاي"]),
            ("تيبي سيسوكو / ماكس تايلر (جنوب إفريقيا)", "Max Theiler", ["ماكس تايلر"]),
            ("برناردو هوساي (الأرجنتين - نوبل طب)", "Bernardo Houssay", ["هوساي"]),
            ("لويس فيديريكو لولوار (الأرجنتين - نوبل كيمياء)", "Luis Federico Leloir", ["لولوار"]),
            ("ماريو مولينا (المكسيك - نوبل كيمياء)", "Mario Molina", ["ماريو مولينا"]),
            ("حبيب بورقيبة الابن / المنجي باعي / ريم بن رمضان", "Zohra Ben Lakhdar", ["زهرة بن لخضر"]),
            ("تشين شيونغ وو (الصين)", "Chien-Shiung Wu", ["وو"]),
        ],
        ["NOBEL_API", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-inventions-asia-arab-world", "inventions", "medium",
        "كم تقدر تذكر اختراعات وإسهامات علمية تاريخية من الصين والهند والعالم العربي وإفريقيا؟",
        [
            ("الورق (الصين)", "Paper", ["صناعة الورق"]),
            ("الطباعة بالحروف المتحركة (الصين وكوريا)", "Movable type printing", ["الطباعة"]),
            ("البوصلة المغناطيسية (الصين)", "Compass", ["البوصلة"]),
            ("البارود (الصين)", "Gunpowder", ["البارود"]),
            ("نظام الأرقام الهندي العربي والصفر", "Hindu-Arabic numeral system", ["الصفر", "الأرقام"]),
            ("الجبر (الخوارزمي)", "Algebra", ["الجبر"]),
            ("الكاميرا القمرا / الغرفة المظلمة (ابن الهيثم)", "Camera obscura", ["القمرة"]),
            ("الإسطرلاب المطور", "Astrolabe", ["الاسطرلاب"]),
            ("القهوة العربية وطرق تحميصها (إثيوبيا واليمن)", "Coffee brewing", ["القهوة"]),
            ("الخيوط الجراحية من أمعاء القطط (الزهراوي)", "Catgut sutures", ["أدوات الجراحة"]),
            ("ساعة الفيل المائية (الجزري)", "Elephant clock", ["الجزري"]),
            ("صناعة الحديد والأفران القديمة في شرق وغرب إفريقيا", "African iron metallurgy", ["صهر الحديد"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-math-global-scholars", "mathematics", "medium",
        "كم تقدر تذكر علماء رياضيات بارزين من العالم العربي وآسيا وإفريقيا وأوروبا والأمريكتين؟",
        [
            ("محمد بن موسى الخوارزمي", "Al-Khwarizmi", ["الخوارزمي"]),
            ("عمر الخيام", "Omar Khayyam", ["الخيام"]),
            ("سرينيفاسا رامانوجان (الهند)", "Srinivasa Ramanujan", ["رامانوجان"]),
            ("براهماغوبتا (الهند)", "Brahmagupta", ["براهماغوبتا"]),
            ("أريابهاتا (الهند)", "Aryabhata", ["أريابهاتا"]),
            ("ليو هوي (الصين)", "Liu Hui", ["ليو هوي"]),
            ("إقليدس (الإسكندرية)", "Euclid", ["إقليدس"]),
            ("أرخميدس", "Archimedes", ["أرخميدس"]),
            ("ليونارد أويلر (سويسرا)", "Leonhard Euler", ["أويلر"]),
            ("كارل فريدريش غاوس (ألمانيا)", "Carl Friedrich Gauss", ["غاوس"]),
            ("مريم ميرزاخاني (إيران)", "Maryam Mirzakhani", ["ميرزاخاني"]),
            ("عباس بحري (تونس)", "Abbas Bahri", ["عباس بحري"]),
            ("ديفيد بلاكويل (الولايات المتحدة)", "David Blackwell", ["بلاكويل"]),
            ("أرتور أفيلا (البرازيل)", "Artur Avila", ["أرتور أفيلا"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-tech-companies-asia-europe-africa", "technology", "medium",
        "كم تقدر تذكر شركات تكنولوجيا كبرى خارج الولايات المتحدة (من آسيا وإفريقيا وأوروبا وأمريكا اللاتينية)؟",
        [
            ("سامسونج (كوريا الجنوبية)", "Samsung", ["Samsung"]),
            ("إل جي (كوريا الجنوبية)", "LG", ["LG"]),
            ("تي إس إم سي TSMC (تايوان)", "TSMC", ["TSMC"]),
            ("سوني (اليابان)", "Sony", ["Sony"]),
            ("هواوي (الصين)", "Huawei", ["Huawei"]),
            ("تينسنت (الصين)", "Tencent", ["Tencent"]),
            ("علي بابا (الصين)", "Alibaba", ["Alibaba"]),
            ("شاومي (الصين)", "Xiaomi", ["Xiaomi"]),
            ("لينوفو (الصين)", "Lenovo", ["Lenovo"]),
            ("إيه إس إم إل ASML (هولندا)", "ASML", ["ASML"]),
            ("ساب SAP (ألمانيا)", "SAP", ["SAP"]),
            ("سبوتيفاي (السويد)", "Spotify", ["Spotify"]),
            ("آرم Arm (المملكة المتحدة)", "Arm Holdings", ["ARM"]),
            ("تاتا للاستشارات TCS (الهند)", "Tata Consultancy Services", ["TCS"]),
            ("إنفوسيس (الهند)", "Infosys", ["Infosys"]),
            ("إم تي إن MTN (جنوب إفريقيا)", "MTN Group", ["MTN"]),
            ("سفاري كوم Safaricom (كينيا)", "Safaricom", ["Safaricom"]),
            ("إنستاديب InstaDeep (تونس)", "InstaDeep", ["InstaDeep"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-music-world-genres", "music", "easy",
        "كم تقدر تذكر أنواعاً موسيقية تقليدية وحديثة من إفريقيا وآسيا وأمريكا اللاتينية والعالم العربي وأوروبا؟",
        [
            ("الأفروبيتس (نيجيريا وغانا)", "Afrobeats", ["Afrobeats"]),
            ("الراي (الجزائر والمغرب العربي)", "Rai", ["موسيقى الراي"]),
            ("المالوف (تونس والمغرب العربي)", "Malouf", ["المالوف"]),
            ("الطرب العربي الكلاسيكي", "Arabic Tarab", ["الطرب"]),
            ("السامبا (البرازيل)", "Samba", ["السامبا"]),
            ("البوسا نوفا (البرازيل)", "Bossa Nova", ["Bossa Nova"]),
            ("التانغو (الأرجنتين وأوروغواي)", "Tango", ["التانغو"]),
            ("الريغيتون والسالسا (أمريكا اللاتينية والكاريبي)", "Salsa", ["السالسا", "الريغيتون"]),
            ("الريغي (جامايكا)", "Reggae", ["الريغي"]),
            ("الكيبوب K-Pop (كوريا الجنوبية)", "K-Pop", ["K-Pop"]),
            ("الجيبوب J-Pop والإنكا (اليابان)", "J-Pop", ["J-Pop"]),
            ("الفلامنكو (إسبانيا)", "Flamenco", ["الفلامنكو"]),
            ("الجاز والبلوز", "Jazz", ["الجاز", "البلوز"]),
            ("الموسيقى الكلاسيكية الهندية (الهندوستانية والكارناتيك)", "Indian Classical Music", ["الموسيقى الهندية"]),
            ("الجناوة (المغرب)", "Gnawa music", ["كناوة"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-basketball-fiba-world", "basketball", "medium",
        "كم تقدر تذكر منتخبات وطنية كبرى في كرة السلة حول العالم (من إفريقيا وآسيا وأوروبا والأمريكتين وأوقيانوسيا)؟",
        [
            ("منتخب تونس لكرة السلة (بطل إفريقيا)", "Tunisia men's national basketball team", ["تونس"]),
            ("منتخب نيجيريا لكرة السلة", "Nigeria national basketball team", ["نيجيريا"]),
            ("منتخب أنغولا لكرة السلة", "Angola national basketball team", ["أنغولا"]),
            ("منتخب السنغال لكرة السلة", "Senegal national basketball team", ["السنغال"]),
            ("منتخب مصر لكرة السلة", "Egypt national basketball team", ["مصر"]),
            ("منتخب أستراليا (Boomers)", "Australia national basketball team", ["أستراليا"]),
            ("منتخب نيوزيلندا (Tall Blacks)", "New Zealand national basketball team", ["نيوزيلندا"]),
            ("منتخب الأرجنتين لكرة السلة", "Argentina national basketball team", ["الأرجنتين"]),
            ("منتخب البرازيل لكرة السلة", "Brazil national basketball team", ["البرازيل"]),
            ("منتخب كندا لكرة السلة", "Canada national basketball team", ["كندا"]),
            ("منتخب إسبانيا لكرة السلة", "Spain national basketball team", ["إسبانيا"]),
            ("منتخب صربيا لكرة السلة", "Serbia national basketball team", ["صربيا"]),
            ("منتخب اليابان لكرة السلة", "Japan national basketball team", ["اليابان"]),
            ("منتخب الصين لكرة السلة", "China national basketball team", ["الصين"]),
            ("منتخب الولايات المتحدة لكرة السلة", "USA Basketball", ["الولايات المتحدة"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-tennis-global-stars", "tennis", "medium",
        "كم تقدر تذكر لاعبي ولاعبات تنس عالميين من إفريقيا وآسيا وأمريكا الجنوبية وأوروبا وأوقيانوسيا وأمريكا الشمالية؟",
        [
            ("أنس جابر (تونس)", "Ons Jabeur", ["Ons Jabeur"]),
            ("كيفن أندرسون (جنوب إفريقيا)", "Kevin Anderson", ["Kevin Anderson"]),
            ("ميار شريف (مصر)", "Mayar Sherif", ["Mayar Sherif"]),
            ("ناومي أوساكا (اليابان)", "Naomi Osaka", ["Naomi Osaka"]),
            ("كي نيشيكوري (اليابان)", "Kei Nishikori", ["Kei Nishikori"]),
            ("لي نا (الصين)", "Li Na", ["Li Na"]),
            ("غوستافو كويرتن (البرازيل)", "Gustavo Kuerten", ["Kuerten"]),
            ("خوان مارتين ديل بوترو (الأرجنتين)", "Juan Martin del Potro", ["Del Potro"]),
            ("غابرييلا ساباتيني (الأرجنتين)", "Gabriela Sabatini", ["Sabatini"]),
            ("أشلي بارتي (أستراليا)", "Ashleigh Barty", ["Barty"]),
            ("ليتون هيويت (أستراليا)", "Lleyton Hewitt", ["Hewitt"]),
            ("نوفاك دجوكوفيتش (صربيا)", "Novak Djokovic", ["Djokovic"]),
            ("رافاييل نادال (إسبانيا)", "Rafael Nadal", ["Nadal"]),
            ("روجر فيدرير (سويسرا)", "Roger Federer", ["Federer"]),
            ("سيرينا ويليامز (الولايات المتحدة)", "Serena Williams", ["Serena Williams"]),
            ("فيليكس أوجيه ألياسيم (كندا)", "Felix Auger-Aliassime", ["Auger-Aliassime"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cinema-world-industries", "movies-series", "easy",
        "كم تقدر تذكر صناعات ومراكز ومهرجانات سينمائية شهيرة في قارات العالم؟",
        [
            ("نوليوود (نيجيريا)", "Nollywood", ["Nollywood"]),
            ("السينما المصرية (هوليوود الشرق)", "Cinema of Egypt", ["القاهرة السينمائي"]),
            ("أيام قرطاج السينمائية (تونس)", "Carthage Film Festival", ["مهرجان قرطاج السينمائي"]),
            ("بوليوود (الهند - مومباي)", "Bollywood", ["Bollywood"]),
            ("سينما كوريا الجنوبية (بوسان)", "Cinema of South Korea", ["مهرجان بوسان"]),
            ("السينما اليابانية (الأنمي والأفلام)", "Cinema of Japan", ["طوكيو السينمائي"]),
            ("مهرجان كان السينمائي (فرنسا)", "Cannes Film Festival", ["مهرجان كان"]),
            ("مهرجان البندقية السينمائي (إيطاليا)", "Venice Film Festival", ["مهرجان فينيسيا"]),
            ("مهرجان برلين السينمائي (ألمانيا)", "Berlin Film Festival", ["برليناله"]),
            ("مهرجان تورونتو السينمائي (كندا)", "Toronto International Film Festival", ["TIFF"]),
            ("مهرجان واغادوغو فيسباكو للسينما الإفريقية (بوركينا فاسو)", "FESPACO", ["فيسباكو"]),
            ("السينما البرازيلية والمكسيكية", "Cinema of Latin America", ["مهرجان هافانا"]),
            ("هوليوود (الولايات المتحدة)", "Hollywood", ["Hollywood"]),
        ],
        ["WIKIPEDIA_WD", "UNESCO"],
    ))

    items.append(_pack(
        "glob-football-world-leagues-clubs", "football", "medium",
        "كم تقدر تذكر أندية كرة قدم بارزة خارج أوروبا (من إفريقيا وآسيا وأمريكا الجنوبية وأمريكا الشمالية وأوقيانوسيا)؟",
        [
            ("الأهلي المصري (مصر)", "Al Ahly SC", ["الأهلي"]),
            ("الزمالك (مصر)", "Zamalek SC", ["الزمالك"]),
            ("الترجي الرياضي التونسي (تونس)", "Esperance de Tunis", ["الترجي"]),
            ("الوداد الرياضي (المغرب)", "Wydad AC", ["الوداد"]),
            ("تي بي مازيمبي (الكونغو الديمقراطية)", "TP Mazembe", ["مازيمبي"]),
            ("ماميلودي صن داونز (جنوب إفريقيا)", "Mamelodi Sundowns", ["صن داونز"]),
            ("الهلال السعودي (السعودية)", "Al-Hilal", ["الهلال"]),
            ("أوراوا ريد دايموندز (اليابان)", "Urawa Red Diamonds", ["أوراوا"]),
            ("بوكا جونيورز (الأرجنتين)", "Boca Juniors", ["بوكا جونيورز"]),
            ("ريفر بليت (الأرجنتين)", "River Plate", ["ريفر بليت"]),
            ("فلامينغو (البرازيل)", "Flamengo", ["فلامينغو"]),
            ("بالميراس (البرازيل)", "Palmeiras", ["بالميراس"]),
            ("بنيارول (أوروغواي)", "Penarol", ["بنيارول"]),
            ("أوكلاند سيتي (نيوزيلندا)", "Auckland City FC", ["أوكلاند سيتي"]),
            ("كلوب أمريكا (المكسيك)", "Club America", ["كلوب أمريكا"]),
        ],
        ["FIFA_UEFA"],
    ))

    items.append(_pack(
        "glob-olympics-host-cities", "olympic-games", "easy",
        "كم تقدر تذكر مدناً استضافت دورات الألعاب الأولمبية الصيفية أو الشتوية حول العالم؟",
        [
            ("أثينا (اليونان)", "Athens"), ("باريس (فرنسا)", "Paris"), ("لندن (المملكة المتحدة)", "London"),
            ("طوكيو (اليابان)", "Tokyo"), ("بكين (الصين)", "Beijing"), ("سول (كوريا الجنوبية)", "Seoul"),
            ("ريو دي جانيرو (البرازيل)", "Rio de Janeiro"), ("سيدني (أستراليا)", "Sydney"),
            ("ملبورن (أستراليا)", "Melbourne"), ("مكسيكو سيتي (المكسيك)", "Mexico City"),
            ("مونتريال (كندا)", "Montreal"), ("فانكوفر (كندا)", "Vancouver"),
            ("برشلونة (إسبانيا)", "Barcelona"), ("روما (إيطاليا)", "Rome"),
            ("موسكو (روسيا)", "Moscow"), ("لوس أنجلوس (الولايات المتحدة)", "Los Angeles"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-business-world-exchanges", "business-economy", "medium",
        "كم تقدر تذكر بورصات وأسواقاً مالية كبرى حول العالم؟",
        [
            ("بورصة نيويورك (NYSE)", "NYSE"), ("بورصة لندن (LSE)", "LSE"),
            ("بورصة طوكيو (TSE)", "Tokyo Stock Exchange"), ("بورصة شنغهاي", "Shanghai Stock Exchange"),
            ("بورصة هونغ كونغ", "HKEX"), ("بورصة الهند الوطنية (NSE)", "NSE India"),
            ("تداول السعودية", "Tadawul"), ("بورصة جوهانسبرغ (جنوب إفريقيا)", "JSE"),
            ("البورصة المصرية", "EGX"), ("بورصة الدار البيضاء (المغرب)", "Casablanca Stock Exchange"),
            ("بورصة نيجيريا (NGX)", "Nigerian Exchange"), ("بورصة ساو باولو B3 (البرازيل)", "B3 Brazil"),
            ("بورصة تورونتو (كندا)", "TSX"), ("بورصة أستراليا (ASX)", "ASX"),
            ("يورونكست (أوروبا)", "Euronext"), ("بورصة فرانكفورت", "Frankfurt Stock Exchange"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # AFRICA & GLOBAL BALANCED PACKS ACROSS REMAINING CATEGORIES
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-food-africa-east-south", "food", "hard",
        "كم تقدر تذكر مأكولات وحبوباً ومكونات زراعية تقليدية في مطابخ قارة إفريقيا؟",
        [
            ("التيف (Teff - إثيوبيا)", "Teff", ["تيف"]),
            ("الدخن (Millet)", "Millet", ["دخن"]),
            ("الذرة الرفيعة (Sorghum)", "Sorghum", ["سورغوم"]),
            ("اليام (Yam)", "Yam", ["يام"]),
            ("الكسافا / البفرة (Cassava)", "Cassava", ["كسافا", "مانيهوت"]),
            ("الموز الأخضر / بلانتين (Plantain)", "Plantain", ["بلانتين"]),
            ("الباوباب (ثمرة التبلدي)", "Baobab fruit", ["التبلدي", "باوباب"]),
            ("زبدة الشيا", "Shea butter", ["شيا"]),
            ("البامية (Okra)", "Okra", ["بامية"]),
            ("الفول السوداني", "Peanut", ["كاكاويا"]),
            ("البن الإثيوبي والرواندي والكيني", "Coffee beans", ["بن إثيوبي"]),
            ("الكاكاو (غانا وساحل العاج)", "Cocoa", ["كاكاو"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-history-africa-kingdoms", "history", "medium",
        "كم تقدر تذكر إمبراطوريات وممالك تاريخية قامت في قارة إفريقيا؟",
        [
            ("إمبراطورية مالي", "Mali Empire", ["مالي"]),
            ("إمبراطورية سونغاي", "Songhai Empire", ["سونغاي"]),
            ("مملكة أكسوم (إثيوبيا)", "Kingdom of Aksum", ["أكسوم"]),
            ("مملكة كوش (النوبة)", "Kingdom of Kush", ["كوش"]),
            ("مملكة زيمبابوي العظمى", "Kingdom of Zimbabwe", ["زيمبابوي العظمى"]),
            ("إمبراطورية غانا القديمة", "Ghana Empire", ["غانا القديمة"]),
            ("مملكة بنين التاريخية", "Kingdom of Benin", ["بنين"]),
            ("إمبراطورية كانم برنو", "Kanem-Bornu Empire", ["كانم برنو"]),
            ("إمبراطورية الأشانتي", "Ashanti Empire", ["أشانتي"]),
            ("مملكة الزولو", "Zulu Kingdom", ["الزولو"]),
            ("قرطاج الفينيقية والبونية", "Ancient Carthage", ["قرطاج"]),
            ("مملكة الكونغو", "Kingdom of Kongo", ["الكونغو"]),
            ("سلطنة كلوا", "Kilwa Sultanate", ["كلوا"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-history-africa-leaders", "history", "hard",
        "كم تقدر تذكر قادة وشخصيات بارزة في تاريخ إفريقيا الحديث والقديم؟",
        [
            ("نيلسون مانديلا (جنوب إفريقيا)", "Nelson Mandela", ["مانديلا"]),
            ("كوامي نكروما (غانا)", "Kwame Nkrumah", ["نكروما"]),
            ("جوليوس نيريري (تنزانيا)", "Julius Nyerere", ["نيريري"]),
            ("جومو كينياتا (كينيا)", "Jomo Kenyatta", ["كينياتا"]),
            ("باتريس لومومبا (الكونغو)", "Patrice Lumumba", ["لومومبا"]),
            ("توماس سانكارا (بوركينا فاسو)", "Thomas Sankara", ["سانكارا"]),
            ("ليوبولد سيدار سنغور (السنغال)", "Leopold Sedar Senghor", ["سنغور"]),
            ("هيلا سيلاسي (إثيوبيا)", "Haile Selassie", ["هيلا سيلاسي"]),
            ("مانسا موسى (إمبراطورية مالي)", "Mansa Musa", ["مانسا موسى"]),
            ("حنبعل برقة (قرطاج / تونس)", "Hannibal", ["حنبعل"]),
            ("جمال عبد الناصر (مصر)", "Gamal Abdel Nasser", ["عبد الناصر"]),
            ("الحبيب بورقيبة (تونس)", "Habib Bourguiba", ["بورقيبة"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-books-africa-authors", "books-literature", "medium",
        "كم تقدر تذكر كتّاباً وروائيين وشعراء بارزين من قارة إفريقيا؟",
        [
            ("تشينوا أتشيبي (نيجيريا)", "Chinua Achebe", ["أتشيبي"]),
            ("وول سوينكا (نيجيريا - نوبل)", "Wole Soyinka", ["سوينكا"]),
            ("تشيماماندا نغوزي أديشي (نيجيريا)", "Chimamanda Ngozi Adichie", ["أديشي"]),
            ("نغوجي وا ثيونغو (كينيا)", "Ngugi wa Thiong'o", ["نغوجي"]),
            ("نادين غورديمير (جنوب إفريقيا - نوبل)", "Nadine Gordimer", ["غورديمير"]),
            ("جي إم كويتزي (جنوب إفريقيا - نوبل)", "J. M. Coetzee", ["كويتزي"]),
            ("عبد الرزاق قرنح (تنزانيا - نوبل)", "Abdulrazak Gurnah", ["قرنح"]),
            ("نجيب محفوظ (مصر - نوبل)", "Naguib Mahfouz", ["محفوظ"]),
            ("أبو القاسم الشابي (تونس)", "Aboul-Qacem Echebbi", ["الشابي"]),
            ("الطيب صالح (السودان)", "Tayeb Salih", ["الطيب صالح"]),
            ("أوسمان سيمبين (السنغال)", "Ousmane Sembene", ["سيمبين"]),
            ("آمادو كوروما (ساحل العاج)", "Ahmadou Kourouma", ["كوروما"]),
        ],
        ["NOBEL_API", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-movies-africa", "movies-series", "medium",
        "كم تقدر تذكر مخرجين وممثلين وأفلاماً ومراكز سينمائية في قارة إفريقيا؟",
        [
            ("أوسمان سيمبين (السنغال)", "Ousmane Sembene", ["سيمبين"]),
            ("جبريل ديوب مامبيتي (السنغال)", "Djibril Diop Mambety", ["مامبيتي"]),
            ("يوسف شاهين (مصر)", "Youssef Chahine", ["يوسف شاهين"]),
            ("مفيد التلاتلي (تونس)", "Moufida Tlatli", ["مفيدة التلاتلي"]),
            ("كوثر بن هنية (تونس)", "Kaouther Ben Hania", ["كوثر بن هنية"]),
            ("عبد الرحمن سيساكو (موريتانيا ومالي)", "Abderrahmane Sissako", ["سيساكو"]),
            ("غافين هود (جنوب إفريقيا)", "Gavin Hood", ["تسوتسي"]),
            ("نيل بلومكامب (جنوب إفريقيا)", "Neill Blomkamp", ["District 9"]),
            ("إدريسا ويدراوغو (بوركينا فاسو)", "Idrissa Ouedraogo", ["ويدراوغو"]),
            ("غينيفيف نناجي (نيجيريا / نوليوود)", "Genevieve Nnaji", ["نوليوود"]),
            ("رامسي نواح (نيجيريا)", "Ramsey Nouah", ["Ramsey Nouah"]),
            ("مهرجان فيسباكو السينمائي (واغادوغو)", "FESPACO", ["فيسباكو"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-music-africa-stars", "music", "medium",
        "كم تقدر تذكر فنانين وموسيقيين مشهورين من قارة إفريقيا؟",
        [
            ("فيلا كوتي (نيجيريا)", "Fela Kuti", ["فيلا كوتي"]),
            ("ويزكيد (نيجيريا)", "Wizkid", ["Wizkid"]),
            ("بورنا بوي (نيجيريا)", "Burna Boy", ["Burna Boy"]),
            ("دافيدو (نيجيريا)", "Davido", ["Davido"]),
            ("تيوا سافاج (نيجيريا)", "Tiwa Savage", ["Tiwa Savage"]),
            ("يوسو ندور (السنغال)", "Youssou N'Dour", ["يوسو ندور"]),
            ("سليف كيتا (مالي)", "Salif Keita", ["سليف كيتا"]),
            ("علي فاركا توري (مالي)", "Ali Farka Toure", ["فركا توري"]),
            ("ميريام ماكيبا (جنوب إفريقيا)", "Miriam Makeba", ["ميريام ماكيبا"]),
            ("أنجيليك كيدجو (بنين)", "Angelique Kidjo", ["كيدجو"]),
            ("سزاريا إيفورا (الرأس الأخضر)", "Cesaria Evora", ["إيفورا"]),
            ("أم كلثوم (مصر)", "Umm Kulthum", ["أم كلثوم"]),
            ("الشاب خالد (الجزائر)", "Khaled", ["الشاب خالد"]),
            ("لطيفة التونسية / صابر الرباعي (تونس)", "Saber Rebai", ["صابر الرباعي"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-art-africa", "art-painting", "medium",
        "كم تقدر تذكر فنوناً ومواقع ومتاحف فنية بارزة في قارة إفريقيا؟",
        [
            ("تماثيل برونز بنين (نيجيريا)", "Benin Bronzes", ["برونز بنين"]),
            ("أقنعة غرب إفريقيا الخشبية التقليدية", "Traditional African masks", ["أقنعة إفريقية"]),
            ("متحف الحضارات السوداء (داكار، السنغال)", "Museum of Black Civilizations", ["داكار"]),
            ("متحف زيتز للفن المعاصر الإفريقي (كيب تاون)", "Zeitz MOCAA", ["زيتز"]),
            ("الفن الصخري في تاسيلي ناجر (الجزائر)", "Tassili n'Ajjer rock art", ["تاسيلي ناجر"]),
            ("المتحف المصري الكبير (الجيزة)", "Grand Egyptian Museum", ["المتحف المصري"]),
            ("متحف باردو الوطني للفسيفساء (تونس)", "Bardo National Museum", ["متحف باردو"]),
            ("تماثيل نوك الطينية (نيجيريا)", "Nok culture terracotta", ["نوك"]),
            ("نسيج الكينتي والنقوش الغانية", "Kente cloth", ["كينتي"]),
            ("إل أناتسوي (فنان غاني معاصر)", "El Anatsui", ["إل أناتسوي"]),
            ("إستر ماهلانغو (فنانة نديبيلي - جنوب إفريقيا)", "Esther Mahlangu", ["نديبيلي"]),
            ("الخط المغربي والفن الإسلامي بالقيروان وفاس", "Maghrebi calligraphy", ["القيروان"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa", "architecture", "medium",
        "كم تقدر تذكر معالم ومبانٍ معمارية تاريخية وحديثة في قارة إفريقيا؟",
        [
            ("الجامع الكبير في جينيه الطيني (مالي)", "Great Mosque of Djenne", ["مسجد جينيه"]),
            ("كنائس لاليبيلا الصخرية (إثيوبيا)", "Rock-Hewn Churches of Lalibela", ["لاليبيلا"]),
            ("أسوار زيمبابوي العظمى الحجرية", "Great Zimbabwe", ["زيمبابوي العظمى"]),
            ("قلاع فاسيل غيبي (غوندار، إثيوبيا)", "Fasil Ghebbi", ["غوندار"]),
            ("جامع عقبة بن نافع (القيروان، تونس)", "Great Mosque of Kairouan", ["جامع القيروان"]),
            ("مسجد الحسن الثاني (الدار البيضاء، المغرب)", "Hassan II Mosque", ["مسجد الحسن الثاني"]),
            ("جامعة القرويين (فاس، المغرب)", "Al-Qarawiyyin", ["القرويين"]),
            ("برج الأيقونة (العاصمة الإدارية، مصر)", "Iconic Tower Egypt", ["البرج الأيقوني"]),
            ("نُصب النهضة الإفريقية (داكار، السنغال)", "African Renaissance Monument", ["داكار"]),
            ("قلعة غوريه التاريخية (السنغال)", "Goree Island", ["جزيرة غوريه"]),
            ("مقابر كاسوبي الملكية (أوغندا)", "Kasubi Tombs", ["كاسوبي"]),
            ("أهرامات الجيزة وأبو الهول", "Pyramids of Giza", ["الأهرامات"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-parks", "famous-landmarks", "medium",
        "كم تقدر تذكر محميات طبيعية ومواقع تراث عالمي في إفريقيا جنوب الصحراء؟",
        [
            ("منتزه سيرينغيتي الوطني (تنزانيا)", "Serengeti National Park", ["سيرينغيتي"]),
            ("محمية ماساي مارا (كينيا)", "Maasai Mara", ["ماساي مارا"]),
            ("فوهة نجورونجورو (تنزانيا)", "Ngorongoro Conservation Area", ["نجورونجورو"]),
            ("منتزه كروجر الوطني (جنوب إفريقيا)", "Kruger National Park", ["كروجر"]),
            ("دلتا أوكافانغو (بوتسوانا)", "Okavango Delta", ["أوكافانغو"]),
            ("شلالات فيكتوريا (زامبيا وزيمبابوي)", "Victoria Falls", ["شلالات فيكتوريا"]),
            ("جبل كليمنجارو (تنزانيا)", "Kilimanjaro National Park", ["كليمنجارو"]),
            ("جبل كينيا الوطني", "Mount Kenya National Park", ["جبل كينيا"]),
            ("بحيرة ملاوي الوطنية", "Lake Malawi National Park", ["بحيرة ملاوي"]),
            ("غابة بويندي للغوريلا (أوغندا)", "Bwindi Impenetrable National Park", ["بويندي"]),
            ("منتزه فيرونغا الوطني (الكونغو الديمقراطية)", "Virunga National Park", ["فيرونغا"]),
            ("تسينجي دي بيماراها (مدغشقر)", "Tsingy de Bemaraha", ["مدغشقر"]),
            ("شاطئ وجزيرة لامو القديمة (كينيا)", "Lamu Old Town", ["لامو"]),
        ],
        ["UNESCO"],
    ))

    items.append(_pack(
        "glob-olympics-africa-champions", "olympic-games", "medium",
        "كم تقدر تذكر دولاً وأبطالاً إفريقيين حققوا ميداليات ذهبية في الألعاب الأولمبية؟",
        [
            ("إليود كيبتشوغي (كينيا - الماراثون)", "Eliud Kipchoge", ["كيبتشوغي"]),
            ("ديفيد روديشا (كينيا - 800 متر)", "David Rudisha", ["روديشا"]),
            ("فيث كيبيجون (كينيا - 1500 متر)", "Faith Kipyegon", ["كيبيجون"]),
            ("أبيبي بيكيلا (إثيوبيا - الماراثون)", "Abebe Bikila", ["بيكيلا"]),
            ("هايلي جبريسيلاسي (إثيوبيا)", "Haile Gebrselassie", ["جبريسيلاسي"]),
            ("كينينيسا بيكيلي (إثيوبيا)", "Kenenisa Bekele", ["بيكيلي"]),
            ("تيرونيش ديبابا (إثيوبيا)", "Tirunesh Dibaba", ["ديبابا"]),
            ("محمد القمودي (تونس)", "Mohammed Gammoudi", ["القمودي"]),
            ("أسامة الملولي (تونس - السباحة)", "Oussama Mellouli", ["الملولي"]),
            ("أحمد الحفناوي (تونس - السباحة)", "Ahmed Hafnaoui", ["الحفناوي"]),
            ("هشام الكروج (المغرب)", "Hicham El Guerrouj", ["الكروج"]),
            ("نوال المتوكل (المغرب)", "Nawal El Moutawakel", ["المتوكل"]),
            ("جوشوا تشيبتيجي (أوغندا)", "Joshua Cheptegei", ["تشيبتيجي"]),
            ("وايد فان نيكيرك (جنوب إفريقيا)", "Wayde van Niekerk", ["فان نيكيرك"]),
            ("توتي أموسان / تشيوما أجونوا (نيجيريا)", "Chioma Ajunwa", ["نيجيريا"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-basketball-africa-bal", "basketball", "medium",
        "كم تقدر تذكر أندية كرة سلة إفريقية وعربية مشاركة في دوري إفريقيا (BAL) والبطولات القارية؟",
        [
            ("الاتحاد الرياضي المنستيري (تونس)", "US Monastir Basketball", ["الاتحاد المنستيري"]),
            ("النادي الإفريقي / النجم الرادسي (تونس)", "Ezzahra Sports", ["الرادسي"]),
            ("الأهلي المصري (مصر)", "Al Ahly Basketball", ["الأهلي"]),
            ("الزمالك (مصر)", "Zamalek Basketball", ["الزمالك"]),
            ("الجمعية السلاوية (المغرب)", "AS Sale Basketball", ["جمعية سلا"]),
            ("بترو دي لواندا (أنغولا)", "Petro de Luanda", ["بترو دي لواندا"]),
            ("إيه إس دوان (السنغال)", "AS Douanes", ["دوان"]),
            ("ريفرز هوبرز (نيجيريا)", "Rivers Hoopers", ["ريفرز هوبرز"]),
            ("كيب تاون تايغرز (جنوب إفريقيا)", "Cape Town Tigers", ["كيب تاون"]),
            ("نادي باتريوتس / آر إي جي (رواندا)", "REG BBC", ["رواندا"]),
            ("سيتي أويلرز (أوغندا)", "City Oilers", ["أوغندا"]),
            ("نيروبي سيتي ثاندر (كينيا)", "Nairobi City Thunder", ["كينيا"]),
            ("البترول الرياضي / اتحاد الجزائر (الجزائر)", "GS Petroliers", ["الجزائر"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-business-africa", "business-economy", "medium",
        "كم تقدر تذكر شركات وبنوكاً وخطوط طيران إفريقية بارزة؟",
        [
            ("الخطوط الجوية الإثيوبية", "Ethiopian Airlines", ["الإثيوبية للطيران"]),
            ("الخطوط الملكية المغربية", "Royal Air Maroc", ["لارام"]),
            ("مصر للطيران", "EgyptAir", ["مصر للطيران"]),
            ("الخطوط التونسية", "Tunisair", ["تونيسار"]),
            ("الخطوط الجوية الكينية", "Kenya Airways", ["الكينية للطيران"]),
            ("مجموعة دانغوتي الصناعية (نيجيريا)", "Dangote Group", ["دانغوتي"]),
            ("مجموعة إم تي إن (جنوب إفريقيا)", "MTN Group", ["MTN"]),
            ("بنك إفريقيا / التجاري وفا بنك (المغرب)", "Attijariwafa Bank", ["التجاري وفا"]),
            ("أكسيس بنك / زينيث بنك (نيجيريا)", "Access Bank", ["زينيث"]),
            ("إيكوبانك الإفريقي (توغو)", "Ecobank", ["إيكوبانك"]),
            ("ستاندرد بنك (جنوب إفريقيا)", "Standard Bank", ["ستاندرد بنك"]),
            ("سفاري كوم (كينيا)", "Safaricom", ["سفاري كوم"]),
            ("سوناطراك (الجزائر)", "Sonatrach", ["سوناطراك"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-tech-africa-hubs", "technology", "medium",
        "كم تقدر تذكر ابتكارات وشركات ومراكز تكنولوجيا مالية واتصالات بارزة في إفريقيا؟",
        [
            ("إم بيسا للدفع المحمول (كينيا)", "M-Pesa", ["M-Pesa"]),
            ("فلاترويف (Flutterwave - نيجيريا)", "Flutterwave", ["Flutterwave"]),
            ("باي ستاك (Paystack - نيجيريا)", "Paystack", ["Paystack"]),
            ("إنترسويتش (Interswitch - نيجيريا)", "Interswitch", ["Interswitch"]),
            ("أنديلة (Andela - نيجيريا وكينيا)", "Andela", ["Andela"]),
            ("إنستاديب للذكاء الاصطناعي (تونس)", "InstaDeep", ["InstaDeep"]),
            ("سفاري كوم للاتصالات (كينيا)", "Safaricom", ["Safaricom"]),
            ("أورنج إفريقيا والشرق الأوسط", "Orange Africa", ["Orange"]),
            ("فوداكوم (جنوب إفريقيا)", "Vodacom", ["Vodacom"]),
            ("فوري للدفع الإلكتروني (مصر)", "Fawry", ["فوري"]),
            ("تشيبير كاش (Chipper Cash)", "Chipper Cash", ["Chipper Cash"]),
            ("أوشاهيدي للبيانات الحية (كينيا)", "Ushahidi", ["أوشاهيدي"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # TARGETED ZERO-FLAG BOOSTS (Africa / Global Coverage Across Remaining 13)
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-trad-africa-festivals", "world-traditions", "medium",
        "كم تقدر تذكر مهرجانات واحتفالات ثقافية وتقليدية في قارة إفريقيا؟",
        [
            ("مهرجان دوربار للفروسية (نيجيريا)", "Durbar Festival", ["دوربار"]),
            ("احتفال تيمكات (إثيوبيا)", "Timkat", ["تيمكات"]),
            ("مهرجان ميسكيل (إثيوبيا)", "Meskel", ["ميسكيل"]),
            ("احتفال أوسون أوسوغبو (نيجيريا)", "Osun-Osogbo", ["أوسون"]),
            ("مهرجان أباكوا / فودو أودا (بنين)", "Vodun Festival Benin", ["بنين"]),
            ("كرنفال كالابار (نيجيريا)", "Calabar Carnival", ["كالابار"]),
            ("مهرجان الصحراء في دوز (تونس)", "International Festival of the Sahara Douz", ["مهرجان دوز"]),
            ("مهرجان غناوة وموسيقى العالم (الصويرة، المغرب)", "Gnaoua World Music Festival", ["الصويرة"]),
            ("مهرجان فاس للموسيقى العريقة (المغرب)", "Fez Festival of World Sacred Music", ["فاس"]),
            ("مهرجان الصحراء المالي في تمبكتو", "Festival au Desert", ["تمبكتو"]),
            ("مهرجان كيب تاون الدولي للجاز (جنوب إفريقيا)", "Cape Town International Jazz Festival", ["كيب تاون"]),
            ("عيد أداما / هوماوو (غانا)", "Homowo Festival", ["هوماوو"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-trad-africa-dances", "world-traditions", "hard",
        "كم تقدر تذكر رقصات وفنوناً شعبية إفريقية تقليدية؟",
        [
            ("رقصة أدوغو (الماساي - كينيا وتنزانيا)", "Adumu", ["رقصة الماساي"]),
            ("رقصة أزونتو (غانا)", "Azonto", ["أزونتو"]),
            ("رقصة إنديلا / زولو (جنوب إفريقيا)", "Indlamu", ["رقصة الزولو"]),
            ("موسيقى ورقصة إيمبالو / كادودو (أوغندا)", "Kadodi", ["كادودو"]),
            ("رقصة سابار (السنغال وغامبيا)", "Sabar", ["سابار"]),
            ("رقصة كيزومبا (أنغولا)", "Kizomba", ["كيزومبا"]),
            ("كودورو (أنغولا)", "Kuduro", ["كودورو"]),
            ("أمابيانو (جنوب إفريقيا)", "Amapiano", ["أمابيانو"]),
            ("رقصة مابينج / ندومبولو (الكونغو)", "Ndombolo", ["ندومبولو"]),
            ("رقصة سيكيا / مالويا (المحيط الهندي)", "Maloya", ["مالويا"]),
            ("الفلكلور النوبي (مصر والسودان)", "Nubian dance", ["النوبة"]),
            ("الفزاني والستامبالي (تونس)", "Stambeli", ["سطمبالي"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-desserts-africa-global", "desserts", "medium",
        "كم تقدر تذكر حلويات ومخبوزات حلوة تقليدية من قارة إفريقيا؟",
        [
            ("الماندازي (شرق إفريقيا - كينيا وتنزانيا)", "Mandazi", ["ماندازي"]),
            ("الباف باف (نيجيريا وغرب إفريقيا)", "Puff-puff", ["باف باف"]),
            ("كوكسيسترز (جنوب إفريقيا)", "Koeksisters", ["كوكسيسترز"]),
            ("ميلك تارت (جنوب إفريقيا)", "Melktert", ["ميلك تارت"]),
            ("بودينغ مالفا (جنوب إفريقيا)", "Malva pudding", ["مالفا"]),
            ("المقروض والزقوقو (تونس)", "Makroudh", ["مقروض"]),
            ("الشباكية والغريبة (المغرب العربي)", "Chebakia", ["شباكية"]),
            ("أم علي والبسبوسة (مصر)", "Om Ali", ["أم علي", "بسبوسة"]),
            ("ثياكري / نغالاخ (السنغال)", "Thiakry", ["ثياكري"]),
            ("تشين تشين (نيجيريا وغانا)", "Chin chin", ["تشين تشين"]),
            ("مهامري السواحلي (كينيا)", "Mahamri", ["مهامري"]),
            ("البسيسة الحلوة بالتمر (شمال إفريقيا)", "Bsissa", ["بسيسة"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-desserts-africa-pastries", "desserts", "hard",
        "كم تقدر تذكر حلويات ومعجنات إفريقية من غرب وجنوب وشرق إفريقيا؟",
        [
            ("ثياكري (السنغال - حلوى الدخن واللبن)", "Thiakry", ["Thiakry"]),
            ("بوفروت (غانا)", "Bofrot", ["Bofrot"]),
            ("فيتومبوا (زامبيا وملاوي)", "Vitumbuwa", ["Vitumbuwa"]),
            ("ماغوينيا / فيت كوك (جنوب إفريقيا)", "Vetkoek", ["Vetkoek"]),
            ("هيرتزوغيز (جنوب إفريقيا)", "Hertzoggie", ["Hertzoggie"]),
            ("كاشو كراميل / كوكادا أنغولية (أنغولا)", "Cocada amarela", ["Cocada"]),
            ("كيلويلي بالموز والزنجبيل (غانا)", "Kelewele", ["Kelewele"]),
            ("ميكا تي / كعكة الدقيق الكونغولية", "Mikate", ["Mikate"]),
            ("خبز العسل الإثيوبي (دابو)", "Ethiopian Honey Bread", ["دابو"]),
            ("كعكة المارولا والحلوى الجنوب إفريقية", "Melkkos", ["Melkkos"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-drinks-africa-global", "drinks", "medium",
        "كم تقدر تذكر مشروبات طبيعية وتقليدية شائعة في قارة إفريقيا؟",
        [
            ("الكركديه / البيساب (السودان والسنغال ومصر)", "Bissap / Hibiscus Tea", ["بيساب", "كركديه"]),
            ("شاي الرويبوس الأحمر (جنوب إفريقيا)", "Rooibos", ["رويبوس"]),
            ("شاي الكينيا الأسود (كينيا)", "Kenyan Black Tea", ["شاي كيني"]),
            ("القهوة الإثيوبية التقليدية (إثيوبيا)", "Ethiopian Coffee", ["قهوة إثيوبية"]),
            ("الزنجبيل الغاني / جينغابييري (غرب إفريقيا)", "Gnamakoudji", ["عصير زنجبيل"]),
            ("عصير الباوباب / بوي (السنغال ومالي)", "Bouye Baobab Juice", ["عصير باوباب"]),
            ("شاي طوارق بالنعناع / أتاي (المغرب العربي والساحل)", "Tuareg Tea", ["أتاي"]),
            ("عصير التمر الهندي (العرديب - السودان ومصر)", "Tamarind Juice", ["عرديب", "تمر هندي"]),
            ("شراب الروزاطة واللوز (تونس)", "Rouzata", ["روزاطة"]),
            ("شراب المارولا الطبيعي (جنوب إفريقيا)", "Marula drink", ["مارولا"]),
            ("الدوم والخروب المصري", "Doum Juice", ["دوم", "خروب"]),
            ("شراب الكينكيليبا العشبي (غرب إفريقيا)", "Kinkeliba", ["كينكيليبا"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cars-africa-hubs", "cars-automobiles", "medium",
        "كم تقدر تذكر علامات ومصانع تجميع سيارات في قارة إفريقيا؟",
        [
            ("واليسكار (تونس)", "Wallyscar", ["Wallyscar"]),
            ("إينوسون (نيجيريا)", "Innoson Vehicle Manufacturing", ["Innoson"]),
            ("كانتانكا (غانا)", "Kantanka", ["Kantanka"]),
            ("كييرا موتورز (أوغندا)", "Kiira Motors", ["Kiira"]),
            ("لاراقي (المغرب)", "Laraki", ["Laraki"]),
            ("النصر للسيارات (مصر)", "El Nasr Automotive", ["نصر"]),
            ("رينو طنجة وداسيا صوماكا (المغرب)", "Renault Tanger", ["داسيا"]),
            ("ستيلانتيس القنيطرة - بيجو وسيتروين (المغرب)", "Stellantis Kenitra", ["بيجو"]),
            ("مصانع تويوتا وبي إم دبليو ومرسيدس في جنوب إفريقيا", "BMW Rosslyn", ["تويوتا"]),
            ("إيسوزو وفولكس فاجن شرق إفريقيا (كينيا ورواندا)", "Volkswagen Rwanda", ["فولكس فاجن"]),
            ("موبيلوس كينيا (Mobius Motors)", "Mobius Motors", ["Mobius"]),
            ("بيركين ومارودر (جنوب إفريقيا)", "Paramount Marauder", ["Birkin"]),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cars-africa-popular", "cars-automobiles", "easy",
        "كم تقدر تذكر سيارات وشاحنات بيك أب منتشرة بقوة على طرقات قارة إفريقيا؟",
        [
            ("تويوتا هايلكس", "Toyota Hilux", ["هايلكس"]),
            ("تويوتا لاند كروزر", "Toyota Land Cruiser", ["لاند كروزر"]),
            ("تويوتا كورولا", "Toyota Corolla", ["كورولا"]),
            ("بيجو 404", "Peugeot 404", ["404"]),
            ("بيجو 504", "Peugeot 504", ["504"]),
            ("إيسوزو دي ماكس", "Isuzu D-Max", ["D-Max"]),
            ("ميتسوبيشي L200 / باجيرو", "Mitsubishi L200", ["L200", "باجيرو"]),
            ("فورد رينجر", "Ford Ranger", ["Ranger"]),
            ("داسيا سانديرو وداستر", "Dacia Duster", ["داستر", "سانديرو"]),
            ("سوزوكي سويفت وإرتيغا", "Suzuki Swift", ["سويفت"]),
            ("نيسان نافارا وباترول", "Nissan Patrol", ["نافارا", "باترول"]),
            ("فولكس فاجن بولو وغولف", "Volkswagen Polo", ["بولو"]),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-movies-africa-west-east-south", "movies-series", "hard",
        "كم تقدر تذكر أعمالاً ومخرجين وممثلين بارزين في سينما غرب وجنوب وشرق إفريقيا؟",
        [
            ("وانوري كاهيو (كينيا - مخرجة)", "Wanuri Kahiu", ["وانوري كاهيو"]),
            ("ماتي ديوب (السنغال - جائزة كان)", "Mati Diop", ["أتلانتيك"]),
            ("أوليفييه جيرمان / آلان غوميس (السنغال)", "Alain Gomis", ["غوميس"]),
            ("كونلي أفوليان (نيجيريا)", "Kunle Afolayan", ["أفوليان"]),
            ("فونكي أكينديلي (نيجيريا)", "Funke Akindele", ["أكينديلي"]),
            ("جون كاني (جنوب إفريقيا)", "John Kani", ["جون كاني"]),
            ("شارليز ثيرون (جنوب إفريقيا)", "Charlize Theron", ["تيرون"]),
            ("لوبيتا نيونغو (كينيا - أوسكار)", "Lupita Nyong'o", ["لوبيتا نيونغو"]),
            ("شيواتال إيجيوفور (نيجيريا والمملكة المتحدة)", "Chiwetel Ejiofor", ["إيجيوفور"]),
            ("دجيمون هونسو (بنين)", "Djimon Hounsou", ["هونسو"]),
            ("سليمان سيسي (مالي)", "Souleymane Cisse", ["سليمان سيسي"]),
            ("برسلي / أيدو / مبونغيني نغيما (جنوب إفريقيا)", "Mbongeni Ngema", ["نغيما"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-movies-africa-classics", "movies-series", "medium",
        "كم تقدر تذكر أفلاماً ومسلسلات ومهرجانات إفريقية حائزة على جوائز عالمية؟",
        [
            ("تمبكتو (موريتانيا ومالي)", "Timbuktu film", ["تمبكتو"]),
            ("تسوتسي (جنوب إفريقيا - أوسكار)", "Tsotsi", ["تسوتسي"]),
            ("أتلانتيك (السنغال)", "Atlantics", ["أتلانتيك"]),
            ("الأسبوع الأسود / لا نوار دو (السنغال)", "Black Girl 1966", ["الفتاة السوداء"]),
            ("ييلين / النور (مالي)", "Yeelen", ["ييلين"]),
            ("باب السماء / صمت القصور (تونس)", "The Silences of the Palace", ["صمت القصور"]),
            ("أربع بنات (تونس - ترشيح أوسكار)", "Four Daughters", ["بنات ألفة"]),
            ("المومياء (مصر)", "The Night of Counting the Years", ["المومياء"]),
            ("الناصر صلاح الدين (مصر)", "Saladin", ["الناصر صلاح الدين"]),
            ("علي زاوا (المغرب)", "Ali Zaoua", ["علي زاوا"]),
            ("رفيقي (كينيا)", "Rafiki", ["رفيقي"]),
            ("شاب يدعى موسى / كوين سونو (جنوب إفريقيا)", "Queen Sono", ["كوين سونو"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-east-west", "architecture", "hard",
        "كم تقدر تذكر مدناً تاريخية ومساجد وقلاعاً معمارية إفريقية مسجلة في اليونسكو؟",
        [
            ("مدينة لامو القديمة (كينيا)", "Lamu Old Town", ["لامو"]),
            ("جزيرة موزمبيق التاريخية (موزمبيق)", "Island of Mozambique", ["موزمبيق"]),
            ("حصون وقلاع غانا الساحلية (ألمينا وكيب كوست)", "Forts and Castles Ghana", ["ألمينا", "كيب كوست"]),
            ("مدينة زنجبار الحجرية (تنزانيا)", "Stone Town of Zanzibar", ["زنجبار"]),
            ("مدينة هرار جوغول المسورة (إثيوبيا)", "Harar Jugol", ["هرار"]),
            ("أسكيا (قبر أسكيا في غاو، مالي)", "Tomb of Askia", ["قبر أسكيا"]),
            ("أبومي (قصور ملوك داهومي، بنين)", "Royal Palaces of Abomey", ["أبومي"]),
            ("مبانٍ تقليدية للأشانتي (غانا)", "Asante Traditional Buildings", ["الأشانتي"]),
            ("مدينة كلوة كيسواني (تنزانيا)", "Kilwa Kisiwani", ["كلوة"]),
            ("قصر بيت الحكمة / جبل بركل (السودان)", "Gebel Barkal", ["جبل بركل"]),
            ("أسمرا الحديثة (إريتريا - تراث عالمي)", "Asmara Modernist City", ["أسمرا"]),
            ("كوتاماكو بلد باتاماريبا (توغو وبنين)", "Koutammakou", ["كوتاماكو"]),
        ],
        ["UNESCO"],
    ))

    items.append(_pack(
        "glob-arch-africa-modern", "architecture", "medium",
        "كم تقدر تذكر جسوراً وأبراجاً وملاعب حديثة كبرى في قارة إفريقيا؟",
        [
            ("برج كارلتون (جوهانسبرغ، جنوب إفريقيا)", "Carlton Centre", ["كارلتون سنتر"]),
            ("البرج الأيقوني (العاصمة الإدارية، مصر)", "Iconic Tower Egypt", ["البرج الأيقوني"]),
            ("برج محمد السادس (الرباط، المغرب)", "Mohammed VI Tower", ["برج محمد السادس"]),
            ("جسر تحيا مصر المعلق (القاهرة)", "Rod El Farag Axis Bridge", ["محور روض الفرج"]),
            ("جسر محمد السادس المعلق (المغرب)", "Mohammed VI Bridge", ["جسر محمد السادس"]),
            ("جسر كاتيمبي - مابوتو (موزمبيق)", "Maputo-Katembe bridge", ["جسر مابوتو"]),
            ("جسر الثغر الثالث (لايغوس، نيجيريا)", "Third Mainland Bridge", ["لايغوس"]),
            ("ملعب سوكر سيتي (FNB - جنوب إفريقيا)", "FNB Stadium", ["سوكر سيتي"]),
            ("ملعب حمادي العقربي برادس (تونس)", "Hammadi Agrebi Stadium", ["ملعب رادس"]),
            ("مطار بليز دياني الدولي (السنغال)", "Blaise Diagne Airport", ["داكار"]),
            ("سد النهضة الإثيوبي الكبير", "Grand Ethiopian Renaissance Dam", ["سد النهضة"]),
            ("مسجد الجزائر الأعظم (الجزائر)", "Djamaa el Djazaia", ["الجامع الأعظم"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-west-north", "famous-landmarks", "hard",
        "كم تقدر تذكر مواقع أثرية وطبيعية إفريقية شهيرة في غرب ووسط وشمال إفريقيا؟",
        [
            ("صخرة زوما (أبوجا، نيجيريا)", "Zuma Rock", ["صخرة زوما"]),
            ("البحيرة الوردية - بحيرة رتبا (السنغال)", "Lake Retba", ["البحيرة الوردية"]),
            ("منحدرات باندياغارا وأرض الدوغون (مالي)", "Bandiagara Escarpment", ["باندياغارا"]),
            ("محمية دجودج للطيور (السنغال)", "Djoudj National Bird Sanctuary", ["دجودج"]),
            ("متنزه لوبي الوطني (الغابون)", "Lope National Park", ["لوبي"]),
            ("متنزه تاي الوطني (ساحل العاج)", "Taï National Park", ["تاي"]),
            ("جبال سيمين (إثيوبيا)", "Simien Mountains", ["سيمين"]),
            ("منخفض الدناكل (إثيوبيا)", "Danakil Depression", ["الدناكل"]),
            ("كثبان سوسوسفلي الحمراء (ناميبيا)", "Sossusvlei", ["سوسوسفلي"]),
            ("آيت بن حدو (المغرب)", "Ait Benhaddou", ["آيت بن حدو"]),
            ("مدرج الجم وقرطاج (تونس)", "El Jem and Carthage", ["الجم"]),
            ("تيمقاد وطاسيلي ناجر (الجزائر)", "Timgad", ["تيمقاد"]),
        ],
        ["UNESCO"],
    ))

    items.append(_pack(
        "glob-bus-africa-telecom-finance", "business-economy", "medium",
        "كم تقدر تذكر تكتلات اقتصادية وبنوك تنمية وشركات طاقة وتعدين في إفريقيا؟",
        [
            ("البنك الإفريقي للتنمية (AfDB)", "African Development Bank", ["AfDB"]),
            ("منطقة التجارة الحرة القارية الإفريقية (AfCFTA)", "AfCFTA", ["AfCFTA"]),
            ("مجموعة إيكواس الاقتصادية (ECOWAS)", "ECOWAS", ["إيكواس"]),
            ("مجموعة سادك (SADC)", "SADC", ["سادك"]),
            ("الاتحاد الإفريقي", "African Union", ["AU"]),
            ("مجموعة شرق إفريقيا (EAC)", "East African Community", ["EAC"]),
            ("شركة ساسول للطاقة (جنوب إفريقيا)", "Sasol", ["ساسول"]),
            ("مجموعة ناسبرز (Naspers - جنوب إفريقيا)", "Naspers", ["ناسبرز"]),
            ("المكتب الشريف للفوسفاط OCP (المغرب)", "OCP Group", ["OCP"]),
            ("شركة NNPC الوطنية للبترول (نيجيريا)", "NNPC", ["NNPC"]),
            ("هيئة قناة السويس (مصر)", "Suez Canal Authority", ["قناة السويس"]),
            ("دي بيرز للألماس (بوتسوانا وجنوب إفريقيا)", "De Beers", ["دي بيرز"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-olympics-africa-sports", "olympic-games", "hard",
        "كم تقدر تذكر دولاً إفريقية حققت ميداليات ذهبية في دورات الألعاب الأولمبية؟",
        [
            ("كينيا", "Kenya"), ("إثيوبيا", "Ethiopia"), ("جنوب إفريقيا", "South Africa"),
            ("نيجيريا", "Nigeria"), ("أوغندا", "Uganda"), ("الكاميرون", "Cameroon"),
            ("زيمبابوي", "Zimbabwe"), ("بوتسوانا", "Botswana"), ("موزمبيق", "Mozambique"),
            ("بوروندي", "Burundi"), ("تونس", "Tunisia"), ("المغرب", "Morocco"),
            ("الجزائر", "Algeria"), ("مصر", "Egypt"), ("ساحل العاج", "Ivory Coast"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-art-africa-artists", "art-painting", "hard",
        "كم تقدر تذكر فنانين تشكيليين ونحاتين ومصورين بارزين من قارة إفريقيا؟",
        [
            ("بن إنوونو (نيجيريا - رسام ونحات)", "Ben Enwonwu", ["إنوونو"]),
            ("مالك سيديبي (مالي - مصور)", "Malick Sidibe", ["مالك سيديبي"]),
            ("سيدو كيتا (مالي - مصور)", "Seydou Keita", ["سيدو كيتا"]),
            ("جيرارد سيكوتو (جنوب إفريقيا)", "Gerard Sekoto", ["سيكوتو"]),
            ("إيرما ستيرن (جنوب إفريقيا)", "Irma Stern", ["ستيرن"]),
            ("إل أناتسوي (غانا)", "El Anatsui", ["أناتسوي"]),
            ("ويليام كنتريدج (جنوب إفريقيا)", "William Kentridge", ["كنتريدج"]),
            ("إبراهيم الصلحي (السودان)", "Ibrahim El-Salahi", ["الصلحي"]),
            ("محمود مختار (مصر - نحات)", "Mahmoud Mokhtar", ["محمود مختار"]),
            ("عمار فرحات (تونس)", "Ammar Farhat", ["عمار فرحات"]),
            ("جولي مهريتو (إثيوبيا)", "Julie Mehretu", ["مهريتو"]),
            ("شيري سامبا (الكونغو الديمقراطية)", "Cheri Samba", ["شيري سامبا"]),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-books-africa-novels", "books-literature", "hard",
        "كم تقدر تذكر أعمالاً أدبية وروايات إفريقية شهيرة عالمياً؟",
        [
            ("الأشياء تتداعى (تشينوا أتشيبي - نيجيريا)", "Things Fall Apart", ["الأشياء تتداعى"]),
            ("نصف شمس صفراء (أديشي - نيجيريا)", "Half of a Yellow Sun", ["نصف شمس صفراء"]),
            ("موسم الهجرة إلى الشمال (الطيب صالح - السودان)", "Season of Migration to the North", ["موسم الهجرة إلى الشمال"]),
            ("الثلاثية: بين القصرين وقصر الشوق والسكرية (نجيب محفوظ - مصر)", "Cairo Trilogy", ["بين القصرين"]),
            ("حدثنا أبو هريرة قال (محمود المسعدي - تونس)", "Mahmoud Messadi", ["المسعدي"]),
            ("دقات القلب / لا تبك يا صغيري (نغوجي وا ثيونغو - كينيا)", "Weep Not, Child", ["نغوجي"]),
            ("العار / في انتظار البرابرة (كويتزي - جنوب إفريقيا)", "Disgrace", ["العار"]),
            ("شعوب يوليو (نادين غورديمير - جنوب إفريقيا)", "July's People", ["غورديمير"]),
            ("المفسرون (وول سوينكا - نيجيريا)", "The Interpreters", ["وول سوينكا"]),
            ("قطع الله / قطع الخشب (أوسمان سيمبين - السنغال)", "God's Bits of Wood", ["سيمبين"]),
            ("الشابة ذات الضفائر / الجنة (عبد الرزاق قرنح - تنزانيا)", "Paradise Gurnah", ["قرنح"]),
            ("صرخة بلد محبوب (آلان باتون - جنوب إفريقيا)", "Cry, the Beloved Country", ["باتون"]),
        ],
        ["NOBEL_API", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-car-brands-africa-global", "car-brands", "medium",
        "كم تقدر تذكر شركات تصنيع أو تجميع مركبات في قارة إفريقيا؟",
        [
            ("واليسكار (تونس)", "Wallyscar"), ("إينوسون (نيجيريا)", "Innoson Vehicle Manufacturing"),
            ("كانتانكا (غانا)", "Kantanka"), ("كييرا موتورز (أوغندا)", "Kiira Motors"),
            ("لاراقي (المغرب)", "Laraki"), ("النصر للسيارات (مصر)", "El Nasr Automotive"),
            ("موبيلوس موتورز (كينيا)", "Mobius Motors"), ("جياد للسيارات (السودان)", "Giad Motor Company"),
            ("بيركين كارز (جنوب إفريقيا)", "Birkin Cars"), ("سنيفي (السنغال - تجميع مركبات)", "Senbus"),
            ("باراماونت غروب (جنوب إفريقيا)", "Paramount Group"),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-heritage-sites", "architecture", "medium",
        "كم تقدر تذكر مساجد وكنائس ومبانٍ تراثية شهيرة في غرب وشرق وجنوب إفريقيا؟",
        [
            ("جامع جينيه الكبير (مالي)", "Great Mosque of Djenne", ["مسجد جينيه"]),
            ("مسجد سنكوري في تمبكتو (مالي)", "Sankore Madrasah", ["مسجد سنكوري"]),
            ("مسجد لارابانغا الطيني (غانا)", "Larabanga Mosque", ["لارابانغا"]),
            ("كنيسة بيت غيورغيس الصخرية في لاليبيلا (إثيوبيا)", "Church of Saint George Lalibela", ["لاليبيلا"]),
            ("قصر السلطان في زنجبار - بيت العجائب (تنزانيا)", "House of Wonders", ["بيت العجائب"]),
            ("قلعة يسوع في مومباسا (كينيا)", "Fort Jesus", ["قلعة يسوع"]),
            ("قلعة إلمينا التاريخية (غانا)", "Elmina Castle", ["قلعة إلمينا"]),
            ("آثار زيمبابوي العظمى (زيمبابوي)", "Great Zimbabwe", ["زيمبابوي العظمى"]),
            ("مبنى الاتحاد في بريتوريا (جنوب إفريقيا)", "Union Buildings", ["بريتوريا"]),
            ("المسرح الوطني في لاغوس (نيجيريا)", "National Arts Theatre Nigeria", ["لاغوس"]),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-islands-falls", "famous-landmarks", "easy",
        "كم تقدر تذكر جزراً وبحيرات وشلالات ومعالم طبيعية بارزة في قارة إفريقيا؟",
        [
            ("بحيرة فيكتوريا", "Lake Victoria"), ("بحيرة تنجانيقا", "Lake Tanganyika"),
            ("بحيرة توركانا (كينيا)", "Lake Turkana"), ("بحيرة كيفو (رواندا والكونغو)", "Lake Kivu"),
            ("شلالات فيكتوريا (زامبيا وزيمبابوي)", "Victoria Falls"), ("شلالات مورشيسون (أوغندا)", "Murchison Falls"),
            ("شلالات توغيلا (جنوب إفريقيا)", "Tugela Falls"), ("جزيرة زنجبار (تنزانيا)", "Zanzibar"),
            ("جزيرة مدغشقر", "Madagascar"), ("جزيرة روبن آيلاند (جنوب إفريقيا)", "Robben Island"),
            ("جبال دراكنزبرغ (جنوب إفريقيا وليسوتو)", "Drakensberg"), ("حديقة إيتوشا الوطنية (ناميبيا)", "Etosha National Park"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-books-africa-poets-scholars", "books-literature", "medium",
        "كم تقدر تذكر مفكرين وشعراء ومؤرخين وكتّاب مقالات بارزين في قارة إفريقيا؟",
        [
            ("ليوبولد سيدار سنغور (السنغال)", "Leopold Sedar Senghor"), ("أحمادو همباطي با (مالي)", "Amadou Hampate Ba"),
            ("الشيخ أنتا ديوب (السنغال)", "Cheikh Anta Diop"), ("بسي هييد (جنوب إفريقيا وبوتسوانا)", "Bessie Head"),
            ("سول بلاتجي (جنوب إفريقيا)", "Sol Plaatje"), ("ميريام تلالي (جنوب إفريقيا)", "Miriam Tlali"),
            ("بوخوسيتا إميشيتا (نيجيريا)", "Buchi Emecheta"), ("بن أوكري (نيجيريا)", "Ben Okri"),
            ("أما آتا أيدو (غانا)", "Ama Ata Aidoo"), ("نور الدين فرح (الصومال)", "Nuruddin Farah"),
            ("ميا كوتو (موزمبيق)", "Mia Couto"), ("تسي تسي دانغاريمبغا (زيمبابوي)", "Tsitsi Dangarembga"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-business-africa-airports-ports", "business-economy", "medium",
        "كم تقدر تذكر مطارات وموانئ ومراكز تجارية كبرى في قارة إفريقيا؟",
        [
            ("مطار جوهانسبرغ أو آر تامبو (جنوب إفريقيا)", "OR Tambo International Airport"),
            ("مطار بولي أديس أبابا (إثيوبيا)", "Bole International Airport"),
            ("مطار جومو كينياتا نيروبي (كينيا)", "Jomo Kenyatta International Airport"),
            ("مطار محمد الخامس الدار البيضاء (المغرب)", "Mohammed V International Airport"),
            ("مطار القاهرة الدولي (مصر)", "Cairo International Airport"),
            ("مطار مورتالا محمد لاغوس (نيجيريا)", "Murtala Muhammed International Airport"),
            ("ميناء طنجة المتوسط (المغرب)", "Tanger Med"),
            ("ميناء ديربان (جنوب إفريقيا)", "Port of Durban"),
            ("ميناء مومباسا (كينيا)", "Port of Mombasa"),
            ("ميناء لاغوس / أبابا (نيجيريا)", "Port of Lagos"),
            ("مطار تونس قرطاج الدولي (تونس)", "Tunis-Carthage International Airport"),
            ("ميناء داكار (السنغال)", "Port of Dakar"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # FINAL ZERO-FLAG & DEPTH BOOSTS (Africa 8 categories + Thin domains)
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-history-africa-ancient-cities", "history", "medium",
        "كم تقدر تذكر مدناً وممالك أثرية وتجارية قديمة في قارة إفريقيا؟",
        [
            ("تمبكتو (مالي)", "Timbuktu"), ("غاو (مالي)", "Gao"), ("جنّيه (مالي)", "Djenne"),
            ("أكسوم (إثيوبيا)", "Axum"), ("مرَوي (السودان)", "Meroe"), ("نبتة (السودان)", "Napata"),
            ("قرطاج (تونس)", "Carthage"), ("سجلماسة (المغرب)", "Sijilmasa"),
            ("كانو (نيجيريا)", "Kano"), ("إيفي (نيجيريا)", "Ife"), ("بنين سيتي (نيجيريا)", "Benin City"),
            ("كلوة كيسواني (تنزانيا)", "Kilwa Kisiwani"), ("لامو (كينيا)", "Lamu"), ("زيمبابوي العظمى", "Great Zimbabwe"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-movies-africa-countries-hubs", "movies-series", "easy",
        "كم تقدر تذكر ممثلين ومخرجين عالميين من أصول أو جنسيات إفريقية؟",
        [
            ("تشارليز ثيرون (جنوب إفريقيا)", "Charlize Theron"), ("لوبيتا نيونغو (كينيا)", "Lupita Nyong'o"),
            ("شيواتال إيجيوفور (نيجيريا والمملكة المتحدة)", "Chiwetel Ejiofor"), ("دجيمون هونسو (بنين)", "Djimon Hounsou"),
            ("دانيا غوريرا (زيمبابوي)", "Danai Gurira"), ("جون بوييغا (نيجيريا والمملكة المتحدة)", "John Boyega"),
            ("عمر سي (السنغال وفرنسا)", "Omar Sy"), ("رامي يوسف (مصر)", "Ramy Youssef"),
            ("خالد النبوي (مصر)", "Khaled El Nabawy"), ("هند صبري (تونس)", "Hend Sabry"),
            ("ظافر العابدين (تونس)", "Dhafer L'Abidine"), ("إدريس إلبا (سيراليون وغانا)", "Idris Elba"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-movies-africa-recent", "movies-series", "hard",
        "كم تقدر تذكر مسلسلات وأفلاماً معاصرة بارزة من إنتاج إفريقي (نيجيريا وجنوب إفريقيا ومصر وتونس والمغرب)؟",
        [
            ("بلود أند ووتر (جنوب إفريقيا)", "Blood & Water"), ("كوين سونو (جنوب إفريقيا)", "Queen Sono"),
            ("كينغ أوف بويز (نيجيريا)", "King of Boys"), ("الزفاف (The Wedding Party - نيجيريا)", "The Wedding Party"),
            ("أنابوليس / أنيكولابو (نيجيريا)", "Anikulapo"), ("أربعة بنات / بنات ألفة (تونس)", "Four Daughters"),
            ("الرهان / نوبة (تونس)", "Nouba"), ("الحشاشين / الاختيار (مصر)", "El Ekhteyar"),
            ("ما وراء الطبيعة (مصر)", "Paranormal"), ("أرض الخوف (مصر)", "Land of Fear"),
            ("يا خيل الله (المغرب)", "Horses of God"), ("الزنقة 30 / كازانغرا (المغرب)", "Casanegra"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-music-africa-instruments-styles", "music", "medium",
        "كم تقدر تذكر آلات موسيقية تقليدية وأنواعاً غنائية من قارة إفريقيا؟",
        [
            ("آلة الكورا (غرب إفريقيا)", "Kora"), ("آلة الدجمبي (غرب إفريقيا)", "Djembe"),
            ("آلة المبيرا / كاليمبا (زيمبابوي وشرق إفريقيا)", "Mbira"), ("آلة البالافون (غرب إفريقيا)", "Balafon"),
            ("التوكينغ درام / الطبل الناطق (نيجيريا)", "Talking drum"), ("العود العربي والإفريقي", "Oud"),
            ("آلة الكراَر والماسنكو (إثيوبيا)", "Krar"), ("أفروبيتس (نيجيريا وغانا)", "Afrobeats"),
            ("الهاي لايف (غانا)", "Highlife"), ("السوكوس والرومبا الكونغولية", "Soukous"),
            ("أمابيانو وكوايتو (جنوب إفريقيا)", "Amapiano"), ("الطرب والراي والمالوف", "Malouf"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-music-africa-global-hits", "music", "easy",
        "كم تقدر تذكر مغنين وفرقاً موسيقية حائزين على جوائز قارية أو غرامي من إفريقيا؟",
        [
            ("تايلا (جنوب إفريقيا - غرامي)", "Tyla"), ("ريمّا (نيجيريا)", "Rema"),
            ("تيمز (نيجيريا - غرامي)", "Tems"), ("أساكي (نيجيريا)", "Asake"),
            ("أيا ناكامورا (مالي وفرنسا)", "Aya Nakamura"), ("بلاك كوفي (جنوب إفريقيا - غرامي)", "Black Coffee"),
            ("ليدي سميث بلاك مامبازو (جنوب إفريقيا)", "Ladysmith Black Mambazo"), ("سوتي سول (كينيا)", "Sauti Sol"),
            ("دايموند بلاتنمز (تنزانيا)", "Diamond Platnumz"), ("فالي إيبوبا (الكونغو الديمقراطية)", "Fally Ipupa"),
            ("عمرو دياب (مصر)", "Amr Diab"), ("فيروز / بلطي (تونس)", "Balti"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-books-africa-global-prizes", "books-literature", "easy",
        "كم تقدر تذكر كتّاباً وأدباء من إفريقيا حصدوا جوائز عالمية مثل نوبل أو بوكر؟",
        [
            ("وول سوينكا (نيجيريا - نوبل)", "Wole Soyinka"), ("نجيب محفوظ (مصر - نوبل)", "Naguib Mahfouz"),
            ("نادين غورديمير (جنوب إفريقيا - نوبل)", "Nadine Gordimer"), ("جي إم كويتزي (جنوب إفريقيا - نوبل)", "J. M. Coetzee"),
            ("عبد الرزاق قرنح (تنزانيا - نوبل)", "Abdulrazak Gurnah"), ("بن أوكري (نيجيريا - بوكر)", "Ben Okri"),
            ("دامون غالغوت (جنوب إفريقيا - بوكر)", "Damon Galgut"), ("ألبير كامو (الجزائر المولد - نوبل)", "Albert Camus"),
            ("الطاهر بن جلون (المغرب - غونكور)", "Tahar Ben Jelloun"), ("أمين معلوف", "Amin Maalouf"),
            ("جوخة الحارثي / رجاء عالم / الحبيب السالمي (تونس)", "Habib Selmi"), ("محمد مبوغار سار (السنغال - غونكور)", "Mohamed Mbougar Sarr"),
        ],
        ["NOBEL_API", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-art-africa-textiles-crafts", "art-painting", "medium",
        "كم تقدر تذكر فنون نسيج وخزف وزخرفة تقليدية في قارة إفريقيا؟",
        [
            ("نسيج الكينتي (غانا)", "Kente cloth"), ("قماش المود / بوغولانفيني (مالي)", "Bogolanfini"),
            ("نسيج الشوكا الماساي (كينيا وتنزانيا)", "Shuka cloth"), ("الزليج الفاسي والفسيفساء المغاربية", "Zellige"),
            ("فخار سيجنان (تونس - تراث اليونسكو)", "Pottery skills of the women of Sejnane"),
            ("المرقوم والكليم القيرواني (تونس)", "Margoum"), ("نقش الحناء الإفريقي والعربي", "Henna art"),
            ("خرز الزولو والنديبيلي (جنوب إفريقيا)", "Ndebele beadwork"), ("نسيج كاساي المخملي (الكونغو)", "Kuba textiles"),
            ("النحاس والخشب المزخرف في نيجيريا وإثيوبيا", "African wood carving"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-art-africa-museums-cultural", "art-painting", "easy",
        "كم تقدر تذكر متاحف ومؤسسات فنية وثقافية كبرى في قارة إفريقيا؟",
        [
            ("المتحف المصري بالتحرير (القاهرة)", "Egyptian Museum"), ("المتحف المصري الكبير (الجيزة)", "Grand Egyptian Museum"),
            ("متحف الحضارة المصرية القومي", "NMEC"), ("متحف باردو الوطني (تونس)", "Bardo National Museum"),
            ("متحف قرطاج الوطني (تونس)", "Carthage National Museum"), ("متحف محمد السادس للفن الحديث (الرباط)", "MMVI Rabat"),
            ("متحف زيتز للفن المعاصر الإفريقي (كيب تاون)", "Zeitz MOCAA"), ("متحف الحضارات السوداء (داكار)", "Museum of Black Civilizations"),
            ("المتحف الوطني الإثيوبي (أديس أبابا)", "National Museum of Ethiopia"), ("متحف نيروبي الوطني (كينيا)", "Nairobi National Museum"),
            ("المتحف الوطني النيجيري (لاغوس)", "Nigerian National Museum"), ("متحف الأبارتايد (جوهانسبرغ)", "Apartheid Museum"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-bus-africa-brands", "business-economy", "easy",
        "كم تقدر تذكر عملات ومناطق تجارية ومؤسسات مالية رائدة في قارة إفريقيا؟",
        [
            ("البنك المركزي التونسي", "Central Bank of Tunisia"), ("البنك المركزي المصري", "Central Bank of Egypt"),
            ("بنك المغرب", "Bank Al-Maghrib"), ("بنك الاحتياطي الجنوب إفريقي", "South African Reserve Bank"),
            ("البنك المركزي النيجيري", "Central Bank of Nigeria"), ("البنك المركزي الكيني", "Central Bank of Kenya"),
            ("بنك التنمية لغرب إفريقيا (BOAD)", "BOAD"), ("بنك التصدير والاستيراد الإفريقي (Afreximbank)", "Afreximbank"),
            ("الكوميسا (COMESA)", "COMESA"), ("مجموعة الاتحاد المغاربي", "Arab Maghreb Union"),
            ("بورصة نيروبي للأوراق المالية", "Nairobi Securities Exchange"), ("بورصة تونس للأوراق المالية", "Bourse de Tunis"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-dams-rail-bridges", "architecture", "hard",
        "كم تقدر تذكر جسوراً وسدوداً وخطوط قطارات سريعة كبرى في قارة إفريقيا؟",
        [
            ("السد العالي بأسوان (مصر)", "Aswan High Dam"), ("سد النهضة الإثيوبي", "GERD"),
            ("سد كاريبا (زامبيا وزيمبابوي)", "Kariba Dam"), ("سد أكوسومبو (غانا)", "Akosombo Dam"),
            ("القطار الفائق السرعة البراق (المغرب)", "Al Boraq"), ("قطار غاوتراين (جنوب إفريقيا)", "Gautrain"),
            ("سكة حديد مومباسا - نيروبي (كينيا)", "Mombasa-Nairobi SGR"), ("سكة حديد أديس أبابا - جيبوتي", "Addis Ababa-Djibouti Railway"),
            ("جسر بنزرت المتحرك (تونس)", "Bizerte Bridge"), ("جسر أكتو / 6 أكتوبر (القاهرة)", "6th of October Bridge"),
            ("جسر ليكي - إيكوي المعلق (لاغوس)", "Lekki-Ikoyi Link Bridge"), ("جسر نيلسون مانديلا (جوهانسبرغ)", "Nelson Mandela Bridge"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-palaces-citadels", "architecture", "medium",
        "كم تقدر تذكر قصوراً وحصوناً وقلاعاً تاريخية في قارة إفريقيا؟",
        [
            ("قلعة صلاح الدين الأيوبي (القاهرة)", "Cairo Citadel"), ("قلعة قايتباي (الإسكندرية)", "Citadel of Qaitbay"),
            ("قصر البديع وقصر الباهية (مراكش)", "Bahia Palace"), ("قصبة الأوداية (الرباط)", "Kasbah of the Udayas"),
            ("قصر باردو ودار حسين (تونس)", "Bardo Palace"), ("رباط سوسة ورباط المنستير (تونس)", "Ribat of Sousse"),
            ("قصبة الجزائر العتيقة", "Casbah of Algiers"), ("قلاع غوندار الملكية (إثيوبيا)", "Fasil Ghebbi"),
            ("قصور أبومي الملكية (بنين)", "Royal Palaces of Abomey"), ("حصن كيب كوست (غانا)", "Cape Coast Castle"),
            ("قلعة الرجاء الصالح (كيب تاون)", "Castle of Good Hope"), ("قلعة يسوع (مومباسا)", "Fort Jesus"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-deserts-mountains", "famous-landmarks", "medium",
        "كم تقدر تذكر صحارى وسلاسل جبلية وهضاباً كبرى في قارة إفريقيا؟",
        [
            ("الصحراء الكبرى", "Sahara"), ("صحراء ناميب (ناميبيا)", "Namib Desert"),
            ("صحراء كالاهاري (بوتسوانا وناميبيا)", "Kalahari Desert"), ("جبال أطلس (المغرب والجزائر وتونس)", "Atlas Mountains"),
            ("جبال كليمنجارو (تنزانيا)", "Mount Kilimanjaro"), ("جبل كينيا", "Mount Kenya"),
            ("جبال روينزوري (أوغندا والكونغو)", "Rwenzori Mountains"), ("هضبة الحبشة / المرتفعات الإثيوبية", "Ethiopian Highlands"),
            ("جبال الهقار وتاسيلي (الجزائر)", "Hoggar Mountains"), ("جبال تيبيستي (تشاد وليبيا)", "Tibesti Mountains"),
            ("وادي الصدع العظيم (شرق إفريقيا)", "East African Rift"), ("جبل توبقال (أعلى قمة بالمغرب العربي)", "Toubkal"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    # Thin conceptual categories boosts (non-geographic, clean educational depth)
    items.append(_pack(
        "glob-autotech-adas-ev", "automotive-technology", "medium",
        "كم تقدر تذكر مكونات وأنظمة قياس وشحن في السيارات الذكية والهجينة؟",
        [
            ("رادار الموجات المليمترية", "Millimeter-wave Radar"), ("مستشعرات الموجات فوق الصوتية", "Ultrasonic Sensors"),
            ("نظام التعرف على المشاة والدراجات", "Pedestrian Detection"), ("مثبت المسافة في الازدحام (Traffic Jam Assist)", "Traffic Jam Assist"),
            ("نظام الركن الذاتي التلقائي", "Automatic Parking"), ("الشحن العكسي للسيارة (V2L / V2G)", "Vehicle-to-Load"),
            ("ناقل الحركة التتابعي بالمقابض (Paddle Shifters)", "Paddle Shifters"), ("منصة البطارية المدمجة بالهيكل (Skateboard)", "Skateboard Chassis"),
            ("المرايا الرقمية بالكاميرات", "Digital Side Mirrors"), ("مكابح اليد الكهربائية (EPB)", "Electronic Parking Brake"),
            ("شاشة العدادات الرقمية الكاملة", "Digital Instrument Cluster"), ("نظام تعليق هيدروليكي متكيف", "Active Body Control"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-eng-fuels-induction", "engines-mechanical", "medium",
        "كم تقدر تذكر أنواع سوائل وزيوت ومكونات حقن وهواء في ميكانيك السيارات؟",
        [
            ("زيت المحرك (10W-40 / 5W-30)", "Engine Oil"), ("زيت القير (ATF / MTF)", "Transmission Fluid"),
            ("زيت الفرامل (DOT 4)", "Brake Fluid"), ("سائل التبريد (الأنتيفريز)", "Antifreeze Coolant"),
            ("زيت الدريكسيون الهيدروليكي", "Power Steering Fluid"), ("المبرد البيني (الإنتركولر)", "Intercooler"),
            ("صمام التفريغ (Blow-off Valve / Wastegate)", "Wastegate"), ("الكربراتير الكلاسيكي", "Carburetor"),
            ("نظام الحقن المباشر للوقود (GDI)", "Gasoline Direct Injection"), ("فلتر الزيت", "Oil Filter"),
            ("شاحن التوربو المزدوج (Twin-Turbo)", "Twin-Turbo"), ("عمود التوازن", "Balance Shaft"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-prof-arts-science-maritime", "professions", "medium",
        "كم تقدر تذكر مهناً علمية وبحثية وبحرية وطيران؟",
        [
            ("عالم فيزياء", "Physicist"), ("عالم كيمياء", "Chemist"), ("عالم أحياء", "Biologist"),
            ("عالم فلك", "Astronomer"), ("عالم جيولوجيا", "Geologist"), ("عالم رياضيات", "Mathematician"),
            ("عالم آثار", "Archaeologist"), ("قبطان سفينة", "Ship Captain"), ("طيار مدني", "Commercial Pilot"),
            ("مراقب جوي", "Air Traffic Controller"), ("مضيف طيران", "Flight Attendant"), ("رائد فضاء", "Astronaut"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cooking-sauces-dairy-global", "cooking-recipes", "medium",
        "كم تقدر تذكر صلصات وتتبيلات ومشتقات ألبان مشهورة في الطبخ العالمي؟",
        [
            ("البشاميل", "Bechamel sauce"), ("صلصة الطماطم (المارينارا)", "Marinara"), ("صلصة البيستو", "Pesto"),
            ("المايونيز", "Mayonnaise"), ("صلصة الصويا", "Soy sauce"), ("الهريسة التونسية", "Harissa"),
            ("الشرمولة المغاربية", "Chermoula"), ("التشيميتشوري الأرجنتيني", "Chimichurri"),
            ("صلصة الترياكي اليابانية", "Teriyaki"), ("التزاتزيكي باللبن والخيار", "Tzatziki"),
            ("السمن البلدي", "Ghee"), ("جبنة الموزاريلا", "Mozzarella"), ("جبنة البارميزان", "Parmesan"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # Sub-Saharan African + South American + Oceania balance additions (0-flag target)
    items.append(_pack(
        "glob-bus-africa-telecoms-tech", "business-economy", "medium",
        "كم تقدر تذكر شركات اتصالات وطيران وبنوكاً كبرى في إفريقيا جنوب الصحراء؟",
        [
            ("سفاري كوم (كينيا)", "Safaricom"), ("مجموعة إم تي إن (جنوب إفريقيا)", "MTN Group"),
            ("فوداكوم (جنوب إفريقيا)", "Vodacom"), ("الخطوط الجوية الإثيوبية", "Ethiopian Airlines"),
            ("الخطوط الجوية الكينية", "Kenya Airways"), ("الخطوط الجوية الجنوب إفريقية", "South African Airways"),
            ("إير بيس النيجيرية", "Air Peace"), ("رواند إير (رواندا)", "RwandAir"),
            ("ستاندرد بنك (جنوب إفريقيا)", "Standard Bank"), ("إيكوبانك (غرب إفريقيا)", "Ecobank"),
            ("أكسيس بنك (نيجيريا)", "Access Bank"), ("مجموعة دانغوتي (نيجيريا)", "Dangote Group"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-bus-africa-minerals-energy", "business-economy", "hard",
        "كم تقدر تذكر موارداً ومؤسسات اقتصادية وصناعية استراتيجية في إفريقيا جنوب الصحراء؟",
        [
            ("الذهب الجنوب إفريقي والغاني", "Gold mining Africa"), ("الألماس في بوتسوانا وناميبيا", "Diamond mining Botswana"),
            ("النحاس في زامبيا والكونغو", "Copperbelt"), ("الكوبالت في الكونغو الديمقراطية", "Cobalt mining"),
            ("الكاكاو في ساحل العاج وغانا", "Cocoa production"), ("البن الإثيوبي والكيني", "Coffee production"),
            ("اليورانيوم في النيجر وناميبيا", "Uranium mining"), ("البلاتين في جنوب إفريقيا وزيمبابوي", "Platinum mining"),
            ("النفط والغاز في نيجيريا وأنغولا", "Oil industry Nigeria Angola"), ("ميناء مومباسا (كينيا)", "Port of Mombasa"),
            ("ميناء ديربان (جنوب إفريقيا)", "Port of Durban"), ("بورصة جوهانسبرغ (JSE)", "JSE"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-gk-africa-facts", "general-knowledge", "easy",
        "كم تقدر تذكر مدناً عواصم ومراكز اقتصادية كبرى في إفريقيا جنوب الصحراء؟",
        [
            ("نيروبي (كينيا)", "Nairobi"), ("أديس أبابا (إثيوبيا)", "Addis Ababa"),
            ("لاغوس (نيجيريا)", "Lagos"), ("أبوجا (نيجيريا)", "Abuja"),
            ("جوهانسبرغ (جنوب إفريقيا)", "Johannesburg"), ("كيب تاون (جنوب إفريقيا)", "Cape Town"),
            ("داكار (السنغال)", "Dakar"), ("أكرا (غانا)", "Accra"),
            ("كمبالا (أوغندا)", "Kampala"), ("دار السلام (تنزانيا)", "Dar es Salaam"),
            ("كيغالي (رواندا)", "Kigali"), ("أبيدجان (ساحل العاج)", "Abidjan"),
            ("لواندا (أنغولا)", "Luanda"), ("كينشاسا (الكونغو الديمقراطية)", "Kinshasa"),
        ],
        ["REST_COUNTRIES"],
    ))

    items.append(_pack(
        "glob-history-africa-decolonization", "history", "medium",
        "كم تقدر تذكر دولاً في إفريقيا جنوب الصحراء نالت استقلالها بين عامي 1957 و1965؟",
        [
            ("غانا (1957)", "Ghana"), ("غينيا (1958)", "Guinea"), ("نيجيريا (1960)", "Nigeria"),
            ("السنغال (1960)", "Senegal"), ("مالي (1960)", "Mali"), ("الكاميرون (1960)", "Cameroon"),
            ("ساحل العاج (1960)", "Ivory Coast"), ("مدغشقر (1960)", "Madagascar"),
            ("الكونغو الديمقراطية (1960)", "DR Congo"), ("تنزانيا (1961/1964)", "Tanzania"),
            ("أوغندا (1962)", "Uganda"), ("كينيا (1963)", "Kenya"), ("زامبيا (1964)", "Zambia"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-movies-africa-festivals-actors", "movies-series", "medium",
        "كم تقدر تذكر أفلاماً ومسلسلات ومخرجات ومخرجين مشهورين من إفريقيا جنوب الصحراء؟",
        [
            ("أوسمان سيمبين (السنغال)", "Ousmane Sembene"), ("جبريل ديوب مامبيتي (السنغال)", "Djibril Diop Mambety"),
            ("ماتي ديوب (السنغال)", "Mati Diop"), ("سليمان سيسي (مالي)", "Souleymane Cisse"),
            ("إدريسا ويدراوغو (بوركينا فاسو)", "Idrissa Ouedraogo"), ("غاستون كابوري (بوركينا فاسو)", "Gaston Kabore"),
            ("أبدرحمان سيساكو", "Abderrahmane Sissako"), ("وانوري كاهيو (كينيا)", "Wanuri Kahiu"),
            ("كونلي أفوليان (نيجيريا)", "Kunle Afolayan"), ("موزيس إينوانغ (نيجيريا)", "Moses Inwang"),
            ("نيل بلومكامب (جنوب إفريقيا)", "Neill Blomkamp"), ("غافين هود (جنوب إفريقيا)", "Gavin Hood"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-stadiums-towers", "architecture", "easy",
        "كم تقدر تذكر ملاعب ومبانٍ ومرافق كبرى في إفريقيا جنوب الصحراء؟",
        [
            ("ملعب سوكر سيتي / إف إن بي (جوهانسبرغ)", "FNB Stadium"), ("ملعب كيب تاون (جنوب إفريقيا)", "Cape Town Stadium"),
            ("ملعب موي الدولي كاساراني (نيروبي)", "Kasarani Stadium"), ("ملعب بنجامين مكابا (دار السلام)", "Benjamin Mkapa Stadium"),
            ("ملعب عبد الله واد (السنغال)", "Diamniadio Olympic Stadium"), ("ملعب أبيمبي / بول بيا (الكاميرون)", "Olembe Stadium"),
            ("ملعب الشهداء (كينشاسا)", "Stade des Martyrs"), ("ملعب موشوبود أبيولا الوطني (أبوجا)", "Moshood Abiola National Stadium"),
            ("برج كارلتون (جوهانسبرغ)", "Carlton Centre"), ("برج بريتانيا / كي آي سي سي (نيروبي)", "KICC Nairobi"),
            ("مركز التجارة التجارية في أديس أبابا", "Commercial Bank of Ethiopia HQ"), ("قصر الشعب في كينشاسا", "Palais du Peuple"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-monuments-unesco", "architecture", "hard",
        "كم تقدر تذكر معالم دينية وقصوراً وحصوناً حجرية وطينية في إفريقيا جنوب الصحراء؟",
        [
            ("جامع جينيه الكبير (مالي)", "Great Mosque of Djenne"), ("جامع سنكوري (تمبكتو)", "Sankore"),
            ("كنائس لاليبيلا (إثيوبيا)", "Lalibela"), ("قلعة إلمينا (غانا)", "Elmina Castle"),
            ("حصن كيب كوست (غانا)", "Cape Coast Castle"), ("قلعة يسوع (مومباسا)", "Fort Jesus"),
            ("أسوار زيمبابوي العظمى", "Great Zimbabwe"), ("قلاع غوندار (إثيوبيا)", "Fasil Ghebbi"),
            ("قصور أبومي (بنين)", "Abomey"), ("مدينة لامو القديمة (كينيا)", "Lamu"),
            ("جزيرة غوريه (السنغال)", "Goree"), ("جزيرة موزمبيق التاريخية", "Island of Mozambique"),
        ],
        ["UNESCO"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-rivers-valleys", "famous-landmarks", "easy",
        "كم تقدر تذكر أنهاراً وشلالات وبحيرات كبرى في إفريقيا جنوب الصحراء؟",
        [
            ("نهر الكونغو", "Congo River"), ("نهر النيجر", "Niger River"),
            ("نهر الزامبيزي", "Zambezi River"), ("نهر الليمبوبو", "Limpopo River"),
            ("نهر الأورانج", "Orange River"), ("نهر السنغال", "Senegal River"),
            ("بحيرة فيكتوريا", "Lake Victoria"), ("بحيرة تنجانيقا", "Lake Tanganyika"),
            ("بحيرة ملاوي", "Lake Malawi"), ("بحيرة تشاد", "Lake Chad"),
            ("شلالات فيكتوريا", "Victoria Falls"), ("شلالات توغيلا", "Tugela Falls"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-biosphere", "famous-landmarks", "medium",
        "كم تقدر تذكر محميات طبيعية ومتنزهات وطنية شهيرة في إفريقيا جنوب الصحراء؟",
        [
            ("منتزه سيرينغيتي (تنزانيا)", "Serengeti"), ("محمية ماساي مارا (كينيا)", "Maasai Mara"),
            ("منتزه كروجر (جنوب إفريقيا)", "Kruger National Park"), ("دلتا أوكافانغو (بوتسوانا)", "Okavango Delta"),
            ("فوهة نجورونجورو (تنزانيا)", "Ngorongoro"), ("منتزه أمبوسيلي (كينيا)", "Amboseli"),
            ("منتزه تسافو (كينيا)", "Tsavo"), ("منتزه إيتوشا (ناميبيا)", "Etosha"),
            ("منتزه بويندي (أوغندا)", "Bwindi"), ("منتزه فيرونغا (الكونغو الديمقراطية)", "Virunga"),
            ("غابة تاي (ساحل العاج)", "Tai National Park"), ("جزر سيشل - فالي دي ماي", "Vallee de Mai"),
        ],
        ["UNESCO"],
    ))

    # South America & Oceania expansion (lifts t_geo quota across the board)
    items.append(_pack(
        "glob-sa-unesco-landmarks", "famous-landmarks", "easy",
        "كم تقدر تذكر معالم طبيعية وتراثية عالمية في أمريكا الجنوبية؟",
        [
            ("ماتشو بيتشو (بيرو)", "Machu Picchu"), ("غابات الأمازون (البرازيل وبيرو)", "Amazon Rainforest"),
            ("شلالات إجوازو (الأرجنتين والبرازيل)", "Iguazu Falls"), ("تمثال المسيح الفادي (البرازيل)", "Christ the Redeemer"),
            ("جزر غالاباغوس (الإكوادور)", "Galapagos Islands"), ("بحيرة تيتيكاكا (بيرو وبوليفيا)", "Lake Titicaca"),
            ("سالار دي أويوني (بوليفيا)", "Salar de Uyuni"), ("حديقة توريس ديل بايني (تشيلي)", "Torres del Paine"),
            ("نهر بيرييتو مورينو الجليدي (الأرجنتين)", "Perito Moreno Glacier"), ("جزيرة الفصح رابا نوي (تشيلي)", "Easter Island"),
            ("مدينة قرطاجنة المسورة (كولومبيا)", "Cartagena Colombia"), ("شلالات آنجل (فنزويلا)", "Angel Falls"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-writers-nobel", "books-literature", "medium",
        "كم تقدر تذكر كتّاباً وشعراء بارزين من أمريكا الجنوبية؟",
        [
            ("غابرييل غارسيا ماركيز (كولومبيا - نوبل)", "Gabriel Garcia Marquez"),
            ("بابلو نيرودا (تشيلي - نوبل)", "Pablo Neruda"),
            ("غابرييلا ميسترال (تشيلي - نوبل)", "Gabriela Mistral"),
            ("ماريو فارغاس يوسا (بيرو - نوبل)", "Mario Vargas Llosa"),
            ("خورخي لويس بورخيس (الأرجنتين)", "Jorge Luis Borges"),
            ("باولو كويلو (البرازيل)", "Paulo Coelho"),
            ("إيزابيل الليندي (تشيلي)", "Isabel Allende"),
            ("جورجي أمادو (البرازيل)", "Jorge Amado"),
            ("خوليو كورتاثر (الأرجنتين)", "Julio Cortazar"),
            ("ماشادو دي أسيس (البرازيل)", "Machado de Assis"),
            ("أوكتافيو باث / إدواردو غاليانو (أوروغواي)", "Eduardo Galeano"),
            ("روبيرتو بولانيو (تشيلي)", "Roberto Bolano"),
        ],
        ["NOBEL_API", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-football-stadiums", "olympic-games", "medium",
        "كم تقدر تذكر ملاعب رياضية شهيرة في قارة أمريكا الجنوبية؟",
        [
            ("ملعب ماراكانا (البرازيل)", "Maracana"), ("ملعب لا بومبونيرا (الأرجنتين)", "La Bombonera"),
            ("ملعب المونومنتال (بوينس آيرس)", "Estadio Monumental"), ("ملعب سنتيناريو (أوروغواي)", "Estadio Centenario"),
            ("ملعب مورومبي (ساو باولو)", "Morumbi"), ("ملعب أرينا كورينثيانز (البرازيل)", "Arena Corinthians"),
            ("ملعب مينيراو (البرازيل)", "Mineirao"), ("ملعب ماني غارينشا (برازيليا)", "Mane Garrincha"),
            ("الملعب الوطني في سانتياغو (تشيلي)", "Estadio Nacional Chile"), ("ملعب ميتروبوليتانو (بارانكيا، كولومبيا)", "Estadio Metropolitano"),
            ("ملعب مونيومنتال ليما (بيرو)", "Estadio Monumental Peru"), ("ملعب كاسا بلانكا (كيتو)", "Estadio Rodrigo Paz Delgado"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-oceania-landmarks-parks", "famous-landmarks", "medium",
        "كم تقدر تذكر معالم طبيعية وحدائق ومبانٍ شهيرة في أستراليا ونيوزيلندا وأوقيانوسيا؟",
        [
            ("دار أوبرا سيدني (أستراليا)", "Sydney Opera House"), ("جسر ميناء سيدني", "Sydney Harbour Bridge"),
            ("الحاجز المرجاني العظيم (أستراليا)", "Great Barrier Reef"), ("صخرة أولورو (أستراليا)", "Uluru"),
            ("الجبال الزرقاء (أستراليا)", "Blue Mountains"), ("الاثنا عشر رسولاً - طريق المحيط العظيم (أستراليا)", "Twelve Apostles"),
            ("ميلفورد ساوند (نيوزيلندا)", "Milford Sound"), ("جبل كوك أوراكي (نيوزيلندا)", "Aoraki Mount Cook"),
            ("برج السماء أوكلاند (نيوزيلندا)", "Sky Tower Auckland"), ("كهوف وايتومو المضيئة (نيوزيلندا)", "Waitomo Caves"),
            ("جزر بورا بورا وتاهيتي (بولينيزيا)", "Bora Bora"), ("ممر كوكودا (بابوا غينيا الجديدة)", "Kokoda Track"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-bus-africa-cities-hubs", "business-economy", "medium",
        "كم تقدر تذكر مدناً ومناطق مالية وصناعية كبرى في إفريقيا جنوب الصحراء؟",
        [
            ("ساندتون في جوهانسبرغ (جنوب إفريقيا)", "Sandton"), ("ديربان (جنوب إفريقيا)", "Durban"),
            ("نيروبي (كينيا)", "Nairobi"), ("أديس أبابا (إثيوبيا)", "Addis Ababa"),
            ("لاغوس (نيجيريا)", "Lagos"), ("أكرا (غانا)", "Accra"),
            ("أبيدجان (ساحل العاج)", "Abidjan"), ("داكار (السنغال)", "Dakar"),
            ("كيغالي (رواندا)", "Kigali"), ("بورت لويس (موريشيوس)", "Port Louis"),
            ("غابورون (بوتسوانا)", "Gaborone"), ("مابوتو (موزمبيق)", "Maputo"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-arch-africa-universities-libraries", "architecture", "medium",
        "كم تقدر تذكر جامعات ومكتبات ومتاحف حديثة وعتيقة بارزة في إفريقيا جنوب الصحراء؟",
        [
            ("جامعة كيب تاون (جنوب إفريقيا)", "University of Cape Town"), ("جامعة ويتواترسراند (جنوب إفريقيا)", "University of the Witwatersrand"),
            ("جامعة ماكيريري (أوغندا)", "Makerere University"), ("جامعة نيروبي (كينيا)", "University of Nairobi"),
            ("جامعة إبادان (نيجيريا)", "University of Ibadan"), ("جامعة غانا (أكرا)", "University of Ghana"),
            ("جامعة الشيخ أنتا ديوب (داكار)", "Cheikh Anta Diop University"), ("جامعة أديس أبابا (إثيوبيا)", "Addis Ababa University"),
            ("مكتبة معهد أحمد بابا في تمبكتو (مالي)", "Ahmed Baba Institute"), ("متحف الحضارات السوداء (السنغال)", "Museum of Black Civilizations"),
            ("المتحف الوطني الإثيوبي", "National Museum of Ethiopia"), ("متحف زيتز كيب تاون", "Zeitz MOCAA"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-volcanoes-canyons", "famous-landmarks", "hard",
        "كم تقدر تذكر جبالاً بركانية وأودية وشواطئ شهيرة في إفريقيا جنوب الصحراء؟",
        [
            ("جبل الكاميرون البركاني (الكاميرون)", "Mount Cameroon"), ("جبل إلغون (كينيا وأوغندا)", "Mount Elgon"),
            ("جبل ميرو (تنزانيا)", "Mount Meru"), ("بركان نيراغونغو (الكونغو الديمقراطية)", "Mount Nyiragongo"),
            ("إرتا آليه بحيرة الحمم البركانية (إثيوبيا)", "Erta Ale"), ("وادي نهر بلايد (جنوب إفريقيا)", "Blyde River Canyon"),
            ("وادي نهر فيش (ناميبيا)", "Fish River Canyon"), ("شاطئ دياني (كينيا)", "Diani Beach"),
            ("جزيرة غوري (السنغال)", "Goree Island"), ("كيب بوينت ورأس الرجاء الصالح (جنوب إفريقيا)", "Cape Point"),
            ("شلالات أوغرابيز (جنوب إفريقيا)", "Augrabies Falls"), ("شلالات بلو نايل (إثيوبيا)", "Blue Nile Falls"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-landmarks-africa-southern-islands", "famous-landmarks", "medium",
        "كم تقدر تذكر جزراً وموانئ وأرخبيلات إفريقية في المحيطين الهندي والأطلسي؟",
        [
            ("زنجبار (تنزانيا)", "Zanzibar"), ("مدغشقر", "Madagascar"), ("موريشيوس", "Mauritius"),
            ("سيشل (جزيرة ماهي وبراسلين)", "Seychelles"), ("الرأس الأخضر (كابو فيردي)", "Cape Verde"),
            ("ساو تومي وبرينسيبي", "Sao Tome and Principe"), ("جزيرة موزمبيق", "Island of Mozambique"),
            ("جزيرة روبن آيلاند (جنوب إفريقيا)", "Robben Island"), ("أرخبيل كيريمباس (موزمبيق)", "Quirimbas Islands"),
            ("جزر بيساغوس (غينيا بيساو)", "Bissagos Islands"), ("جزيرة بمبا (تنزانيا)", "Pemba Island"),
            ("جزيرة لامو (كينيا)", "Lamu Island"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-olympics-africa-venues-events", "olympic-games", "easy",
        "كم تقدر تذكر رياضات أولمبية تألقت فيها دول إفريقيا جنوب الصحراء بالميداليات (مثل الجري والملاكمة وكرة القدم)؟",
        [
            ("سباق الماراثون", "Marathon"), ("سباق 10000 متر", "10000 metres"),
            ("سباق 5000 متر", "5000 metres"), ("سباق 3000 متر موانع", "3000 metres steeplechase"),
            ("سباق 1500 متر", "1500 metres"), ("سباق 800 متر", "800 metres"),
            ("سباق 400 متر", "400 metres"), ("كرة القدم الأولمبية", "Olympic Football"),
            ("الملاكمة الأولمبية", "Olympic Boxing"), ("السباحة الأولمبية", "Olympic Swimming"),
            ("رمي الرمح", "Javelin throw"), ("الوثب الطويل والوثب الثلاثي", "Triple jump"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-olympics-africa-football-gold", "olympic-games", "medium",
        "كم تقدر تذكر منتخبات إفريقية جنوب الصحراء والمغرب العربي شاركت أو توجت بميداليات في كرة القدم الأولمبية وألعاب القوى؟",
        [
            ("نيجيريا (ذهبية 1996)", "Nigeria Olympic"), ("الكاميرون (ذهبية 2000)", "Cameroon Olympic"),
            ("غانا (برونزية 1992)", "Ghana Olympic"), ("زامبيا", "Zambia Olympic"),
            ("ساحل العاج", "Ivory Coast Olympic"), ("جنوب إفريقيا", "South Africa Olympic"),
            ("السنغال", "Senegal Olympic"), ("المغرب (برونزية 2024)", "Morocco Olympic"),
            ("مصر", "Egypt Olympic"), ("تونس", "Tunisia Olympic"),
            ("الجزائر", "Algeria Olympic"), ("كينيا وإثيوبيا", "Kenya Olympic"),
        ],
        ["FIFA_UEFA", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-history-civilizations", "history", "medium",
        "كم تقدر تذكر حضارات وممالك تاريخية قامت في قارة أمريكا الجنوبية قبل الحقبة الاستعمارية؟",
        [
            ("إمبراطورية الإنكا (بيرو والأنديز)", "Inca Empire"), ("حضارة تشافين", "Chavin culture"),
            ("حضارة نازكا (خطوط نازكا)", "Nazca culture"), ("حضارة موتشي (الموتشيكا)", "Moche culture"),
            ("حضارة تيواناكو (بوليفيا)", "Tiwanaku"), ("حضارة واري", "Wari culture"),
            ("حضارة تشيمو (تشان تشان)", "Chimu culture"), ("حضارة مويسكا (كولومبيا)", "Muisca"),
            ("حضارة كارال - سوبي (أقدم مدن الأمريكتين)", "Caral-Supe civilization"), ("حضارة تايرونا", "Tairona"),
            ("شعوب المابوتشي (تشيلي والأرجنتين)", "Mapuche"), ("شعوب الغواراني (باراغواي والبرازيل)", "Guarani"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-art-architecture", "architecture", "medium",
        "كم تقدر تذكر معالم معمارية وحديثة وكولونيالية بارزة في أمريكا الجنوبية؟",
        [
            ("مدينة برازيليا الحديثة (أوسكار نيماير)", "Brasilia"), ("كاتدرائية برازيليا", "Cathedral of Brasilia"),
            ("متحف نيتيروي للفن المعاصر (البرازيل)", "Niteroi Contemporary Art Museum"), ("تيوفيلو / مسرح الأمازون (ماناوس)", "Amazon Theatre"),
            ("مسرح كولون (بوينس آيرس)", "Teatro Colon"), ("مدينة ماتشو بيتشو الحجرية (بيرو)", "Machu Picchu"),
            ("تشان تشان الطينية (بيرو)", "Chan Chan"), ("ساحة مايو وكازا روسادا (الأرجنتين)", "Casa Rosada"),
            ("قلعة سان فيليبي دي باراخاس (كولومبيا)", "Castillo San Felipe de Barajas"), ("قصر لا مونيدا (تشيلي)", "La Moneda Palace"),
            ("سد إيتايبو الكهرومائي (البرازيل وباراغواي)", "Itaipu Dam"), ("تيليفيريكو لاباز (بوليفيا)", "Mi Teleferico"),
        ],
        ["UNESCO", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-art-painters", "art-painting", "medium",
        "كم تقدر تذكر فنانين تشكيليين ونحاتين ومعماريين بارزين من أمريكا الجنوبية؟",
        [
            ("فرناندو بوتيرو (كولومبيا)", "Fernando Botero"), ("تارسيلا دو أمارال (البرازيل)", "Tarsila do Amaral"),
            ("كانديدو بورتيناري (البرازيل)", "Candido Portinari"), ("أوسكار نيماير (البرازيل)", "Oscar Niemeyer"),
            ("روبرتو ماتا (تشيلي)", "Roberto Matta"), ("أوزوالدو غواياسامين (الإكوادور)", "Oswaldo Guayasamin"),
            ("أنطونيو بيرني (الأرجنتين)", "Antonio Berni"), ("مارتا مينوجين (الأرجنتين)", "Marta Minujin"),
            ("خواكين توريس غارسيا (أوروغواي)", "Joaquin Torres-Garcia"), ("كارلوس كروز دييز (فنزويلا)", "Carlos Cruz-Diez"),
            ("خيسوس رافائيل سوتو (فنزويلا)", "Jesus Rafael Soto"), ("فرناندو دي سيسلو (بيرو)", "Fernando de Szyszlo"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-music-artists", "music", "easy",
        "كم تقدر تذكر فنانين وملحنين ومغنين بارزين من قارة أمريكا الجنوبية؟",
        [
            ("شاكيرا (كولومبيا)", "Shakira"), ("كارلوس فيفس (كولومبيا)", "Carlos Vives"),
            ("خوانيس (كولومبيا)", "Juanes"), ("جواو جيلبرتو (البرازيل - بوسا نوفا)", "Joao Gilberto"),
            ("أنطونيو كارلوس جوبيم (البرازيل)", "Antonio Carlos Jobim"), ("جيلبرتو جيل (البرازيل)", "Gilberto Gil"),
            ("كايتانو فيلوسو (البرازيل)", "Caetano Veloso"), ("أنيتا (البرازيل)", "Anitta"),
            ("كارلوس غارديل (الأرجنتين - التانغو)", "Carlos Gardel"), ("أستور بياتزولا (الأرجنتين)", "Astor Piazzolla"),
            ("سودا ستيريو (الأرجنتين)", "Soda Stereo"), ("فكتور خارا وفيوليتا بارا (تشيلي)", "Violeta Parra"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-sport-athletes", "sports", "medium",
        "كم تقدر تذكر أبطالاً ورياضيين أولمبيين بارزين من أمريكا الجنوبية؟",
        [
            ("بيليه (البرازيل)", "Pele"), ("آيرتون سينا (البرازيل - فورمولا 1)", "Ayrton Senna"),
            ("ريبيكا أندرادي (البرازيل - الجمباز)", "Rebeca Andrade"), ("سيزار سييلو (البرازيل - السباحة)", "Cesar Cielo"),
            ("ليونيل ميسي (الأرجنتين)", "Lionel Messi"), ("مانو جينوبيلي (الأرجنتين - كرة السلة)", "Manu Ginobili"),
            ("لوسيانا أيمار (الأرجنتين - الهوكي)", "Luciana Aymar"), ("نيكولاس ماسو وفرناندو غونزاليس (تشيلي)", "Fernando Gonzalez"),
            ("ماريانا باخون (كولومبيا - BMX)", "Mariana Pajon"), ("كاثرين إيبارغوين (كولومبيا - الوثب)", "Caterine Ibarguen"),
            ("يوليمار روخاس (فنزويلا - الوثب الثلاثي)", "Yulimar Rojas"), ("ريتشارد كاراباز (الإكوادور - الدراجات)", "Richard Carapaz"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    # ------------------------------------------------------------------
    # STEP 4: LIFT THIN CATEGORIES + SOUTH AMERICA / OCEANIA POOL DEPTH
    # ------------------------------------------------------------------
    items.append(_pack(
        "glob-autotech-safety-chassis", "automotive-technology", "easy",
        "كم تقدر تذكر أنظمة ووسائل أمان سلبية ونشطة في السيارات الحديثة؟",
        [
            ("حزام الأمان ثلاثي النقاط", "Three-point seatbelt"), ("الوسائد الهوائية الستائرية", "Curtain airbag"),
            ("مناطق امتصاص الصدمات (Crumple Zones)", "Crumple zone"), ("مثبت مقاعد الأطفال (ISOFIX)", "ISOFIX"),
            ("مساند الرأس النشطة", "Active head restraint"), ("نظام نداء الطوارئ التلقائي (eCall)", "eCall"),
            ("نظام منع انغلاق المكابح (ABS)", "ABS"), ("نظام توزيع قوة الفرملة (EBD)", "EBD"),
            ("مساعد الفرملة الطارئة (BAS)", "Brake Assist"), ("نظام التحكم بالجر (TCS)", "Traction control"),
            ("نظام المساعدة على صعود المرتفعات (HSA)", "Hill-start assist"), ("نظام نزول المنحدرات (HDC)", "Hill descent control"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-autotech-connectivity-battery", "automotive-technology", "medium",
        "كم تقدر تذكر أنظمة قيادة ذاتية وتقنيات ملاحة واتصال داخل مقصورة السيارة؟",
        [
            ("نظام القيادة الذاتية من المستوى الثاني (Level 2 ADAS)", "Level 2 Autonomy"),
            ("نظام التحذير من مغادرة المسار (LDW)", "Lane departure warning"),
            ("نظام مراقبة إجهاد السائق", "Driver drowsiness detection"),
            ("الملاحة عبر الأقمار الاصطناعية (GPS)", "GPS Navigation"),
            ("الاتصال عبر البلوتوث (Bluetooth)", "Bluetooth Hands-Free"),
            ("نقطة اتصال الواي فاي داخل السيارة", "In-car Wi-Fi"),
            ("مرآة الرؤية الخلفية ذاتية التعتيم", "Auto-dimming mirror"),
            ("حساس المطر للمساحات التلقائية", "Rain-sensing wipers"),
            ("فتح الصندوق الخلفي بحركة القدم", "Hands-free tailgate"),
            ("محدد السرعة الذكي", "Intelligent Speed Assistance"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-eng-drivetrain-components", "engines-mechanical", "easy",
        "كم تقدر تذكر أنواع علب السرعة وأنظمة الدفع والمحاور في السيارات؟",
        [
            ("ناقل الحركة اليدوي (العادي)", "Manual transmission"), ("ناقل الحركة الأوتوماتيكي التقليدي", "Automatic transmission"),
            ("ناقل الحركة CVT", "CVT"), ("ناقل الحركة ثنائي القابض DSG/DCT", "Dual-clutch transmission"),
            ("الدفع الأمامي (FWD)", "Front-wheel drive"), ("الدفع الخلفي (RWD)", "Rear-wheel drive"),
            ("الدفع الرباعي الكلي (AWD)", "All-wheel drive"), ("الدفع الرباعي الثقيل (4WD)", "Four-wheel drive"),
            ("علبة النقل / الدبل (Transfer Case)", "Transfer case"), ("التوربين / محول العزم (Torque Converter)", "Torque converter"),
            ("عمود المرفق (الكرنك)", "Crankshaft"), ("قرص القابض (الدبرياج)", "Clutch plate"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-eng-chassis-tires", "engines-mechanical", "medium",
        "كم تقدر تذكر مكونات في العجلات والإطارات ونظام الفرامل والتوجيه؟",
        [
            ("الإطار المطاطي (الكفر)", "Tire"), ("الجنط المعدني (السبائكي)", "Alloy wheel"),
            ("بطانات ومكابح الطبل (Drum Brakes)", "Drum brake"), ("فرامل القرص المهواة", "Ventilated disc brake"),
            ("فرامل الكربون سيراميك", "Carbon-ceramic brakes"), ("سيرفو الفرامل (باكم الفرامل)", "Brake booster"),
            ("الاسطوانة الرئيسية للفرامل (ماستر سلندر)", "Master cylinder"), ("عجلة القيادة (المقود)", "Steering wheel"),
            ("علبة التوجيه الكهربائية", "Steering rack"), ("أذرع التوجيه (البارا / التيرود)", "Tie rod"),
            ("رولمان بلي (محمل العجلات)", "Wheel bearing"), ("مسمار التوازن (البيليت)", "Sway bar link"),
        ],
        ["AUTO_REF"],
    ))

    items.append(_pack(
        "glob-ev-global-brands-models", "electric-vehicles", "medium",
        "كم تقدر تذكر طرازات سيارات كهربائية أوروبية وآسيوية غير تيسلا؟",
        [
            ("رينو ميغان E-Tech", "Renault Megane E-Tech"), ("بيجو e-208", "Peugeot e-208"),
            ("فولكس فاجن ID.4", "Volkswagen ID.4"), ("سكودا إنياك", "Skoda Enyaq"),
            ("فولفو EX30", "Volvo EX30"), ("بي إم دبليو iX3", "BMW iX3"),
            ("مرسيدس EQC", "Mercedes-Benz EQC"), ("بورش تايكان", "Porsche Taycan"),
            ("هيونداي أيونيك 5", "Hyundai Ioniq 5"), ("كيا EV6", "Kia EV6"),
            ("بي واي دي دولفين", "BYD Dolphin"), ("بي واي دي سيل", "BYD Seal"),
            ("إم جي 4", "MG4 EV"), ("نيو ET5", "NIO ET5"), ("تاتا نيكسون EV", "Tata Nexon EV"),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-ev-charging-networks", "electric-vehicles", "hard",
        "كم تقدر تذكر شركات وشبكات شحن ومصنّعي بطاريات للسيارات الكهربائية عالمياً؟",
        [
            ("CATL الصينية للبطاريات", "CATL"), ("بي واي دي بليد (BYD Blade)", "BYD Battery"),
            ("باناسونيك (اليابان)", "Panasonic"), ("إل جي إنيرجي سوليوشن (كوريا)", "LG Energy Solution"),
            ("إس كيه أون (SK On - كوريا)", "SK On"), ("سامسونج SDI", "Samsung SDI"),
            ("تيسلا سوبرتشارجر", "Tesla Supercharger"), ("أيونيتي (Ionity - أوروبا)", "IONITY"),
            ("فاستنيد (Fastned - هولندا)", "Fastned"), ("إليكتريفاي أمريكا", "Electrify America"),
            ("إي في غو (EVgo)", "EVgo"), ("ستيت غريد الصينية للشحن", "State Grid"),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-classic-world-icons", "classic-cars", "medium",
        "كم تقدر تذكر سيارات كلاسيكية أيقونية صُنعت في ألمانيا وإيطاليا وبريطانيا وفرنسا؟",
        [
            ("فولكس فاجن بيتل", "Volkswagen Beetle"), ("بورش 911", "Porsche 911"),
            ("بورش 356", "Porsche 356"), ("مرسيدس 300 SL غول وينغ", "Mercedes-Benz 300 SL"),
            ("بي إم دبليو 2002", "BMW 2002"), ("فيات 500 الكلاسيكية", "Fiat 500"),
            ("ألفا روميو سبايدر", "Alfa Romeo Spider"), ("لانسيا دلتا إنتيغرالي", "Lancia Delta Integrale"),
            ("جاغوار E-Type", "Jaguar E-Type"), ("أوستن ميني", "Mini"),
            ("أستون مارتن DB5", "Aston Martin DB5"), ("سيتروين DS", "Citroen DS"),
            ("رينو 5 توربو", "Renault 5 Turbo"), ("بيجو 205 GTI", "Peugeot 205 GTI"),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-classic-suv-offroad", "classic-cars", "hard",
        "كم تقدر تذكر سيارات دفع رباعي وجيب كلاسيكية تاريخية شهيرة؟",
        [
            ("ويليز جيب MB", "Willys MB"), ("لاند روفر ديفندر / سيريز 1", "Land Rover Defender"),
            ("رينج روفر الكلاسيكية", "Range Rover Classic"), ("تويوتا لاند كروزر J40", "Toyota Land Cruiser J40"),
            ("تويوتا لاند كروزر J70", "Toyota Land Cruiser J70"), ("نيسان باترول", "Nissan Patrol"),
            ("مرسيدس بنز G-Class الكلاسيكية", "Mercedes-Benz G-Class"), ("فورد برونكو الكلاسيكية", "Ford Bronco"),
            ("سوزوكي ساموراي / جيمني", "Suzuki Jimny"), ("لادا نيفا", "Lada Niva"),
            ("ميتسوبيشي باجيرو", "Mitsubishi Pajero"), ("جيب واغونير", "Jeep Wagoneer"),
        ],
        ["AUTO_REF", "WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-prof-trades-crafts", "professions", "easy",
        "كم تقدر تذكر حرفاً ومهناً يدوية وفنية تقليدية وعملية؟",
        [
            ("نجار", "Carpenter"), ("حداد", "Blacksmith"), ("سبّاك", "Plumber"), ("كهربائي", "Electrician"),
            ("خياط", "Tailor"), ("خزّاف / فخّاري", "Potter"), ("نسّاج", "Weaver"), ("صائغ مجوهرات", "Jeweler"),
            ("خبّاز", "Baker"), ("جزار", "Butcher"), ("ميكانيكي سيارات", "Auto Mechanic"), ("بنّاء", "Mason"),
            ("حلاق", "Barber"), ("ساعاتي", "Watchmaker"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-prof-digital-modern", "professions", "hard",
        "كم تقدر تذكر مهناً حديثة ظهرت في مجالات التكنولوجيا والذكاء الاصطناعي والإعلام الرقمي؟",
        [
            ("مهندس ذكاء اصطناعي", "AI Engineer"), ("عالم بيانات", "Data Scientist"),
            ("مهندس سحابة (Cloud Engineer)", "Cloud Engineer"), ("مهندس DevOps", "DevOps Engineer"),
            ("باحث أمن سيبراني", "Cybersecurity Researcher"), ("مدير منتج رقمي", "Product Manager"),
            ("مصمم تجربة المستخدم (UX)", "UX Designer"), ("صانع محتوى", "Content Creator"),
            ("مطور تطبيقات موبايل", "Mobile App Developer"), ("مختبر برمجيات (QA)", "QA Engineer"),
            ("مهندس تعلم آلي", "Machine Learning Engineer"), ("محلل نظم", "Systems Analyst"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-prof-education-public", "professions", "medium",
        "كم تقدر تذكر مهناً في التعليم والخدمة العامة والدبلوماسية؟",
        [
            ("معلم مدرسة", "School Teacher"), ("أستاذ جامعي", "University Professor"), ("مدير مدرسة", "Principal"),
            ("دبلوماسي / سفير", "Diplomat"), ("رجل إطفاء", "Firefighter"), ("ضابط شرطة", "Police Officer"),
            ("أمين مكتبة", "Librarian"), ("مرشد سياحي", "Tour Guide"), ("باحث اجتماعي", "Social Worker"),
            ("مفتش جمارك", "Customs Officer"), ("مراقب بيئي", "Environmental Inspector"), ("مترجم رسمي", "Translator"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-body-bones-joints", "human-body", "medium",
        "كم تقدر تذكر مفاصل وأجزاء في اليد والقدم والعمود الفقري للإنسان؟",
        [
            ("مفصل الكتف", "Shoulder joint"), ("مفصل المرفق (الكوع)", "Elbow"), ("الرسغ (المعصم)", "Wrist"),
            ("مفصل الورك", "Hip joint"), ("الركبة", "Knee"), ("الكاحل", "Ankle"),
            ("الفقرات العنقية", "Cervical vertebrae"), ("الفقرات القطنية", "Lumbar vertebrae"),
            ("عظم الكعب", "Calcaneus"), ("الأصابع (السلاميات)", "Phalanges"),
            ("عظمة الترقوة", "Clavicle"), ("الغضروف المفصلي", "Articular cartilage"),
        ],
        ["WHO_ANATOMY"],
    ))

    items.append(_pack(
        "glob-body-blood-cells", "human-body", "hard",
        "كم تقدر تذكر مكونات في الدم وخلايا متخصصة في جسم الإنسان؟",
        [
            ("كريات الدم الحمراء", "Red blood cells"), ("كريات الدم البيضاء", "White blood cells"),
            ("الصفائح الدموية", "Platelets"), ("بلازما الدم", "Blood plasma"), ("الهيموغلوبين", "Hemoglobin"),
            ("الخلايا العصبية (العصبونات)", "Neurons"), ("الخلايا التائية (T-cells)", "T cells"),
            ("الخلايا البائية (B-cells)", "B cells"), ("الخلايا الجذعية", "Stem cells"),
            ("فصيلة الدم A", "Blood type A"), ("فصيلة الدم B", "Blood type B"),
            ("فصيلة الدم AB", "Blood type AB"), ("فصيلة الدم O", "Blood type O"),
        ],
        ["WHO_ANATOMY"],
    ))

    items.append(_pack(
        "glob-cooking-herbs-baking", "cooking-recipes", "easy",
        "كم تقدر تذكر أعشاباً عطرية وأدوات خبز أساسية في المطبخ العالمي؟",
        [
            ("الريحان", "Basil"), ("إكليل الجبل (الروزماري)", "Rosemary"), ("النعناع", "Mint"),
            ("البقدونس (المعدنوس)", "Parsley"), ("الكزبرة", "Coriander"), ("الزعتر", "Thyme"),
            ("ورق الغار (الرند)", "Bay leaf"), ("الشبت", "Dill"), ("الميرمية", "Sage"),
            ("الطرخون", "Tarragon"), ("أوراق الكاري", "Curry leaves"), ("الخميرة الفورية", "Yeast"),
            ("بيكنج باودر", "Baking powder"), ("الشوبك / القلقال (مرقاق العجين)", "Rolling pin"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-cooking-world-breads", "cooking-recipes", "medium",
        "كم تقدر تذكر أنواع خبز وعجائن تقليدية حول العالم؟",
        [
            ("الخبز الفرنسي (الباغيت)", "Baguette"), ("الخبز الطابونة التونسي", "Tabouna bread"),
            ("خبز النان الهندي", "Naan"), ("خبز التورتيلا المكسيكي", "Tortilla"),
            ("خبز البيتا الشامي", "Pita"), ("خبز الفوكاشيا الإيطالي", "Focaccia"),
            ("خبز الشباتا الإيطالي", "Ciabatta"), ("خبز الإنجيرا الإثيوبي", "Injera"),
            ("خبز الجاودار (الراي)", "Rye bread"), ("خبز الساوردو المخمّر", "Sourdough"),
            ("خبز البريوش", "Brioche"), ("خبز البراتا الهندي", "Paratha"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-myth-mesopotamia-celtic", "mythology", "hard",
        "كم تقدر تذكر أسماء وأساطير من حضارات بلاد الرافدين والشرق الأدنى والكلت؟",
        [
            ("عشتار", "Ishtar"), ("مردوخ", "Marduk"), ("إنكي", "Enki"), ("إنليل", "Enlil"),
            ("أنو", "Anu"), ("شمش", "Shamash"), ("تموز", "Tammuz"), ("أنكيدو", "Enkidu"),
            ("بعل", "Baal"), ("اللوغ (الأساطير الكلتية)", "Lugh"), ("الداغدا", "The Dagda"),
            ("الموريغان", "The Morrigan"), ("الملك آرثر وفرسان المائدة المستديرة", "King Arthur"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-myth-arab-folklore", "mythology", "easy",
        "كم تقدر تذكر شخصيات وحكايات من التراث الشعبي العربي والعالمي (مثل ألف ليلة وليلة)؟",
        [
            ("السندباد البحري", "Sinbad the Sailor"), ("علاء الدين", "Aladdin"), ("علي بابا", "Ali Baba"),
            ("شهرزاد", "Scheherazade"), ("شهريار", "Shahryar"), ("طائر الرخ", "Roc"),
            ("عنترة بن شداد", "Antarah ibn Shaddad"), ("أبو زيد الهلالي", "Abu Zayd al-Hilali"),
            ("الجازية الهلالية", "El Jazya El Hilaliya"), ("جحا", "Juha"),
            ("زرقاء اليمامة", "Zarqa al-Yamama"), ("حمارة القايلة / الغول", "Ghoul"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-f1-champions-eras", "f1-teams-drivers", "medium",
        "كم تقدر تذكر أبطال العالم في فورمولا 1 عبر التاريخ؟",
        [
            ("لويس هاميلتون", "Lewis Hamilton"), ("مايكل شوماخر", "Michael Schumacher"),
            ("ماكس فيرستابن", "Max Verstappen"), ("خوان مانويل فانجيو", "Juan Manuel Fangio"),
            ("آلان بروست", "Alain Prost"), ("سيباستيان فيتيل", "Sebastian Vettel"),
            ("آيرتون سينا", "Ayrton Senna"), ("نيكي لاودا", "Niki Lauda"),
            ("جاكي ستيوارت", "Jackie Stewart"), ("نيلسون بيكيه", "Nelson Piquet"),
            ("جيم كلارك", "Jim Clark"), ("فرناندو ألونسو", "Fernando Alonso"),
            ("ميكا هاكينن", "Mika Hakkinen"), ("كيمي رايكونن", "Kimi Raikkonen"),
            ("جنسون باتون", "Jenson Button"), ("نيكو روزبرغ", "Nico Rosberg"),
        ],
        ["F1_JOLPICA"],
    ))

    items.append(_pack(
        "glob-f1-historic-teams", "f1-teams-drivers", "hard",
        "كم تقدر تذكر فرق فورمولا 1 كلاسيكية فازت ببطولة الصانعين أو سباقات كبرى؟",
        [
            ("فيراري", "Ferrari"), ("ماكلارين", "McLaren"), ("ويليامز", "Williams"),
            ("مرسيدس", "Mercedes"), ("ريد بول", "Red Bull"), ("لوتس", "Team Lotus"),
            ("برابهام", "Brabham"), ("تيريل", "Tyrrell"), ("رينو", "Renault"),
            ("بينيتون", "Benetton"), ("براون جي بي", "Brawn GP"), ("كوبر", "Cooper"),
            ("بي آر إم (BRM)", "BRM"), ("فانوال", "Vanwall"), ("ماترا", "Matra"),
        ],
        ["F1_JOLPICA"],
    ))

    items.append(_pack(
        "glob-f1-street-tracks", "formula-1", "medium",
        "كم تقدر تذكر حلبات شوارع أو حلبات ليلية استضافت سباقات فورمولا 1؟",
        [
            ("حلبة موناكو", "Circuit de Monaco"), ("حلبة مارينا باي (سنغافورة)", "Marina Bay Street Circuit"),
            ("حلبة باكو (أذربيجان)", "Baku City Circuit"), ("حلبة جدة (السعودية)", "Jeddah Corniche Circuit"),
            ("حلبة لوسيل (قطر)", "Lusail"), ("حلبة البحرين الدولية", "Bahrain"),
            ("حلبة مرسى ياس (أبوظبي)", "Yas Marina"), ("حلبة لاس فيغاس", "Las Vegas Strip Circuit"),
            ("حلبة ألبرت بارك (ملبورن)", "Albert Park"), ("حلبة ميامي الدولية", "Miami International Autodrome"),
            ("حلبة فالنسيا الشاطئية", "Valencia Street Circuit"), ("حلبة أديلايد", "Adelaide Street Circuit"),
        ],
        ["F1_JOLPICA"],
    ))

    items.append(_pack(
        "glob-currencies-europe-arab", "currencies", "medium",
        "كم تقدر تذكر عملات مستخدمة في العالم العربي وأوروبا غير اليورو والدينار؟",
        [
            ("الدرهم الإماراتي", "UAE Dirham", ["AED"]), ("الدرهم المغربي", "Moroccan Dirham", ["MAD"]),
            ("الريال السعودي", "Saudi Riyal", ["SAR"]), ("الريال القطري", "Qatari Riyal", ["QAR"]),
            ("الريال العماني", "Omani Rial", ["OMR"]), ("الريال اليمني", "Yemeni Rial", ["YER"]),
            ("الجنيه الإسترليني", "Pound Sterling", ["GBP"]), ("الفرنك السويسري", "Swiss Franc", ["CHF"]),
            ("الكرونة السويدية", "Swedish Krona", ["SEK"]), ("الكرونة النرويجية", "Norwegian Krone", ["NOK"]),
            ("الكرونة الدنماركية", "Danish Krone", ["DKK"]), ("الزلوتي البولندي", "Polish Zloty", ["PLN"]),
            ("الفورنت المجري", "Hungarian Forint", ["HUF"]), ("الروبل الروسي", "Russian Ruble", ["RUB"]),
            ("الأوقية الموريتانية", "Mauritanian Ouguiya", ["MRU"]),
        ],
        ["REST_COUNTRIES"],
    ))

    items.append(_pack(
        "glob-currencies-historic-digital", "currencies", "hard",
        "كم تقدر تذكر عملات تاريخية سابقة استُبدلت باليورو أو عملات قديمة معروفة؟",
        [
            ("الفرنك الفرنسي", "French Franc"), ("المارك الألماني", "Deutsche Mark"),
            ("الليرة الإيطالية", "Italian Lira"), ("البيزيتا الإسبانية", "Spanish Peseta"),
            ("الدراخما اليونانية", "Greek Drachma"), ("الإسكودو البرتغالي", "Portuguese Escudo"),
            ("الغيلدر الهولندي", "Dutch Guilder"), ("الشلن النمساوي", "Austrian Schilling"),
            ("الفرنك البلجيكي", "Belgian Franc"), ("الماركا الفنلندية", "Finnish Markka"),
            ("الجنيه الأيرلندي", "Irish Pound"), ("الجنيه القبرصي", "Cypriot Pound"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-oceania-boost-geo", "geography", "medium",
        "كم تقدر تذكر أنهاراً وسلاسل جبلية وبحيرات شهيرة في قارة أمريكا الجنوبية؟",
        [
            ("نهر الأمازون", "Amazon River"), ("نهر بارانا", "Parana River"), ("نهر أورينوكو", "Orinoco"),
            ("نهر ساو فرانسيسكو", "Sao Francisco River"), ("نهر أوروغواي", "Uruguay River"),
            ("جبال الأنديز", "Andes"), ("قمة أكونكاغوا", "Aconcagua"), ("جبل كوتوباكسي (الإكوادور)", "Cotopaxi"),
            ("جبل فيتز روي (باتاغونيا)", "Mount Fitz Roy"), ("بحيرة تيتيكاكا", "Lake Titicaca"),
            ("بحيرة ماراكايبو (فنزويلا)", "Lake Maracaibo"), ("هضبة باتاغونيا", "Patagonia"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-food-dishes-sweets", "desserts", "medium",
        "كم تقدر تذكر حلويات ومشروبات شهيرة من قارة أمريكا الجنوبية؟",
        [
            ("دولسي دي ليتشي (الأرجنتين وأوروغواي)", "Dulce de leche"), ("الألفاخور (الأرجنتين)", "Alfajor"),
            ("البريغاديرو (البرازيل)", "Brigadeiro"), ("كوينديم (البرازيل)", "Quindim"),
            ("الكوكادا (كولومبيا والبرازيل)", "Cocada"), ("الأساي بول (البرازيل)", "Acai bowl"),
            ("سوسبييرو دي ليمينيا (بيرو)", "Suspiro de limena"), ("تريس ليتشيس (أمريكا اللاتينية)", "Tres leches"),
            ("التشوروس المحشو بالكراميل", "Churros"), ("موس الماراكوجا", "Maracuja mousse"),
            ("شراب الشيتشا مورادا (بيرو)", "Chicha morada"), ("متّة اليربا (أمريكا الجنوبية)", "Yerba mate"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-sa-cinema-directors-films", "movies-series", "hard",
        "كم تقدر تذكر أفلاماً ومخرجين مشهورين من قارة أمريكا الجنوبية؟",
        [
            ("مدينة الرب (البرازيل)", "City of God"), ("الأرجنتين 1985", "Argentina 1985"),
            ("حكايات متوحشة (الأرجنتين)", "Wild Tales"), ("السر في عيونهم (الأرجنتين - أوسكار)", "The Secret in Their Eyes"),
            ("المحطة المركزية (البرازيل)", "Central Station"), ("فرناندو ميريليس (البرازيل)", "Fernando Meirelles"),
            ("والتر ساليس (البرازيل)", "Walter Salles"), ("خوان خوسيه كامبانيلا (الأرجنتين)", "Juan Jose Campanella"),
            ("لوكريسيا مارتيل (الأرجنتين)", "Lucrecia Martel"), ("بابلو لارين (تشيلي)", "Pablo Larrain"),
            ("سيباستيان ليليو (تشيلي - أوسكار)", "Sebastian Lelio"), ("عناق الثعبان (كولومبيا)", "Embrace of the Serpent"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.append(_pack(
        "glob-oceania-sports-rugby-cricket", "sports", "medium",
        "كم تقدر تذكر رياضات وبطولات وفرقاً كبرى في قارة أوقيانوسيا (أستراليا ونيوزيلندا وجزر المحيط الهادئ)؟",
        [
            ("المنتخب النيوزيلندي للرجبي (All Blacks)", "All Blacks"), ("المنتخب الأسترالي للرجبي (Wallabies)", "Wallabies"),
            ("كرة القدم الأسترالية (AFL)", "Australian Rules Football"), ("بطولة أستراليا المفتوحة للتنس", "Australian Open"),
            ("سوبر رجبي (Super Rugby)", "Super Rugby"), ("الدوري الأسترالي لكرة القدم (A-League)", "A-League"),
            ("دوري كرة السلة الأسترالي (NBL)", "NBL Australia"), ("سباق الجائزة الكبرى الأسترالي فورمولا 1", "Australian Grand Prix"),
            ("منتخب فيجي لسباعيات الرجبي (ذهبية أولمبية)", "Fiji rugby sevens"), ("منتخب ساموا للرجبي", "Samoa rugby"),
            ("كأس أمريكا للإبحار الشراعي (نيوزيلندا)", "America's Cup"), ("نتبول (Netball) أستراليا ونيوزيلندا", "Netball"),
        ],
        ["WIKIPEDIA_WD"],
    ))

    items.extend(build_thin_category_packs())
    return items
