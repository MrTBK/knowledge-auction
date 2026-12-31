"""Verified, structured factual datasets (Arabic + English + aliases)
used to enrich and cross-verify the Wikidata knowledge base across domains
where Arabic Wikidata labels alone may be sparse (e.g., Riddles, Flags, Cooking,
Desserts, Drinks, Human Body, Tunisia, Mathematics, Languages).
Every single entry is objectively verifiable real-world knowledge.
"""

# 22 Arab League Countries + Capitals + Currencies + Continents + Subregions
ARAB_COUNTRIES = [
    {"ar": "تونس", "en": "Tunisia", "aliases": ["الجمهورية التونسية"], "cap_ar": "تونس", "cap_en": "Tunis", "cur_ar": "دينار", "cont": "إفريقيا", "sub": "المغرب العربي", "sea": "البحر الأبيض المتوسط"},
    {"ar": "الجزائر", "en": "Algeria", "aliases": ["جزائر"], "cap_ar": "الجزائر", "cap_en": "Algiers", "cur_ar": "دينار", "cont": "إفريقيا", "sub": "المغرب العربي", "sea": "البحر الأبيض المتوسط"},
    {"ar": "المغرب", "en": "Morocco", "aliases": ["مغرب"], "cap_ar": "الرباط", "cap_en": "Rabat", "cur_ar": "درهم", "cont": "إفريقيا", "sub": "المغرب العربي", "sea": "البحر الأبيض المتوسط"},
    {"ar": "ليبيا", "en": "Libya", "aliases": [], "cap_ar": "طرابلس", "cap_en": "Tripoli", "cur_ar": "دينار", "cont": "إفريقيا", "sub": "المغرب العربي", "sea": "البحر الأبيض المتوسط"},
    {"ar": "موريتانيا", "en": "Mauritania", "aliases": [], "cap_ar": "نواكشوط", "cap_en": "Nouakchott", "cur_ar": "أوقية", "cont": "إفريقيا", "sub": "المغرب العربي", "sea": "المحيط الأطلسي"},
    {"ar": "مصر", "en": "Egypt", "aliases": ["جمهورية مصر العربية"], "cap_ar": "القاهرة", "cap_en": "Cairo", "cur_ar": "جنيه", "cont": "إفريقيا", "sub": "شمال إفريقيا", "sea": "البحر الأبيض المتوسط"},
    {"ar": "السودان", "en": "Sudan", "aliases": [], "cap_ar": "الخرطوم", "cap_en": "Khartoum", "cur_ar": "جنيه", "cont": "إفريقيا", "sub": "شمال إفريقيا", "sea": "البحر الأحمر"},
    {"ar": "جيبوتي", "en": "Djibouti", "aliases": [], "cap_ar": "جيبوتي", "cap_en": "Djibouti", "cur_ar": "فرنك", "cont": "إفريقيا", "sub": "القرن الإفريقي", "sea": "البحر الأحمر"},
    {"ar": "الصومال", "en": "Somalia", "aliases": [], "cap_ar": "مقديشو", "cap_en": "Mogadishu", "cur_ar": "شلن", "cont": "إفريقيا", "sub": "القرن الإفريقي", "sea": "المحيط الهندي"},
    {"ar": "جزر القمر", "en": "Comoros", "aliases": ["القمر"], "cap_ar": "موروني", "cap_en": "Moroni", "cur_ar": "فرنك", "cont": "إفريقيا", "sub": "المحيط الهندي", "sea": "المحيط الهندي"},
    {"ar": "السعودية", "en": "Saudi Arabia", "aliases": ["المملكة العربية السعودية"], "cap_ar": "الرياض", "cap_en": "Riyadh", "cur_ar": "ريال", "cont": "آسيا", "sub": "الخليج العربي", "sea": "البحر الأحمر"},
    {"ar": "الإمارات", "en": "United Arab Emirates", "aliases": ["الإمارات العربية المتحدة", "UAE"], "cap_ar": "أبوظبي", "cap_en": "Abu Dhabi", "cur_ar": "درهم", "cont": "آسيا", "sub": "الخليج العربي", "sea": "الخليج العربي"},
    {"ar": "قطر", "en": "Qatar", "aliases": [], "cap_ar": "الدوحة", "cap_en": "Doha", "cur_ar": "ريال", "cont": "آسيا", "sub": "الخليج العربي", "sea": "الخليج العربي"},
    {"ar": "الكويت", "en": "Kuwait", "aliases": [], "cap_ar": "مدينة الكويت", "cap_en": "Kuwait City", "cur_ar": "دينار", "cont": "آسيا", "sub": "الخليج العربي", "sea": "الخليج العربي"},
    {"ar": "البحرين", "en": "Bahrain", "aliases": [], "cap_ar": "المنامة", "cap_en": "Manama", "cur_ar": "دينار", "cont": "آسيا", "sub": "الخليج العربي", "sea": "الخليج العربي"},
    {"ar": "عمان", "en": "Oman", "aliases": ["سلطنة عمان"], "cap_ar": "مسقط", "cap_en": "Muscat", "cur_ar": "ريال", "cont": "آسيا", "sub": "الخليج العربي", "sea": "بحر العرب"},
    {"ar": "اليمن", "en": "Yemen", "aliases": [], "cap_ar": "صنعاء", "cap_en": "Sanaa", "cur_ar": "ريال", "cont": "آسيا", "sub": "الجزيرة العربية", "sea": "البحر الأحمر"},
    {"ar": "العراق", "en": "Iraq", "aliases": [], "cap_ar": "بغداد", "cap_en": "Baghdad", "cur_ar": "دينار", "cont": "آسيا", "sub": "بلاد الشام والرافدين", "sea": "الخليج العربي"},
    {"ar": "سوريا", "en": "Syria", "aliases": ["سورية"], "cap_ar": "دمشق", "cap_en": "Damascus", "cur_ar": "ليرة", "cont": "آسيا", "sub": "بلاد الشام", "sea": "البحر الأبيض المتوسط"},
    {"ar": "لبنان", "en": "Lebanon", "aliases": [], "cap_ar": "بيروت", "cap_en": "Beirut", "cur_ar": "ليرة", "cont": "آسيا", "sub": "بلاد الشام", "sea": "البحر الأبيض المتوسط"},
    {"ar": "الأردن", "en": "Jordan", "aliases": ["المملكة الأردنية الهاشمية"], "cap_ar": "عمان", "cap_en": "Amman", "cur_ar": "دينار", "cont": "آسيا", "sub": "بلاد الشام", "sea": "البحر الأحمر"},
    {"ar": "فلسطين", "en": "Palestine", "aliases": [], "cap_ar": "القدس", "cap_en": "Jerusalem", "cur_ar": "شيكل", "cont": "آسيا", "sub": "بلاد الشام", "sea": "البحر الأبيض المتوسط"},
]

# Tunisia 24 Governorates (Verified Administrative Divisions)
TUNISIA_GOVERNORATES = [
    ("تونس", "Tunis", "الشمال الشرقي"),
    ("أريانة", "Ariana", "الشمال الشرقي"),
    ("بن عروس", "Ben Arous", "الشمال الشرقي"),
    ("منوبة", "Manouba", "الشمال الشرقي"),
    ("نابل", "Nabeul", "الشمال الشرقي"),
    ("زغوان", "Zaghouan", "الشمال الشرقي"),
    ("بنزرت", "Bizerte", "الشمال"),
    ("باجة", "Beja", "الشمال الغربي"),
    ("جندوبة", "Jendouba", "الشمال الغربي"),
    ("الكاف", "Kef", "الشمال الغربي"),
    ("سليانة", "Siliana", "الشمال الغربي"),
    ("سوسة", "Sousse", "الساحل"),
    ("المنستير", "Monastir", "الساحل"),
    ("المهدية", "Mahdia", "الساحل"),
    ("صفاقس", "Sfax", "الوسط الشرقي"),
    ("القيروان", "Kairouan", "الوسط"),
    ("القصرين", "Kasserine", "الوسط الغربي"),
    ("سيدي بوزيد", "Sidi Bouzid", "الوسط الغربي"),
    ("قابس", "Gabes", "الجنوب الشرقي"),
    ("مدنين", "Medenine", "الجنوب الشرقي"),
    ("تطاوين", "Tataouine", "الجنوب الشرقي"),
    ("قفصة", "Gafsa", "الجنوب الغربي"),
    ("توزر", "Tozeur", "الجنوب الغربي"),
    ("قبلي", "Kebili", "الجنوب الغربي"),
]

# Verified World Flag Features (Colors & Symbols)
FLAG_FEATURES = {
    "الأحمر": [
        ("تونس", "Tunisia"), ("تركيا", "Turkey"), ("المغرب", "Morocco"), ("مصر", "Egypt"),
        ("الجزائر", "Algeria"), ("الصين", "China"), ("اليابان", "Japan"), ("سويسرا", "Switzerland"),
        ("كندا", "Canada"), ("فرنسا", "France"), ("إيطاليا", "Italy"), ("إسبانيا", "Spain"),
        ("الولايات المتحدة", "United States"), ("المملكة المتحدة", "United Kingdom"), ("ألمانيا", "Germany"),
        ("البحرين", "Bahrain"), ("الأردن", "Jordan"), ("العراق", "Iraq"), ("سوريا", "Syria"),
        ("لبنان", "Lebanon"), ("فلسطين", "Palestine"), ("ليبيا", "Libya"), ("السودان", "Sudan"),
        ("الكويت", "Kuwait"), ("الإمارات", "UAE"), ("عمان", "Oman"), ("اليمن", "Yemen"),
        ("روسيا", "Russia"), ("بولندا", "Poland"), ("النمسا", "Austria"), ("الدنمارك", "Denmark"),
        ("النرويج", "Norway"), ("البرتغال", "Portugal"), ("بلجيكا", "Belgium"), ("هولندا", "Netherlands"),
        ("إندونيسيا", "Indonesia"), ("فيتنام", "Vietnam"), ("كوريا الجنوبية", "South Korea"),
        ("المكسيك", "Mexico"), ("تشيلي", "Chile"), ("بيرو", "Peru"), ("ماليزيا", "Malaysia"),
    ],
    "الأخضر": [
        ("السعودية", "Saudi Arabia"), ("الجزائر", "Algeria"), ("المغرب", "Morocco"), ("ليبيا", "Libya"),
        ("موريتانيا", "Mauritania"), ("الإمارات", "UAE"), ("الكويت", "Kuwait"), ("الأردن", "Jordan"),
        ("فلسطين", "Palestine"), ("لبنان", "Lebanon"), ("عمان", "Oman"), ("العراق", "Iraq"),
        ("سوريا", "Syria"), ("السودان", "Sudan"), ("إيطاليا", "Italy"), ("المكسيك", "Mexico"),
        ("البرازيل", "Brazil"), ("البرتغال", "Portugal"), ("أيرلندا", "Ireland"), ("الهند", "India"),
        ("باكستان", "Pakistan"), ("نيجيريا", "Nigeria"), ("جنوب إفريقيا", "South Africa"),
        ("السنغال", "Senegal"), ("الكاميرون", "Cameroon"), ("غانا", "Ghana"), ("بنغلاديش", "Bangladesh"),
    ],
    "الأزرق": [
        ("فرنسا", "France"), ("المملكة المتحدة", "United Kingdom"), ("الولايات المتحدة", "United States"),
        ("روسيا", "Russia"), ("اليونان", "Greece"), ("السويد", "Sweden"), ("فنلندا", "Finland"),
        ("النرويج", "Norway"), ("الأرجنتين", "Argentina"), ("أوروغواي", "Uruguay"), ("البرازيل", "Brazil"),
        ("أستراليا", "Australia"), ("نيوزيلندا", "New Zealand"), ("كوريا الجنوبية", "South Korea"),
        ("إثيوبيا", "Ethiopia"), ("الصومال", "Somalia"), ("جيبوتي", "Djibouti"), ("أوكرانيا", "Ukraine"),
        ("كولومبيا", "Colombia"), ("فنزويلا", "Venezuela"), ("إستونيا", "Estonia"), ("تايلاند", "Thailand"),
    ],
    "الأصفر أو الذهبي": [
        ("ألمانيا", "Germany"), ("إسبانيا", "Spain"), ("البرازيل", "Brazil"), ("السويد", "Sweden"),
        ("أوكرانيا", "Ukraine"), ("بلجيكا", "Belgium"), ("رومانيا", "Romania"), ("كولومبيا", "Colombia"),
        ("الإكوادور", "Ecuador"), ("فنزويلا", "Venezuela"), ("الأرجنتين", "Argentina"), ("الصين", "China"),
        ("فيتنام", "Vietnam"), ("الفلبين", "Philippines"), ("ماليزيا", "Malaysia"), ("جنوب إفريقيا", "South Africa"),
        ("السنغال", "Senegal"), ("غانا", "Ghana"), ("موريتانيا", "Mauritania"), ("جزر القمر", "Comoros"),
    ],
    "الأسود": [
        ("ألمانيا", "Germany"), ("بلجيكا", "Belgium"), ("مصر", "Egypt"), ("العراق", "Iraq"),
        ("سوريا", "Syria"), ("اليمن", "Yemen"), ("الأردن", "Jordan"), ("فلسطين", "Palestine"),
        ("الكويت", "Kuwait"), ("الإمارات", "UAE"), ("ليبيا", "Libya"), ("السودان", "Sudan"),
        ("كينيا", "Kenya"), ("جنوب إفريقيا", "South Africa"), ("جامايكا", "Jamaica"),
        ("ترينيداد وتوباغو", "Trinidad and Tobago"), ("أفغانستان", "Afghanistan"), ("نيوزيلندا", "New Zealand"),
    ],
    "الهلال": [
        ("تونس", "Tunisia"), ("تركيا", "Turkey"), ("الجزائر", "Algeria"), ("ليبيا", "Libya"),
        ("موريتانيا", "Mauritania"), ("جزر القمر", "Comoros"), ("باكستان", "Pakistan"),
        ("ماليزيا", "Malaysia"), ("أذربيجان", "Azerbaijan"), ("أوزبكستان", "Uzbekistan"),
        ("تركمانستان", "Turkmenistan"), ("المالديف", "Maldives"), ("بروناي", "Brunei"), ("سنغافورة", "Singapore"),
    ],
    "النجمة أو النجوم": [
        ("تونس", "Tunisia"), ("المغرب", "Morocco"), ("الجزائر", "Algeria"), ("موريتانيا", "Mauritania"),
        ("الأردن", "Jordan"), ("سوريا", "Syria"), ("الصومال", "Somalia"), ("جيبوتي", "Djibouti"),
        ("جزر القمر", "Comoros"), ("ليبيا", "Libya"), ("تركيا", "Turkey"), ("الولايات المتحدة", "United States"),
        ("الصين", "China"), ("البرازيل", "Brazil"), ("أستراليا", "Australia"), ("نيوزيلندا", "New Zealand"),
        ("الاتحاد الأوروبي", "European Union"), ("تشيلي", "Chile"), ("كوبا", "Cuba"), ("فيتنام", "Vietnam"),
        ("غانا", "Ghana"), ("السنغال", "Senegal"), ("الكاميرون", "Cameroon"), ("باكستان", "Pakistan"),
    ],
}

# Verified Riddles / Lateral Knowledge Sets (>= 12 verified answers each!)
RIDDLE_SETS = [
    (
        "أشياء لونها أبيض وتُؤكل أو تُشرب",
        [
            ("حليب", "Milk"), ("لبن", "Yogurt"), ("سكر", "Sugar"), ("ملح", "Salt"),
            ("أرز", "Rice"), ("دقيق", "Flour"), ("جبن", "Cheese"), ("بياض البيض", "Egg white"),
            ("ثوم", "Garlic"), ("بصل أبيض", "White onion"), ("جوز الهند", "Coconut"),
            ("فجل أبيض", "White radish"), ("قرنبيط", "Cauliflower"), ("زبدة", "Butter"),
            ("قشطة", "Cream"), ("نشا", "Starch"), ("مارشميلو", "Marshmallow"),
        ],
    ),
    (
        "أشياء لها أسنان ولا تعض",
        [
            ("المشط", "Comb"), ("المنشار", "Saw"), ("الشوكة", "Fork"), ("المفتاح", "Key"),
            ("السحاب", "Zipper"), ("الترس", "Gear"), ("المجرفة", "Rake"), ("المفك المسنن", "Ratchet"),
            ("الفرشاة", "Brush"), ("المبرد", "File tool"), ("الثوم", "Garlic cloves"), ("المشط الكهربائي", "Hair clipper"),
        ],
    ),
    (
        "أشياء تُوجد في المطبخ وتعمل بالكهرباء",
        [
            ("ثلاجة", "Refrigerator"), ("ميكروويف", "Microwave"), ("خلاط", "Blender"),
            ("محمصة خبز", "Toaster"), ("غلاية كهربائية", "Electric kettle"), ("غسالة أطباق", "Dishwasher"),
            ("فرن كهربائي", "Electric oven"), ("عصارة", "Juicer"), ("ماكينة قهوة", "Coffee maker"),
            ("عجانة", "Stand mixer"), ("مقلاة هوائية", "Air fryer"), ("شفاط مطبخ", "Range hood"),
        ],
    ),
    (
        "أشياء مصنوعة من الزجاج في حياتنا اليومية",
        [
            ("النافذة", "Window"), ("المرآة", "Mirror"), ("الكوب", "Glass cup"), ("الزجاجة", "Bottle"),
            ("العدسة", "Lens"), ("المصباح", "Light bulb"), ("شاشة الهاتف", "Phone screen"),
            ("النظارات", "Eyeglasses"), ("حوض السمك", "Aquarium"), ("المزهرية", "Vase"),
            ("الإبريق الزجاجي", "Pitcher"), ("الساعة الرملية", "Hourglass"),
        ],
    ),
    (
        "كلمات عربية تُقرأ من اليمين واليسار بنفس الحروف (مقلوبها مثلها)",
        [
            ("باب", "Bab"), ("خوخ", "Khokh"), ("توت", "Toot"), ("دود", "Dood"),
            ("ليل", "Layl"), ("رادار", "Radar"), ("نون", "Noon"), ("ميم", "Meem"),
            ("واو", "Waw"), ("ساس", "Sas"), ("سلس", "Salis"), ("قلق", "Qalaq"),
        ],
    ),
    (
        "أشياء تطير في السماء وليس لها أجنحة",
        [
            ("السحاب", "Clouds"), ("البالون", "Balloon"), ("المنطاد", "Hot air balloon"),
            ("الصاروخ", "Rocket"), ("القمر الصناعي", "Satellite"), ("الطائرة الورقية", "Kite"),
            ("الشهب", "Meteors"), ("الدخان", "Smoke"), ("الغبار", "Dust"),
            ("الفقاعات", "Bubbles"), ("الهليكوبتر", "Helicopter"), ("البذور الطائرة", "Dandelion seeds"),
        ],
    ),
    (
        "أشياء تدور حول نفسها أو بشكل دائري باستمرار",
        [
            ("الأرض", "Earth"), ("الساعة", "Clock hands"), ("المروحة", "Fan"), ("العجلة", "Wheel"),
            ("الغسالة", "Washing machine"), ("الإعصار", "Tornado"), ("الدوامة", "Whirlpool"),
            ("الاسطوانة", "Record disc"), ("الترس", "Gear"), ("الخلاط", "Blender blade"),
            ("الأرجوحة الدوارة", "Merry-go-round"), ("البوصلة", "Compass needle"),
        ],
    ),
    (
        "أشياء لها رقبة وليس لها رأس",
        [
            ("الزجاجة", "Bottle"), ("القنينة", "Flask"), ("الإبريق", "Pitcher"), ("القميص", "Shirt"),
            ("الكنزة", "Sweater"), ("الجيتار", "Guitar"), ("العود", "Oud"), ("الكمان", "Violin"),
            ("المزهرية", "Vase"), ("القمع", "Funnel"), ("المصباح", "Lamp neck"), ("البالون", "Balloon neck"),
        ],
    ),
    (
        "أشياء لها أرجل ولا تمشي",
        [
            ("الطاولة", "Table"), ("الكرسي", "Chair"), ("السرير", "Bed"), ("الأريكة", "Sofa"),
            ("المكتب", "Desk"), ("الحامل الثلاثي", "Tripod"), ("السلم", "Ladder"),
            ("المقعد", "Bench"), ("البيانو", "Grand piano"), ("طاولة الكي", "Ironing board"),
            ("المنضدة", "Stand"), ("البوصلة الهندسية", "Compass divider"),
        ],
    ),
    (
        "أشياء نجدها داخل الحقيبة المدرسية",
        [
            ("كتاب", "Book"), ("دفتر", "Notebook"), ("قلم رصاص", "Pencil"), ("قلم حبر", "Pen"),
            ("ممحاة", "Eraser"), ("مبراة", "Sharpener"), ("مسطرة", "Ruler"), ("مقلمة", "Pencil case"),
            ("مقص", "Scissors"), ("ألوان", "Crayons"), ("آلة حاسبة", "Calculator"),
            ("زجاجة ماء", "Water bottle"), ("صندوق غداء", "Lunchbox"), ("مناديل", "Tissues"),
        ],
    ),
    (
        "أشياء خضراء اللون في الطبيعة والمطبخ",
        [
            ("النعناع", "Mint"), ("البقدونس", "Parsley"), ("السبانخ", "Spinach"), ("الخس", "Lettuce"),
            ("الخيار", "Cucumber"), ("الفلفل الأخضر", "Green pepper"), ("الأفوكادو", "Avocado"),
            ("الكيوي", "Kiwi"), ("البروكلي", "Broccoli"), ("البازلاء", "Peas"),
            ("الزيتون الأخضر", "Green olives"), ("الكوسا", "Zucchini"), ("أوراق الأشجار", "Tree leaves"),
            ("الطحالب", "Algae"), ("الصبار", "Cactus"),
        ],
    ),
    (
        "أشياء مصنوعة من الورق أو الكرتون",
        [
            ("الكتاب", "Book"), ("الصحيفة", "Newspaper"), ("المجلة", "Magazine"), ("الدفتر", "Notebook"),
            ("الظرف", "Envelope"), ("الطابع البريدي", "Stamp"), ("المناديل الورقية", "Tissues"),
            ("النقود الورقية", "Banknotes"), ("التذكرة", "Ticket"), ("الخريطة", "Paper map"),
            ("الصندوق الكرتوني", "Cardboard box"), ("الفاتورة", "Receipt"), ("ورق اللعب", "Playing cards"),
        ],
    ),
    (
        "أشياء تُقاس باللتر أو المليلتر",
        [
            ("الماء", "Water"), ("الحليب", "Milk"), ("العصير", "Juice"), ("الزيت", "Oil"),
            ("البنزين", "Gasoline"), ("الديزل", "Diesel"), ("العطر", "Perfume"), ("الشامبو", "Shampoo"),
            ("الخل", "Vinegar"), ("الدواء السائل", "Liquid medicine"), ("الحساء", "Soup"), ("المشروبات الغازية", "Soda"),
        ],
    ),
    (
        "أشياء تُفتح وتُغلق يومياً",
        [
            ("الباب", "Door"), ("النافذة", "Window"), ("الثلاجة", "Fridge"), ("الكتاب", "Book"),
            ("الحقيبة", "Bag"), ("العين", "Eye"), ("الفم", "Mouth"), ("الهاتف", "Phone"),
            ("الحنفية", "Faucet"), ("المظلة", "Umbrella"), ("الستارة", "Curtain"),
            ("الدرج", "Drawer"), ("المتجر", "Shop"), ("الحاسوب المحمول", "Laptop"),
        ],
    ),
    (
        "أشياء صفراء اللون من الطبيعة والطعام",
        [
            ("الليمون", "Lemon"), ("الموز", "Banana"), ("الأناناس", "Pineapple"), ("الذرة", "Corn"),
            ("الشمس", "Sun"), ("الذهب", "Gold"), ("الكبريت", "Sulfur"), ("عباد الشمس", "Sunflower"),
            ("الزعفران", "Saffron"), ("الجبن الشيدر", "Cheddar cheese"), ("الكركم", "Turmeric"),
            ("المانجو", "Mango"), ("صفار البيض", "Egg yolk"), ("النرجس", "Daffodil"),
        ],
    ),
]

# Arabic Lexical Categories (for Languages & Words + Riddles)
ARABIC_MONTHS_HIJRI = [
    ("محرم", "Muharram"), ("صفر", "Safar"), ("ربيع الأول", "Rabi al-Awwal"), ("ربيع الآخر", "Rabi al-Thani"),
    ("جمادى الأولى", "Jumada al-Ula"), ("جمادى الآخرة", "Jumada al-Akhirah"), ("رجب", "Rajab"),
    ("شعبان", "Shaban"), ("رمضان", "Ramadan"), ("شوال", "Shawwal"), ("ذو القعدة", "Dhu al-Qadah"), ("ذو الحجة", "Dhu al-Hijjah"),
]

ARABIC_MONTHS_GREGORIAN = [
    ("يناير", "January", ["جانفي", "كانون الثاني"]),
    ("فبراير", "February", ["فيفري", "شباط"]),
    ("مارس", "March", ["آذار"]),
    ("أبريل", "April", ["أفريل", "نيسان"]),
    ("مايو", "May", ["ماي", "أيار"]),
    ("يونيو", "June", ["جوان", "حزيران"]),
    ("يوليو", "July", ["جويلية", "تموز"]),
    ("أغسطس", "August", ["أوت", "آب"]),
    ("سبتمبر", "September", ["أيلول"]),
    ("أكتوبر", "October", ["تشرين الأول"]),
    ("نوفمبر", "November", ["تشرين الثاني"]),
    ("ديسمبر", "December", ["كانون الأول"]),
]
