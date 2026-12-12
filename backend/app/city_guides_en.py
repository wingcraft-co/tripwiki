"""English practical travel guides for all 40 destinations. Zero middle dots."""
from __future__ import annotations

CITY_GUIDES_EN: dict[str, dict] = {
    "jp-tokyo": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Narita International Airport (NRT)",
                "mode": "Keisei Skyliner or Narita Express (N'EX)",
                "duration": "About 41 min to Ueno / 60 min to Tokyo Station",
                "fare": "Approx. JPY 2,500~3,300 (one-way reference)",
                "note": "Late arrivals after 23:00 may miss the last train; check airport limousine buses or a nearby hotel.",
            },
            {
                "airport": "Haneda Airport (HND)",
                "mode": "Tokyo Monorail or Keikyu Line",
                "duration": "About 15~25 min to Hamamatsucho or Shinagawa",
                "fare": "Approx. JPY 330~520 (one-way reference)",
                "note": "Very close to central Tokyo; tap Suica or PASMO directly at the gate.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (ramen, set meal)", "range": "JPY 1,000~1,800", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "JPY 450~700", "basis": "Local reference"},
            {"item": "Subway single ride", "range": "JPY 180~330", "basis": "Distance-based"},
            {"item": "Airport to city center", "range": "JPY 330~3,300", "basis": "Varies by airport/line"},
        ],
        "local_pitfalls": [
            {"when": "Choosing Narita vs Haneda", "tip": "Transfer time and fare differ significantly between NRT and HND. Match your rail line to your hotel area (Shinjuku, Ueno, Ginza)."},
            {"when": "Cash-only eateries and table charge", "tip": "Cards and Apple Wallet Suica work widely, but small ramen shops may be cash-only and izakayas often add an otoshi table charge."},
        ],
        "faqs": [
            {"q": "How much cash should I carry in Tokyo?", "a": "Cards and transit IC cards cover convenience stores, malls, and chains, but keeping JPY 2,000~3,000 per day in cash helps for small shops, shrines, and coin lockers."},
            {"q": "Can I use my charger and hair dryer in Tokyo?", "a": "Tokyo uses 100V / 50Hz with Type A/B outlets. Dual-voltage (100~240V) phone and laptop chargers work with a pin adapter if needed, while single-voltage 220V hair tools will not run safely."},
            {"q": "How do I get a Tokyo transit card?", "a": "iPhone users can add and top up digital Suica or PASMO directly in Apple Wallet. Non-Japanese Android users should buy a physical Welcome Suica or PASMO at the airport or major stations."},
        ],
    },
    "jp-osaka": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Kansai International Airport (KIX)",
                "mode": "Nankai Rapi:t Express or Airport Express",
                "duration": "About 38 min by Rapi:t / 45 min by Express to Namba",
                "fare": "Express approx. JPY 970 / Rapi:t approx. JPY 1,490 (one-way)",
                "note": "Rapi:t requires a reserved limited-express seat ticket. For Umeda or Kyoto, JR Haruka or limousine buses are convenient.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (okonomiyaki, rice bowl)", "range": "JPY 950~1,700", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "JPY 420~650", "basis": "Local reference"},
            {"item": "Osaka Metro single ride", "range": "JPY 190~390", "basis": "Distance-based"},
            {"item": "KIX Airport to Namba", "range": "JPY 970~1,490", "basis": "Varies by train type"},
        ],
        "local_pitfalls": [
            {"when": "Limited express surcharge from KIX", "tip": "Tapping ICOCA alone does not cover Nankai Rapi:t or JR Haruka express fees. Check platform signs for regular Airport Express vs limited express."},
            {"when": "Dotonbori street food stalls", "tip": "Many takoyaki stalls and small Kuromon Market vendors prefer cash; carry small bills and coins."},
        ],
        "faqs": [
            {"q": "Rapi:t vs regular Airport Express to Namba?", "a": "The time difference is only 7~10 minutes. Choose Rapi:t for reserved seats with luggage, or Airport Express for lower cost and frequent departures."},
            {"q": "Does one transit card work for Osaka, Kyoto, and Kobe?", "a": "Yes, ICOCA or Suica works across Osaka Metro, JR West, Hankyu, Hanshin, and Keihan local lines."},
            {"q": "Which side do people stand on Osaka escalators?", "a": "Unlike Tokyo, Osaka riders stand on the right and leave the left side clear for walking."},
        ],
    },
    "jp-fukuoka": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Fukuoka Airport (FUK)",
                "mode": "Free terminal shuttle + Subway Airport Line (or direct bus)",
                "duration": "About 15~25 min to Hakata / 20~30 min to Tenjin",
                "fare": "Subway approx. JPY 260 / direct bus approx. JPY 310 (one-way)",
                "note": "The subway station is at the Domestic Terminal; take the free 10-minute shuttle from International arrivals, or grab a direct bus or taxi.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (Hakata ramen, set meal)", "range": "JPY 900~1,600", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "JPY 420~620", "basis": "Local reference"},
            {"item": "City subway or bus ride", "range": "JPY 210~300", "basis": "Local reference"},
            {"item": "Airport to Hakata Station", "range": "JPY 260~1,800", "basis": "Bus, subway, or taxi"},
        ],
        "local_pitfalls": [
            {"when": "International terminal subway transfer", "tip": "With 3~4 travelers and large suitcases, a direct taxi from the International Terminal to Hakata (JPY 1,500~2,000) is often easier than the shuttle transfer."},
            {"when": "Yatai food stalls and day trips", "tip": "Nakasu yatai stalls and small shops in Yufuin or Dazaifu frequently require cash."},
        ],
        "faqs": [
            {"q": "How much is a taxi from Fukuoka Airport to Hakata?", "a": "In normal traffic it takes about 15 minutes and costs roughly JPY 1,500~2,000."},
            {"q": "Should I book Yufuin or Beppu buses in advance?", "a": "Yes, highway buses from Hakata Bus Terminal and the Yufuin no Mori train often sell out on weekends and holidays."},
            {"q": "Can I tap a contactless credit card on Fukuoka Subway?", "a": "Contactless tap is supported on select card networks, though keeping an IC card or small cash backup is safest."},
        ],
    },
    "jp-sapporo": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "New Chitose Airport (CTS)",
                "mode": "JR Rapid Airport train or Airport Limousine Bus",
                "duration": "About 37~40 min by JR / 70~80 min by bus to Sapporo Station",
                "fare": "JR non-reserved approx. JPY 1,150 / bus approx. JPY 1,300",
                "note": "In heavy winter snow, JR trains may experience delays; allow extra buffer time for flights.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (soup curry, ramen)", "range": "JPY 1,200~2,500", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "JPY 450~650", "basis": "Local reference"},
            {"item": "Sapporo Subway single ride", "range": "JPY 210~380", "basis": "Distance-based"},
            {"item": "CTS Airport to Sapporo Station", "range": "JPY 1,150~1,990", "basis": "Standard or u-seat"},
        ],
        "local_pitfalls": [
            {"when": "Icy winter sidewalks", "tip": "Packed snow and black ice make central sidewalks very slippery from December to March; wear grip boots or attachable ice cleats."},
            {"when": "Cold-weather battery drain", "tip": "Sub-zero temperatures drain phone batteries rapidly; carry a power bank in an inside jacket pocket."},
        ],
        "faqs": [
            {"q": "Is the JR u-seat worth booking from New Chitose Airport?", "a": "During snow festival season or peak afternoon arrivals, paying the small seat reservation fee guarantees a seat with luggage space."},
            {"q": "Can I walk underground between Sapporo Station and Susukino?", "a": "Yes, the Chi-Ka-Ho underground walkway connects Sapporo Station, Odori, and Susukino comfortably out of the snow."},
            {"q": "Do I need cash for Otaru or Biei day trips?", "a": "Central Sapporo is card-friendly, but smaller eateries and rural stops in Biei or Otaru still appreciate cash."},
        ],
    },
    "jp-okinawa": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Naha Airport (OKA)",
                "mode": "Yui Rail Monorail or Resort Limousine Bus",
                "duration": "About 13 min to Kokusai-dori (Kencho-mae)",
                "fare": "Yui Rail approx. JPY 290 / resort bus approx. JPY 1,500~2,500",
                "note": "Central and northern beaches (Chatan, Onna, Nago) are best reached by rental car or pre-booked airport limousine bus.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (Okinawa soba, set meal)", "range": "JPY 900~1,600", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "JPY 450~680", "basis": "Local reference"},
            {"item": "Yui Rail single ride", "range": "JPY 250~390", "basis": "Distance-based"},
            {"item": "Airport to Kokusai-dori", "range": "JPY 290~1,500", "basis": "Monorail or taxi"},
        ],
        "local_pitfalls": [
            {"when": "International Driving Permit for car rentals", "tip": "Japan requires a 1949 Geneva Convention International Driving Permit alongside your home license to rent a car."},
            {"when": "Strong subtropical sun and typhoons", "tip": "UV levels are intense year-round and late summer to autumn brings typhoon risks; monitor forecasts closely."},
        ],
        "faqs": [
            {"q": "Do I need a rental car in Okinawa?", "a": "You can explore Naha by Yui Rail, but a rental car or guided day tour is much easier for Churaumi Aquarium and northern beaches."},
            {"q": "Does Suica work on Okinawa's Yui Rail?", "a": "Yes, major Japanese IC cards like Suica, PASMO, and ICOCA work on Yui Rail gates."},
            {"q": "When is beach swimming season in Okinawa?", "a": "Most official beaches open from April through October, though warm days occur well outside summer."},
        ],
    },
    "tw-taipei": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Taoyuan International Airport (TPE)",
                "mode": "Taoyuan Airport MRT (Express or Commuter)",
                "duration": "About 35~38 min Express (50 min Commuter) to Taipei Main Station",
                "fare": "Approx. TWD 160 (one-way reference)",
                "note": "Purple Express trains stop at fewer stations and have luggage racks. Late-night arrivals can take 24-hour airport buses or taxis.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (beef noodles, braised pork rice)", "range": "TWD 120~280", "basis": "Local reference"},
            {"item": "Bubble tea or cafe drink", "range": "TWD 65~150", "basis": "Local reference"},
            {"item": "Taipei MRT single ride", "range": "TWD 20~65", "basis": "Distance-based"},
            {"item": "TPE Airport to Taipei Main", "range": "TWD 160~1,400", "basis": "MRT or taxi"},
        ],
        "local_pitfalls": [
            {"when": "No food or drink on Taipei MRT", "tip": "Eating, drinking (even plain water), or chewing gum past the yellow line inside MRT stations carries strict fines."},
            {"when": "Night markets are cash-first", "tip": "EasyCard works at transit and convenience stores, but night market stalls and traditional eateries mostly accept cash."},
        ],
        "faqs": [
            {"q": "Where can I buy and top up an EasyCard?", "a": "Buy an EasyCard at Taoyuan Airport MRT counters or any 7-Eleven and FamilyMart, and top up with cash at station kiosks."},
            {"q": "Is the Taiwan Arrival Card (TWAC) mandatory?", "a": "Yes, eligible foreign visitors submit the free online TWAC before or upon arrival via Taiwan's official immigration portal."},
            {"q": "Does Taipei rain frequently?", "a": "Yes, sudden showers are common year-round; carrying a compact folding umbrella is always smart."},
        ],
    },
    "hk-hongkong": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Hong Kong International Airport (HKG)",
                "mode": "Airport Express (AEL) or Cityflyer A-series Bus",
                "duration": "About 24 min to Hong Kong Station (AEL) / 45~60 min by A21 bus to Tsim Sha Tsui",
                "fare": "AEL approx. HKD 105~115 / A-bus approx. HKD 34~45",
                "note": "Airport Express is fastest and avoids traffic; A21 bus drops directly along Nathan Road in Kowloon for much less.",
            },
        ],
        "price_anchors": [
            {"item": "Cha chaan teng or dim sum meal", "range": "HKD 60~140", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "HKD 38~55", "basis": "Local reference"},
            {"item": "MTR subway or tram ride", "range": "HKD 3~18", "basis": "Mode/distance-based"},
            {"item": "Airport to city center", "range": "HKD 34~115", "basis": "Bus or Airport Express"},
        ],
        "local_pitfalls": [
            {"when": "10% restaurant service charge", "tip": "Sit-down restaurants typically add a 10% service charge automatically; extra tipping is not required."},
            {"when": "Octopus card vs cash", "tip": "Octopus (physical or Apple Pay) works on nearly all transit and chains, while classic dim sum spots and red taxis often still prefer cash."},
        ],
        "faqs": [
            {"q": "Can I use Apple Pay for Hong Kong transit?", "a": "Yes, you can add an Octopus card in Apple Wallet or tap contactless Visa/Mastercard on MTR blue gates and most buses."},
            {"q": "What plug adapter do I need in Hong Kong?", "a": "Hong Kong uses UK-style 3-pin Type G sockets at 220V / 50Hz."},
            {"q": "Is the Airport Express worth it for groups?", "a": "Group tickets for 2~4 riders are discounted at station counters, or a shared taxi/pre-booked transfer can be competitive."},
        ],
    },
    "cn-shanghai": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Shanghai Pudong International Airport (PVG)",
                "mode": "Maglev + Metro Line 2, Metro Line 2 direct, or DiDi ride-hail",
                "duration": "About 45 min via Maglev + Line 2 / 50~70 min by car",
                "fare": "Metro approx. CNY 7 / Maglev CNY 50 / ride-hail CNY 150~220",
                "note": "Set up Alipay or WeChat Pay before landing so you can buy transit QR tickets or hail DiDi smoothly.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (xiaolongbao, noodles)", "range": "CNY 35~85", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "CNY 15~38", "basis": "Local reference"},
            {"item": "Shanghai Metro single ride", "range": "CNY 3~7", "basis": "Distance-based"},
            {"item": "Pudong Airport to downtown", "range": "CNY 7~220", "basis": "Metro, Maglev, or car"},
        ],
        "local_pitfalls": [
            {"when": "Mobile payments are essential", "tip": "Link your international Visa or Mastercard to Alipay and WeChat Pay before departure; cash and foreign physical cards are often declined."},
            {"when": "Internet access and maps", "tip": "International roaming or a travel eSIM bypasses local firewall blocks; Apple Maps or Amap work better than Google Maps in China."},
        ],
        "faqs": [
            {"q": "Do I need a VPN if I use a travel eSIM in Shanghai?", "a": "Most international travel eSIMs route traffic outside mainland China so Western apps work, though verify this with your eSIM provider before flying."},
            {"q": "How do I ride the Shanghai Metro as a foreigner?", "a": "Activate the Shanghai Metro transport QR code inside Alipay, or buy single-journey tickets at station machines."},
            {"q": "Is tap water safe to drink in Shanghai?", "a": "No, always drink bottled or boiled water."},
        ],
    },
    "cn-beijing": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Beijing Capital International Airport (PEK)",
                "mode": "Capital Airport Express train or taxi/DiDi",
                "duration": "About 25~30 min to Dongzhimen Station",
                "fare": "Airport Express CNY 25 / taxi approx. CNY 100~150",
                "note": "Connects directly to Metro Line 2 and Line 13 at Dongzhimen.",
            },
            {
                "airport": "Beijing Daxing International Airport (PKX)",
                "mode": "Daxing Airport Express train",
                "duration": "About 20 min to Caoqiao Station",
                "fare": "Standard class CNY 35 (one-way reference)",
                "note": "Fastest way into south Beijing; transfer to Line 10 or Line 19 at Caoqiao.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (noodles, dumplings)", "range": "CNY 35~80", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "CNY 15~32", "basis": "Local reference"},
            {"item": "Beijing Subway single ride", "range": "CNY 3~7", "basis": "Distance-based"},
            {"item": "Airport to city center", "range": "CNY 25~150", "basis": "Express train or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Advance reservations for major landmarks", "tip": "The Forbidden City, Tiananmen Square, and National Museum require real-name passport reservations days ahead via official mini-programs or websites."},
            {"when": "Carry your passport daily", "tip": "Major attractions, train stations, and security checkpoints require your original physical passport."},
        ],
        "faqs": [
            {"q": "Can I pay with foreign credit cards in Beijing?", "a": "Subway gates support contactless foreign cards on select networks, but Alipay and WeChat Pay linked to your foreign card are essential everywhere else."},
            {"q": "Which airport is closer to central Beijing?", "a": "Capital Airport (PEK) is closer to the northeast core, while Daxing (PKX) is south of the city with a fast 20-minute express rail link."},
            {"q": "When is the best time to visit Beijing?", "a": "Spring (April~May) and autumn (September~October) offer mild, clear weather compared to hot summers and freezing winters."},
        ],
    },
    "vn-danang": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Da Nang International Airport (DAD)",
                "mode": "Grab ride-hail or metered taxi",
                "duration": "About 10~15 min to Han River / 15~20 min to My Khe Beach",
                "fare": "Grab approx. VND 80,000~150,000 (small airport toll extra)",
                "note": "The airport sits right next to the city; confirm the pickup pillar inside the Grab app and ignore unofficial touts.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (pho, banh mi, mi quang)", "range": "VND 45,000~150,000", "basis": "Local reference"},
            {"item": "Local cafe drink", "range": "VND 35,000~75,000", "basis": "Local reference"},
            {"item": "Short Grab ride in city", "range": "VND 40,000~90,000", "basis": "App estimate"},
            {"item": "Airport to My Khe Beach", "range": "VND 80,000~150,000", "basis": "Grab reference"},
        ],
        "local_pitfalls": [
            {"when": "VND zero confusion", "tip": "Vietnamese Dong notes have many zeros (e.g., 50,000 vs 500,000 VND); double-check bill colors and digits before handing over cash."},
            {"when": "Central Vietnam rainy season", "tip": "October through December brings heavy rain and occasional typhoons; February to August is drier and sunnier."},
        ],
        "faqs": [
            {"q": "How far is Hoi An from Da Nang?", "a": "Hoi An Ancient Town is about 40~50 minutes south by Grab or private car (approx. VND 350,000~450,000 one way)."},
            {"q": "Can I pay with credit cards in Da Nang?", "a": "Resorts, malls, and Grab accept cards, but local eateries, markets, and spas expect VND cash."},
            {"q": "Is tap water drinkable in Da Nang?", "a": "No, always drink bottled water."},
        ],
    },
    "vn-nhatrang": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Cam Ranh International Airport (CXR)",
                "mode": "Pre-booked transfer, Grab, or airport shuttle bus",
                "duration": "About 40~50 min to Nha Trang city (10~15 min to Cam Ranh resorts)",
                "fare": "Private car/Grab to city approx. VND 300,000~450,000",
                "note": "Verify whether your hotel is in downtown Nha Trang or the Cam Ranh resort strip before booking transport.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (bun cha, seafood)", "range": "VND 50,000~200,000", "basis": "Local reference"},
            {"item": "Local cafe drink", "range": "VND 35,000~75,000", "basis": "Local reference"},
            {"item": "Short Grab ride in city", "range": "VND 35,000~80,000", "basis": "App estimate"},
            {"item": "Cam Ranh Airport to city", "range": "VND 300,000~450,000", "basis": "Per vehicle"},
        ],
        "local_pitfalls": [
            {"when": "Cam Ranh vs Nha Trang city", "tip": "Cam Ranh resorts are 40 minutes south of downtown restaurants; plan shuttle or car costs if staying at Cam Ranh."},
            {"when": "Seafood pricing by weight", "tip": "At local seafood stalls, confirm whether listed prices are per 100g or per kg before ordering."},
        ],
        "faqs": [
            {"q": "Does Grab work from Cam Ranh Airport?", "a": "Yes, Grab operates at CXR, though pre-booked private transfers can be convenient for late-night arrivals."},
            {"q": "When is the dry season in Nha Trang?", "a": "January through August is generally sunny and calm; October to December is the main rainy period."},
            {"q": "Should I bring cash to Nha Trang?", "a": "Yes, carry VND cash for markets, street food, and island tour incidentals."},
        ],
    },
    "vn-phuquoc": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Phu Quoc International Airport (PQC)",
                "mode": "Grab, hotel shuttle, or metered taxi",
                "duration": "15~20 min to Duong Dong / 25~35 min to Sunset Town / 45~55 min to North resorts",
                "fare": "Central approx. VND 150,000~220,000 / North approx. VND 450,000~600,000",
                "note": "Many large resorts in the north and south offer complimentary scheduled airport shuttles; reserve with your hotel in advance.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (bun quay, seafood)", "range": "VND 60,000~220,000", "basis": "Local reference"},
            {"item": "Cafe drink", "range": "VND 45,000~85,000", "basis": "Local reference"},
            {"item": "Grab ride within zone", "range": "VND 50,000~120,000", "basis": "App estimate"},
            {"item": "Airport to North/South resorts", "range": "VND 250,000~600,000", "basis": "Distance-based"},
        ],
        "local_pitfalls": [
            {"when": "Long north-to-south island drives", "tip": "Phu Quoc stretches over 50 km from north to south; group sightseeing by region to avoid spending hours in transit."},
            {"when": "Tropical mosquitoes and humidity", "tip": "Pack insect repellent for evening night markets and outdoor dining."},
        ],
        "faqs": [
            {"q": "Does Phu Quoc have a special visa exemption?", "a": "Direct international arrivals staying strictly on Phu Quoc island often qualify for a 30-day visa exemption; verify current rules with Vietnam Immigration before flying."},
            {"q": "When is the best weather in Phu Quoc?", "a": "November to April is the dry season with calm seas ideal for snorkeling."},
            {"q": "Are VinBus free electric buses available?", "a": "Yes, VinBus runs green electric shuttle routes connecting the airport, Duong Dong, and northern attractions."},
        ],
    },
    "vn-hanoi": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Noi Bai International Airport (HAN)",
                "mode": "Express Bus 86 or Grab ride-hail",
                "duration": "About 40~55 min to Hoan Kiem Old Quarter",
                "fare": "Bus 86 VND 45,000 / Grab approx. VND 300,000~420,000",
                "note": "Orange Express Bus 86 has luggage space and stops directly near Hoan Kiem Lake and Hanoi Railway Station.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (pho, bun cha)", "range": "VND 50,000~110,000", "basis": "Local reference"},
            {"item": "Cafe or egg coffee", "range": "VND 40,000~70,000", "basis": "Local reference"},
            {"item": "City Grab ride", "range": "VND 35,000~90,000", "basis": "App estimate"},
            {"item": "Noi Bai Airport to Old Quarter", "range": "VND 45,000~420,000", "basis": "Bus 86 or Grab"},
        ],
        "local_pitfalls": [
            {"when": "Crossing Old Quarter streets", "tip": "Walk slowly and steadily across traffic so motorbikes can smoothly predict your path and steer around you."},
            {"when": "Cool winter months", "tip": "Unlike southern Vietnam, Hanoi drops to 12~16 C from December to February; pack a light jacket."},
        ],
        "faqs": [
            {"q": "How do I get from Hanoi to Ha Long Bay?", "a": "Highway transfers take about 2.5~3 hours each way and are typically bundled with day or overnight cruises."},
            {"q": "Is the Old Quarter walkable?", "a": "Yes, Hoan Kiem Lake and surrounding Old Quarter streets are compact, with weekend pedestrian zones."},
            {"q": "Should I use Grab or street taxis in Hanoi?", "a": "Grab shows upfront pricing and avoids meter misunderstandings; if taking a taxi, choose reputable brands like Mai Linh or Xanh SM."},
        ],
    },
    "vn-hochiminh": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Tan Son Nhat International Airport (SGN)",
                "mode": "Grab ride-hail or official taxi",
                "duration": "About 25~45 min to District 1 (Ben Thanh area)",
                "fare": "Grab approx. VND 130,000~220,000 (airport gate fee extra)",
                "note": "Check the designated Grab pickup lane outside the international terminal and verify the license plate before boarding.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (pho, banh mi, com tam)", "range": "VND 50,000~120,000", "basis": "Local reference"},
            {"item": "Vietnamese iced coffee", "range": "VND 45,000~80,000", "basis": "Local reference"},
            {"item": "City Grab ride", "range": "VND 35,000~100,000", "basis": "App estimate"},
            {"item": "SGN Airport to District 1", "range": "VND 130,000~220,000", "basis": "Grab reference"},
        ],
        "local_pitfalls": [
            {"when": "Phone snatching near curbs", "tip": "Avoid holding your phone loosely near the street edge while checking maps; step back onto the sidewalk."},
            {"when": "Immigration queues at SGN", "tip": "Peak international arrival waves can take 45~90 minutes at immigration; allow plenty of buffer time."},
        ],
        "faqs": [
            {"q": "What is the best area to stay in Ho Chi Minh City?", "a": "District 1 puts you close to major landmarks, cafes, and restaurants, while District 3 and Thao Dien offer quieter local neighborhoods."},
            {"q": "Can I use cards in Ho Chi Minh City?", "a": "Malls, hotels, modern cafes, and Grab take cards, while markets and street vendors require VND cash."},
            {"q": "When is the dry season in Ho Chi Minh City?", "a": "December through April is dry and warm; May through November brings short afternoon tropical downpours."},
        ],
    },
    "th-bangkok": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Suvarnabhumi Airport (BKK)",
                "mode": "Airport Rail Link (ARL) or Grab/metered taxi",
                "duration": "About 26 min by ARL to Phaya Thai / 45~75 min by car",
                "fare": "ARL approx. THB 45 / taxi or Grab approx. THB 350~550 (tolls extra)",
                "note": "During rush hour (16:00~20:00), Airport Rail Link into Phaya Thai + BTS Skytrain is dramatically faster than road traffic.",
            },
            {
                "airport": "Don Mueang International Airport (DMK)",
                "mode": "SRT Red Line train, A1/A2 bus, or Grab/taxi",
                "duration": "About 35~60 min to central Bangkok",
                "fare": "Bus THB 30 / Red Line THB 33 / car approx. THB 300~450",
                "note": "Used mainly by regional low-cost carriers; double-check which Bangkok airport your flight uses.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (pad thai, food court)", "range": "THB 80~250", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "THB 65~130", "basis": "Local reference"},
            {"item": "BTS or MRT single ride", "range": "THB 17~62", "basis": "Distance-based"},
            {"item": "BKK Airport to city center", "range": "THB 45~550", "basis": "Train or car"},
        ],
        "local_pitfalls": [
            {"when": "Temple dress codes", "tip": "Grand Palace and Wat Pho strictly enforce covered shoulders and knees for all visitors."},
            {"when": "Metered taxis vs Grab/Bolt", "tip": "Insist on the meter in street taxis or use Grab/Bolt for transparent upfront fares, especially around tourist districts."},
        ],
        "faqs": [
            {"q": "Can I tap a credit card on Bangkok MRT and BTS?", "a": "Contactless Visa/Mastercard works directly on MRT subway gates, while BTS Skytrain still requires a Rabbit Card or single-journey token."},
            {"q": "Is the Thailand Digital Arrival Card (TDAC) required?", "a": "Yes, foreign travelers must submit the free online TDAC within 3 days before arrival on Thailand's official immigration website."},
            {"q": "How should I prepare for Bangkok heat?", "a": "Wear breathable clothing, carry water, and plan outdoor temple visits in the morning."},
        ],
    },
    "th-chiangmai": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Chiang Mai International Airport (CNX)",
                "mode": "Grab, Bolt, or official airport taxi",
                "duration": "About 10~15 min to Nimman / 15~20 min to Old City",
                "fare": "Approx. THB 120~200 (one-way reference)",
                "note": "Very close to central Chiang Mai; airport taxi counters offer fixed flat-rate tickets into town.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (khao soi, noodles)", "range": "THB 60~180", "basis": "Local reference"},
            {"item": "Specialty cafe drink", "range": "THB 65~120", "basis": "Local reference"},
            {"item": "Short Bolt or songthaew ride", "range": "THB 30~100", "basis": "Local reference"},
            {"item": "Airport to Nimman/Old City", "range": "THB 120~200", "basis": "Car or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Seasonal haze (burning season)", "tip": "Air quality (PM2.5) can spike heavily from February to April; check live AQI in TripWiki before booking spring dates."},
            {"when": "Cash for night markets and cafes", "tip": "Many beloved indie cafes and weekend walking streets prefer THB cash."},
        ],
        "faqs": [
            {"q": "Should I stay in Old City or Nimman?", "a": "Old City is walkable to historic temples and Sunday market, while Nimman is packed with specialty coffee shops and modern dining."},
            {"q": "Is Grab or Bolt cheaper in Chiang Mai?", "a": "Both operate widely and are inexpensive; Bolt often quotes slightly lower fares while Grab tends to have faster pickup."},
            {"q": "When is the best time to visit Chiang Mai?", "a": "November through January offers cool evenings, clear skies, and Yi Peng lantern festival."},
        ],
    },
    "th-phuket": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Phuket International Airport (HKT)",
                "mode": "Phuket Smart Bus, Grab/Bolt, or pre-booked car",
                "duration": "About 50~70 min to Patong / 45~60 min to Phuket Old Town",
                "fare": "Smart Bus THB 100 / private car or Grab approx. THB 700~1,100",
                "note": "Phuket Smart Bus runs along the west coast beaches (Kamala, Patong, Karon, Kata, Rawai) for a flat THB 100 fare.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (pad thai, fried rice)", "range": "THB 100~250", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "THB 70~130", "basis": "Local reference"},
            {"item": "Grab/Bolt between beaches", "range": "THB 200~500", "basis": "Distance-based"},
            {"item": "HKT Airport to Patong/Kata", "range": "THB 100~1,100", "basis": "Smart Bus or car"},
        ],
        "local_pitfalls": [
            {"when": "Island taxi pricing", "tip": "Local beach taxis can be expensive; compare Grab, Bolt, or InDrive before agreeing on a fare."},
            {"when": "Monsoon beach flags", "tip": "From May to October, red flags warn of strong rip currents on west-coast beaches; never swim where red flags are posted."},
        ],
        "faqs": [
            {"q": "When is the best season for Phuket island tours?", "a": "November through April brings calm seas and sunny weather for Phi Phi and Similan Islands excursions."},
            {"q": "Which Phuket beach suits families vs nightlife?", "a": "Kata, Karon, and Bang Tao are calmer for families, while Patong is the hub for nightlife."},
            {"q": "Do I need cash in Phuket?", "a": "Yes, keep THB cash for night markets, Smart Bus, street food, and island park fees."},
        ],
    },
    "sg-singapore": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Singapore Changi Airport (SIN)",
                "mode": "MRT East-West Line or taxi/Grab",
                "duration": "About 35~45 min by MRT / 25~30 min by car to Marina Bay",
                "fare": "MRT approx. SGD 2.2~2.5 / taxi approx. SGD 25~40 (late-night surcharge extra)",
                "note": "Tap any contactless Visa or Mastercard directly on MRT and bus readers; no separate transit card needed.",
            },
        ],
        "price_anchors": [
            {"item": "Hawker centre meal", "range": "SGD 6~12", "basis": "Local reference"},
            {"item": "Specialty cafe Americano", "range": "SGD 5~8", "basis": "Local reference"},
            {"item": "MRT or city bus ride", "range": "SGD 1.2~2.5", "basis": "Distance-based"},
            {"item": "Changi Airport to downtown", "range": "SGD 2.2~40", "basis": "MRT or taxi"},
        ],
        "local_pitfalls": [
            {"when": "SG Arrival Card before landing", "tip": "Submit the free SG Arrival Card online within 3 days before arrival on the official ICA website."},
            {"when": "Strict public regulations", "tip": "Vaping is strictly illegal, and eating/drinking on the MRT or littering carries heavy fines."},
        ],
        "faqs": [
            {"q": "Is tap water safe to drink in Singapore?", "a": "Yes, Singapore's tap water is clean and safe to drink directly."},
            {"q": "Do I need cash for hawker centres?", "a": "Most restaurants and MRT take contactless cards, though some older hawker stalls still accept cash only."},
            {"q": "What plug type does Singapore use?", "a": "Singapore uses UK-style 3-pin Type G sockets at 230V / 50Hz."},
        ],
    },
    "ph-cebu": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Mactan-Cebu International Airport (CEB)",
                "mode": "Grab ride-hail, resort shuttle, or airport taxi",
                "duration": "About 15~30 min to Mactan resorts / 40~65 min to Cebu City",
                "fare": "Mactan approx. PHP 200~400 / Cebu City approx. PHP 450~700",
                "note": "Allow extra time crossing the bridges between Mactan Island and Cebu City during peak traffic.",
            },
        ],
        "price_anchors": [
            {"item": "Casual restaurant meal", "range": "PHP 250~600", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "PHP 130~220", "basis": "Local reference"},
            {"item": "Short Grab ride", "range": "PHP 150~300", "basis": "App estimate"},
            {"item": "CEB Airport to Mactan/City", "range": "PHP 200~700", "basis": "Distance-based"},
        ],
        "local_pitfalls": [
            {"when": "Philippines eTravel registration", "tip": "Complete the free official eTravel QR code within 72 hours before departure; avoid paid third-party lookalike sites."},
            {"when": "Cash for island tours and tips", "tip": "Resorts accept cards, but local eateries, environmental fees, and boat tour tips require PHP cash."},
        ],
        "faqs": [
            {"q": "Is English widely spoken in Cebu?", "a": "Yes, English is an official language and is widely spoken across resorts, tours, and shops."},
            {"q": "Should I stay on Mactan Island or in Cebu City?", "a": "Stay on Mactan for beachfront resorts and island hopping; stay in Cebu City for malls, historic sites, and dining."},
            {"q": "Is tap water safe to drink in Cebu?", "a": "No, always drink bottled or purified water."},
        ],
    },
    "id-bali": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Ngurah Rai International Airport (DPS)",
                "mode": "Pre-booked private car or Grab/Gojek Airport Lounge",
                "duration": "25~50 min to Kuta/Seminyak / 50~80 min to Canggu / 75~110 min to Ubud",
                "fare": "Kuta/Seminyak approx. IDR 150,000~280,000 / Ubud approx. IDR 350,000~500,000",
                "note": "Bali traffic can double travel times in late afternoon; pre-booking a fixed-price driver or using the official Grab lounge saves hassle.",
            },
        ],
        "price_anchors": [
            {"item": "Warung or cafe meal", "range": "IDR 50,000~180,000", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "IDR 30,000~55,000", "basis": "Local reference"},
            {"item": "Short Grab or Gojek car ride", "range": "IDR 30,000~80,000", "basis": "App estimate"},
            {"item": "Airport to major areas", "range": "IDR 150,000~500,000", "basis": "Area-dependent"},
        ],
        "local_pitfalls": [
            {"when": "Avoid Bali Belly", "tip": "Never drink tap water; use bottled water even for brushing teeth and carry hand sanitizer."},
            {"when": "Nyepi Day of Silence", "tip": "Once a year in March, the entire island and airport shut down completely for 24 hours; check the Holidays section before booking March trips."},
        ],
        "faqs": [
            {"q": "What fees do foreign visitors pay when arriving in Bali?", "a": "Check your visa requirement (e-VOA or VOA is IDR 500,000 for 30 days for many nationalities), complete the free All Indonesia arrival declaration, and pay the Bali tourist levy (IDR 150,000) via Love Bali."},
            {"q": "Are Grab and Gojek available everywhere in Bali?", "a": "They work widely in Kuta, Seminyak, Canggu, and Ubud, though some local zones restrict pickups right outside hotels."},
            {"q": "When is Bali's dry season?", "a": "May through September is dry and pleasant; November through March is the wet monsoon season."},
        ],
    },
    "my-kotakinabalu": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Kota Kinabalu International Airport (BKI)",
                "mode": "Grab ride-hail or airport taxi",
                "duration": "About 15~20 min to Gaya Street or Tanjung Aru",
                "fare": "Grab approx. MYR 12~25 (one-way reference)",
                "note": "Very close to downtown and sunset beaches; Grab is fast and inexpensive.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (laksa, bak kut teh)", "range": "MYR 15~35", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "MYR 10~16", "basis": "Local reference"},
            {"item": "City Grab ride", "range": "MYR 7~18", "basis": "App estimate"},
            {"item": "Airport to city center", "range": "MYR 12~25", "basis": "Grab reference"},
        ],
        "local_pitfalls": [
            {"when": "Malaysia Digital Arrival Card (MDAC)", "tip": "Most foreign visitors must submit the free online MDAC within 3 days before arrival."},
            {"when": "Mosquitoes on evening river tours", "tip": "Bring insect repellent and light long sleeves for firefly and proboscis monkey river cruises."},
        ],
        "faqs": [
            {"q": "Is Kota Kinabalu safe for tourists?", "a": "Downtown Kota Kinabalu and nearby Tunku Abdul Rahman islands are popular tourist areas, though check official advisories regarding eastern Sabah coastal islands."},
            {"q": "How do I get around Kota Kinabalu?", "a": "Grab is the easiest and most affordable way to move between hotels, malls, and jetties."},
            {"q": "What plug adapter is needed in Malaysia?", "a": "Malaysia uses UK-style 3-pin Type G sockets at 240V / 50Hz."},
        ],
    },
    "my-kualalumpur": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Kuala Lumpur International Airport (KUL T1 / T2)",
                "mode": "KLIA Ekspres train or Grab ride-hail",
                "duration": "About 28~33 min by train to KL Sentral / 50~70 min by car",
                "fare": "KLIA Ekspres MYR 55 / Grab approx. MYR 65~95 (tolls extra)",
                "note": "KLIA Ekspres is fastest for solo travelers, while Grab is often cheaper for 2+ travelers heading directly to Bukit Bintang or KLCC.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (nasi lemak, laksa)", "range": "MYR 12~30", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "MYR 10~16", "basis": "Local reference"},
            {"item": "MRT/LRT or short Grab ride", "range": "MYR 2~20", "basis": "Mode-dependent"},
            {"item": "KLIA to city center", "range": "MYR 55~95", "basis": "Train or Grab"},
        ],
        "local_pitfalls": [
            {"when": "Terminal 1 vs Terminal 2 (klia2)", "tip": "KLIA T1 serves full-service airlines while T2 serves AirAsia and low-cost carriers; confirm your terminal before departure."},
            {"when": "Afternoon tropical downpours", "tip": "Short intense thunderstorms frequently hit in the afternoon; carry a compact umbrella."},
        ],
        "faqs": [
            {"q": "Do I need MDAC for Kuala Lumpur?", "a": "Yes, most foreign nationals must complete the free Malaysia Digital Arrival Card online within 3 days before arrival."},
            {"q": "Is Grab reliable in Kuala Lumpur?", "a": "Yes, Grab is widely available, inexpensive, and links cleanly to international credit cards."},
            {"q": "Is English widely spoken in Kuala Lumpur?", "a": "Yes, English is spoken almost everywhere in transit, malls, and restaurants."},
        ],
    },
    "fr-paris": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Charles de Gaulle Airport (CDG)",
                "mode": "RER B train or official flat-rate Paris taxi",
                "duration": "About 35~45 min by RER B / 45~70 min by taxi",
                "fare": "RER B approx. EUR 13 / official taxi Right Bank EUR 56, Left Bank EUR 65",
                "note": "Use only the official taxi queue outside arrivals; ignore drivers soliciting inside the terminal.",
            },
        ],
        "price_anchors": [
            {"item": "Bistro or casual meal", "range": "EUR 16~30", "basis": "Local reference"},
            {"item": "Espresso or Americano", "range": "EUR 3.5~6", "basis": "Local reference"},
            {"item": "Paris Metro single ticket", "range": "EUR 2.5", "basis": "Flat fare"},
            {"item": "CDG Airport to central Paris", "range": "EUR 13~65", "basis": "RER B or official taxi"},
        ],
        "local_pitfalls": [
            {"when": "Metro and landmark pickpockets", "tip": "Keep phones and wallets in zipped front-facing crossbody bags on RER B, Metro Line 1, and near Eiffel Tower or Louvre."},
            {"when": "Museum timed tickets", "tip": "Book Louvre, Orsay, Versailles, and Eiffel Tower slots weeks ahead; walk-up entry often sells out."},
        ],
        "faqs": [
            {"q": "How do I buy Paris Metro tickets on my phone?", "a": "Use the IDF Mobilites app or Apple Wallet Navigo card to load digital Metro and RER tickets without waiting at kiosks."},
            {"q": "Is tipping expected in Paris?", "a": "Service is included by law (service compris); leaving EUR 1~2 or rounding up for great table service is appreciated but optional."},
            {"q": "What plug adapter do I need in France?", "a": "France uses Type C and Type E sockets at 230V / 50Hz."},
        ],
    },
    "gb-london": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Heathrow Airport (LHR)",
                "mode": "Elizabeth line, Piccadilly line, or Heathrow Express",
                "duration": "About 30~35 min (Elizabeth line to Paddington) / 50~60 min (Piccadilly)",
                "fare": "Piccadilly approx. GBP 5.6 / Elizabeth line GBP 13.3 / Express GBP 25",
                "note": "Tap the same contactless credit card or Apple/Google Pay on all TfL Underground and bus readers for automatic daily fare capping.",
            },
        ],
        "price_anchors": [
            {"item": "Pub or casual restaurant meal", "range": "GBP 14~26", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "GBP 3.5~5", "basis": "Local reference"},
            {"item": "Tube or bus ride (Zones 1~2)", "range": "GBP 1.75~3.5", "basis": "Contactless fare"},
            {"item": "Heathrow to central London", "range": "GBP 5.6~25", "basis": "Varies by line"},
        ],
        "local_pitfalls": [
            {"when": "UK Electronic Travel Authorisation (ETA)", "tip": "Many visa-exempt visitors (including US, EU, and Korean passport holders) now require an approved UK ETA before boarding; apply via the official GOV.UK app."},
            {"when": "Curbside phone snatching", "tip": "Keep a firm grip on your phone near busy curbs in Soho, Oxford Street, and West End."},
        ],
        "faqs": [
            {"q": "Do I need an Oyster card in London?", "a": "No, tapping a contactless credit/debit card or phone gives the same daily fare cap as an Oyster card (just use the same card/device each tap)."},
            {"q": "Do London restaurants include service charge?", "a": "Most sit-down restaurants add an optional 12.5% service charge to the bill; check before tipping extra."},
            {"q": "Is London mostly cashless?", "a": "Yes, almost all transit, pubs, markets, and cafes accept contactless cards and some do not take cash at all."},
        ],
    },
    "it-rome": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Fiumicino Airport (FCO)",
                "mode": "Leonardo Express train, airport shuttle bus, or flat-rate taxi",
                "duration": "About 32 min by train / 50~65 min by bus to Termini",
                "fare": "Train EUR 14 / shuttle bus EUR 6~8 / official white taxi flat rate EUR 55",
                "note": "Official licensed taxis are white with a Rome city emblem and fixed Aurelian Walls flat rate.",
            },
        ],
        "price_anchors": [
            {"item": "Trattoria pasta or pizza meal", "range": "EUR 14~26", "basis": "Local reference"},
            {"item": "Espresso or cappuccino", "range": "EUR 1.5~4", "basis": "Bar vs table"},
            {"item": "Rome Metro/bus 100-min ticket", "range": "EUR 1.5", "basis": "ATAC BIT"},
            {"item": "FCO Airport to Termini", "range": "EUR 6~55", "basis": "Bus, train, or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Pickpockets at Termini and Metro", "tip": "Stay extra alert around Termini station, Metro Line A, and crowded Trevi Fountain squares."},
            {"when": "Coperto cover charge and city tax", "tip": "Italian restaurants charge a small per-person coperto (bread/table fee), and hotels collect a per-night city tax at check-in."},
        ],
        "faqs": [
            {"q": "Can I drink from Rome's public street fountains?", "a": "Yes, the cold water flowing from Rome's classic nasoni fountains is clean, free, and safe to drink."},
            {"q": "Do I need to book Colosseum and Vatican tickets early?", "a": "Yes, official tickets often sell out weeks in advance; book early directly through official sites."},
            {"q": "What plug types are used in Italy?", "a": "Italy uses Type C, F, and 3-prong Type L sockets at 230V / 50Hz; a universal adapter is recommended."},
        ],
    },
    "es-barcelona": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Barcelona-El Prat Airport (BCN)",
                "mode": "Aerobus express shuttle, Metro L9 Sud, or taxi",
                "duration": "About 35 min by Aerobus to Placa de Catalunya",
                "fare": "Aerobus approx. EUR 7.25 / Metro airport ticket EUR 5.5",
                "note": "Aerobus runs 24/7 from both Terminal 1 and Terminal 2 directly to central Placa de Catalunya.",
            },
        ],
        "price_anchors": [
            {"item": "Tapas or Menu del Dia meal", "range": "EUR 14~25", "basis": "Local reference"},
            {"item": "Cafe con leche or Americano", "range": "EUR 2.5~4.5", "basis": "Local reference"},
            {"item": "Metro single ride (T-casual)", "range": "EUR 1.2~2.55", "basis": "Card vs single"},
            {"item": "BCN Airport to Placa Catalunya", "range": "EUR 5.5~40", "basis": "Metro, Aerobus, or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Belongings at beaches and cafes", "tip": "Never leave phones on outdoor cafe tables or hang bags on the back of chairs along La Rambla or Barceloneta."},
            {"when": "Gaudi landmarks sell out", "tip": "Sagrada Familia and Park Guell require timed online entry tickets booked well ahead."},
        ],
        "faqs": [
            {"q": "What is the best transit pass for Barcelona?", "a": "The T-casual 10-ride card (loaded onto a T-mobilitat card) offers great value for central Zone 1 sightseeing."},
            {"q": "What time do restaurants serve dinner in Barcelona?", "a": "Local kitchens often open for dinner around 20:00~20:30, though tourist areas open earlier."},
            {"q": "Is tap water drinkable in Barcelona?", "a": "It is safe by regulations, though very mineral-heavy; most visitors prefer bottled water."},
        ],
    },
    "ch-interlaken": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Zurich Airport (ZRH) gateway",
                "mode": "SBB Swiss Federal Railways direct or 1-transfer train",
                "duration": "About 2 hr 10~20 min to Interlaken Ost or West",
                "fare": "Standard fare approx. CHF 70~76 (discounted with Swiss Travel Pass or Half Fare Card)",
                "note": "Interlaken has no commercial airport; SBB trains depart directly from under Zurich Airport terminal.",
            },
        ],
        "price_anchors": [
            {"item": "Sit-down restaurant meal", "range": "CHF 25~45", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "CHF 5~7", "basis": "Local reference"},
            {"item": "Coop or Migros supermarket meal", "range": "CHF 10~18", "basis": "Budget option"},
            {"item": "Zurich Airport to Interlaken rail", "range": "CHF 35~76", "basis": "With/without pass"},
        ],
        "local_pitfalls": [
            {"when": "Switzerland is outside EU roaming", "tip": "Many European SIM/eSIM plans exclude Switzerland; double-check Swiss coverage before arrival."},
            {"when": "Swiss Type J outlets", "tip": "Switzerland uses recessed 3-pin Type J sockets; slim Europlugs fit, but grounded plugs need a Swiss J adapter."},
        ],
        "faqs": [
            {"q": "Should I buy a Swiss Travel Pass or Half Fare Card?", "a": "If taking multiple mountain excursions (Jungfraujoch, Schilthorn, Grindelwald First), compare the Half Fare Card plus Saver Day Passes against a Swiss Travel Pass."},
            {"q": "Should I pay in CHF or EUR in Interlaken?", "a": "Always choose Swiss Francs (CHF) on card terminals to avoid poor dynamic currency conversion rates."},
            {"q": "How cold is Jungfraujoch in summer?", "a": "High alpine peaks stay near freezing even in July and August; pack a warm layer and sunglasses."},
        ],
    },
    "cz-prague": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Vaclav Havel Airport Prague (PRG)",
                "mode": "Trolleybus 59 + Metro A, Airport Express (AE) bus, or Uber",
                "duration": "About 35~45 min to Old Town / Main Station",
                "fare": "Public transit 90-min CZK 40 / AE bus CZK 100 / Uber approx. CZK 500~700",
                "note": "Official Uber Airport is integrated at PRG terminals with fixed transparent fares.",
            },
        ],
        "price_anchors": [
            {"item": "Traditional Czech meal", "range": "CZK 250~480", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "CZK 75~115", "basis": "Local reference"},
            {"item": "Tram or Metro ticket (30~90 min)", "range": "CZK 30~40", "basis": "PID transit"},
            {"item": "PRG Airport to central Prague", "range": "CZK 40~700", "basis": "Transit or Uber"},
        ],
        "local_pitfalls": [
            {"when": "Always pay in CZK, not EUR", "tip": "Decline dynamic currency conversion at ATMs and card readers; paying in local Czech Koruna saves 5~10%."},
            {"when": "Validate paper transit tickets", "tip": "Stamp paper tickets in yellow validators when boarding trams or entering the Metro, or activate tickets in the PID Litacka app."},
        ],
        "faqs": [
            {"q": "Is Prague walkable?", "a": "Yes, Old Town, Charles Bridge, Mala Strana, and Prague Castle are easily explored on foot plus historic trams."},
            {"q": "Do I need cash in Prague?", "a": "Cards work almost everywhere, though keeping a small amount of CZK helps for small bakeries or tips."},
            {"q": "Is tipping expected in Prague restaurants?", "a": "Leaving 5~10% (or rounding up the bill) for good table service is customary."},
        ],
    },
    "de-frankfurt": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Frankfurt Airport (FRA)",
                "mode": "S-Bahn S8/S9 regional train",
                "duration": "About 11~15 min to Frankfurt Hauptbahnhof (Central Station)",
                "fare": "Approx. EUR 6.3~6.6 (one-way RMV ticket)",
                "note": "Trains leave frequently from the Regionalbahnhof under Terminal 1; Terminal 2 connects via free SkyLine shuttle.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (schnitzel, sausages)", "range": "EUR 14~24", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "EUR 3.5~5", "basis": "Local reference"},
            {"item": "U-Bahn or S-Bahn single ride", "range": "EUR 3.65", "basis": "City zone"},
            {"item": "FRA Airport to Central Station", "range": "EUR 6.3~40", "basis": "S-Bahn or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Sunday shop closures", "tip": "Retail stores and supermarkets across Germany are closed on Sundays (except stations and airports)."},
            {"when": "Some small shops are cash-only", "tip": "While cards work widely, keep some Euro cash for bakeries, kiosks, and traditional apple wine taverns."},
        ],
        "faqs": [
            {"q": "Can I visit central Frankfurt on a long layover?", "a": "Yes, the 15-minute S-Bahn ride puts you right near Romerberg Old Town and the Main River promenade."},
            {"q": "How do I buy Frankfurt transit tickets?", "a": "Use the RMVgo or DB Navigator app, or station ticket machines (card and cash accepted)."},
            {"q": "Is tipping customary in Germany?", "a": "Rounding up 5~10% when paying the server directly is standard practice."},
        ],
    },
    "tr-istanbul": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Istanbul Airport (IST)",
                "mode": "Havaist airport shuttle bus, M11 Metro, or taxi",
                "duration": "About 60~90 min to Taksim or Sultanahmet (traffic-dependent)",
                "fare": "Havaist approx. TRY 200~310 / taxi approx. TRY 1,000~1,500",
                "note": "IST is far northwest of the historic peninsula; allow generous buffer time for return flights.",
            },
        ],
        "price_anchors": [
            {"item": "Local meal (kebab, pide)", "range": "TRY 250~600", "basis": "Local reference"},
            {"item": "Turkish tea or cafe Americano", "range": "TRY 40~160", "basis": "Local reference"},
            {"item": "Istanbulkart tram or ferry ride", "range": "TRY 20~35", "basis": "Transit card"},
            {"item": "IST Airport to downtown", "range": "TRY 200~1,500", "basis": "Havaist or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Verify taxi meters and prices", "tip": "Ensure street taxis run the meter, or use BiTaksi/Uber to see estimated fares and track routes."},
            {"when": "Rapid local price changes", "tip": "Due to inflation, museum admission fees and restaurant prices change frequently; check posted menus before ordering."},
        ],
        "faqs": [
            {"q": "How do I use public transit in Istanbul?", "a": "Buy a reloadable Istanbulkart at yellow Biletmatik kiosks to ride trams, Metro, and Bosphorus ferries."},
            {"q": "Is tap water safe to drink in Istanbul?", "a": "Drink bottled water rather than tap water."},
            {"q": "What should I wear when visiting mosques?", "a": "Cover shoulders and knees, remove shoes at the entrance, and women should bring a light headscarf."},
        ],
    },
    "us-newyork": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "John F. Kennedy International Airport (JFK)",
                "mode": "AirTrain + LIRR or Subway, or official yellow taxi",
                "duration": "About 45 min via LIRR / 65 min via Subway / 50~80 min by taxi to Midtown",
                "fare": "AirTrain USD 8.5 + Subway USD 2.9 (LIRR USD 5~10.75) / Taxi flat USD 70 + tolls/tip",
                "note": "AirTrain to Jamaica + LIRR to Penn Station or Grand Central is the fastest reliable route into Midtown.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (incl. tax & tip)", "range": "USD 20~38", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "USD 4.5~6.5", "basis": "Local reference"},
            {"item": "NYC Subway/bus ride (OMNY)", "range": "USD 2.9", "basis": "Flat fare"},
            {"item": "JFK Airport to Manhattan", "range": "USD 11.4~100", "basis": "Rail or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Tax and tipping add 25~30%", "tip": "Menu prices exclude sales tax (~8.875%) and sit-down tipping (18~20%), so budget above the printed menu price."},
            {"when": "Official taxi stands only", "tip": "At JFK, LGA, and EWR, walk straight to the official uniformed taxi dispatcher or use Uber/Lyft pickup zones."},
        ],
        "faqs": [
            {"q": "Do I need a MetroCard for the NYC Subway?", "a": "No, just tap any contactless credit card or Apple/Google Pay on OMNY turnstiles; 12 rides in 7 days on the same device unlock free rides for the rest of the week."},
            {"q": "Is tap water safe in New York City?", "a": "Yes, NYC tap water is clean and safe to drink."},
            {"q": "When should I book observation decks or Broadway?", "a": "Book popular observation decks and Broadway shows in advance, or check TKTS booths for same-day theater discounts."},
        ],
    },
    "us-la": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Los Angeles International Airport (LAX)",
                "mode": "FlyAway Bus or LAX-it Uber/Lyft/taxi zone",
                "duration": "About 35~60 min to Downtown or Hollywood (75+ min in peak traffic)",
                "fare": "FlyAway Bus approx. USD 9.75 / Uber approx. USD 45~75",
                "note": "Standard Uber/Lyft pickups depart from the LAX-it lot reached via free green terminal shuttles.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (incl. tax & tip)", "range": "USD 18~35", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "USD 4.5~6.5", "basis": "Local reference"},
            {"item": "Mid-distance Uber ride", "range": "USD 18~38", "basis": "App estimate"},
            {"item": "LAX Airport to city", "range": "USD 9.75~75", "basis": "FlyAway or Uber"},
        ],
        "local_pitfalls": [
            {"when": "Sprawl and freeway rush hour", "tip": "Santa Monica, Hollywood, and Downtown sit far apart; cluster each day's itinerary by neighborhood to avoid losing hours on I-405 or I-10."},
            {"when": "Valuable items in parked cars", "tip": "Never leave backpacks or luggage visible inside rental cars."},
        ],
        "faqs": [
            {"q": "Do I need a rental car in Los Angeles?", "a": "A car is helpful for beaches and day trips, though rideshares (Uber/Lyft) work well if you stay near your main sightseeing zones and want to skip steep hotel parking fees."},
            {"q": "Does LAX have a direct FlyAway bus?", "a": "Yes, FlyAway runs frequent nonstop buses to Union Station and Van Nuys."},
            {"q": "What is the weather like in LA evenings?", "a": "Coastal breezes cool down rapidly after sunset even on sunny days; bring a light jacket."},
        ],
    },
    "us-hawaii": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Daniel K. Inouye International Airport (HNL)",
                "mode": "Uber/Lyft, flat-rate taxi, or airport shuttle",
                "duration": "About 20~35 min to Waikiki Beach hotels",
                "fare": "Uber approx. USD 30~45 / flat-rate taxi approx. USD 35~45 (tip extra)",
                "note": "Follow signs to the designated rideshare pickup islands outside baggage claim.",
            },
        ],
        "price_anchors": [
            {"item": "Poke bowl or plate lunch", "range": "USD 18~35", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "USD 5~7", "basis": "Local reference"},
            {"item": "TheBus single ride", "range": "USD 3", "basis": "Flat fare"},
            {"item": "HNL Airport to Waikiki", "range": "USD 30~45", "basis": "Uber or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Reef-safe sunscreen law", "tip": "Hawaii bans the sale of sunscreens containing oxybenzone and octinoxate; choose mineral zinc-oxide reef-safe sunscreen."},
            {"when": "Advance reservations for parks", "tip": "Diamond Head, Hanauma Bay, and Pearl Harbor USS Arizona Memorial require advance online reservations."},
        ],
        "faqs": [
            {"q": "Do I need a car if staying in Waikiki?", "a": "Waikiki itself is very walkable with high parking fees; rent a car only for North Shore or East Oahu day trips."},
            {"q": "Are resort fees charged at Waikiki hotels?", "a": "Yes, most Waikiki hotels add a daily resort fee (USD 35~55+) at check-in even on prepaid bookings."},
            {"q": "Is tap water safe to drink in Hawaii?", "a": "Yes, Honolulu tap water is clean and safe to drink."},
        ],
    },
    "gu-guam": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Antonio B. Won Pat International Airport (GUM)",
                "mode": "Hotel shuttle, taxi, or rental car",
                "duration": "About 10~15 min to Tumon Bay hotels",
                "fare": "Taxi or transfer approx. USD 25~35 (check luggage fees)",
                "note": "Uber and Lyft do not operate in Guam; Stroll Guam, airport taxis, or hotel pickups are standard.",
            },
        ],
        "price_anchors": [
            {"item": "Casual restaurant meal", "range": "USD 18~35", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "USD 4.5~6.5", "basis": "Local reference"},
            {"item": "Trolley bus single ride", "range": "USD 7", "basis": "Tourist trolley"},
            {"item": "Airport to Tumon hotels", "range": "USD 25~35", "basis": "Taxi or pickup"},
        ],
        "local_pitfalls": [
            {"when": "Service charge on restaurant bills", "tip": "Many Guam restaurants already include a 10~15% service charge; check the receipt before tipping again."},
            {"when": "Tropical showers and strong UV", "tip": "Brief passing showers and intense midday sun are common year-round."},
        ],
        "faqs": [
            {"q": "Is Uber available in Guam?", "a": "No, Uber and Lyft do not run in Guam; use Stroll Guam, Lam Lam Trolley, taxis, or a rental car."},
            {"q": "What currency and plugs does Guam use?", "a": "Guam is a US territory using USD and US Type A/B 120V outlets."},
            {"q": "Is tap water safe in Guam?", "a": "Guam tap water is high in limestone minerals; bottled water is recommended for drinking."},
        ],
    },
    "ca-vancouver": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Vancouver International Airport (YVR)",
                "mode": "Canada Line SkyTrain",
                "duration": "About 26 min to Waterfront Station downtown",
                "fare": "2-zone fare + CAD 5 YVR AddFare, approx. CAD 9.65 one-way",
                "note": "Tap any contactless Visa or Mastercard directly at SkyTrain fare gates.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal (incl. tax & tip)", "range": "CAD 22~38", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "CAD 4.5~6.5", "basis": "Local reference"},
            {"item": "SkyTrain/bus 1-zone ride", "range": "CAD 3.2", "basis": "Compass/contactless"},
            {"item": "YVR Airport to Downtown", "range": "CAD 9.65~45", "basis": "SkyTrain or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Rainy autumn and winter", "tip": "October through March is Vancouver's rainy season; pack a waterproof shell jacket and umbrella."},
            {"when": "Canada eTA for air arrivals", "tip": "Visa-exempt foreign nationals (excluding US citizens) flying to Canada need an approved CAD 7 eTA before boarding."},
        ],
        "faqs": [
            {"q": "Can I use contactless credit cards on Vancouver transit?", "a": "Yes, tap contactless Visa, Mastercard, or Apple/Google Pay on SkyTrain, SeaBus, and buses."},
            {"q": "Is tipping expected in Vancouver?", "a": "Yes, 15~20% is standard for sit-down restaurants."},
            {"q": "Is tap water safe to drink in Vancouver?", "a": "Yes, Vancouver's mountain-fed tap water is very clean and safe."},
        ],
    },
    "au-sydney": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Sydney Kingsford Smith Airport (SYD)",
                "mode": "Airport Link T8 train or Uber/taxi",
                "duration": "About 13 min to Central / 20 min to Circular Quay",
                "fare": "Train approx. AUD 20~22 (includes station gate fee) / Uber approx. AUD 40~60",
                "note": "For 3~4 travelers, an Uber or taxi can be cheaper than paying individual airport train gate surcharges.",
            },
        ],
        "price_anchors": [
            {"item": "Brunch or casual meal", "range": "AUD 20~35", "basis": "Local reference"},
            {"item": "Flat white or Americano", "range": "AUD 5~6.5", "basis": "Local reference"},
            {"item": "Opal train or ferry ride", "range": "AUD 3~8", "basis": "Distance-based"},
            {"item": "SYD Airport to city center", "range": "AUD 20~60", "basis": "Train or Uber"},
        ],
        "local_pitfalls": [
            {"when": "Weekend and public holiday surcharges", "tip": "Tipping is not expected in Australia, but cafes and restaurants often add a 10~15% surcharge on Sundays and public holidays."},
            {"when": "Intense Southern Hemisphere UV", "tip": "UV levels are very high even on mild days; apply SPF 50+ sunscreen and wear sunglasses."},
        ],
        "faqs": [
            {"q": "Do I need an Opal card in Sydney?", "a": "No, tap a contactless Visa, Mastercard, or Amex directly on Sydney trains, buses, light rail, and ferries."},
            {"q": "What visa is needed for Australia?", "a": "Most foreign visitors need an Electronic Travel Authority (ETA 601 via the Australian ETA app) or eVisitor before flying."},
            {"q": "What plug adapter does Australia use?", "a": "Australia uses angled 3-pin Type I sockets at 230V / 50Hz."},
        ],
    },
    "au-melbourne": {
        "as_of": "2026-12",
        "airport_transfers": [
            {
                "airport": "Melbourne Tullamarine Airport (MEL)",
                "mode": "SkyBus Melbourne City Express or Uber/taxi",
                "duration": "About 30~45 min to Southern Cross Station",
                "fare": "SkyBus approx. AUD 24.60 one-way / Uber approx. AUD 60~85",
                "note": "Melbourne Airport has no rail link yet; SkyBus runs every 10~15 minutes directly into Southern Cross Station.",
            },
        ],
        "price_anchors": [
            {"item": "Brunch or casual meal", "range": "AUD 22~38", "basis": "Local reference"},
            {"item": "Flat white or Americano", "range": "AUD 5~6.5", "basis": "Local reference"},
            {"item": "Public transit myki daily cap", "range": "AUD 11", "basis": "Zone 1+2 cap"},
            {"item": "MEL Airport to CBD", "range": "AUD 24.6~85", "basis": "SkyBus or Uber"},
        ],
        "local_pitfalls": [
            {"when": "Free Tram Zone boundaries", "tip": "Central CBD trams are free, but riding even one stop outside the Free Tram Zone requires tapping a myki card."},
            {"when": "Four seasons in one day", "tip": "Melbourne temperatures can swing 15 C within hours; dress in removable layers."},
        ],
        "faqs": [
            {"q": "Where do I get a myki card in Melbourne?", "a": "Buy one at 7-Eleven or station machines, or use mobile myki in Google Wallet on Android (iPhone requires a physical myki card)."},
            {"q": "Is tipping required in Melbourne?", "a": "No, though weekend/holiday surcharges of 10~15% are common."},
            {"q": "Is Melbourne tap water safe to drink?", "a": "Yes, Melbourne tap water is clean and safe to drink."},
        ],
    },
    "nz-auckland": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Auckland Airport (AKL)",
                "mode": "SkyDrive express bus or Uber/taxi",
                "duration": "About 40~55 min to SkyCity downtown",
                "fare": "SkyDrive approx. NZD 20 one-way / Uber approx. NZD 50~75",
                "note": "Budget option: AirportLink bus to Puhinui Station + Southern Line train into Britomart.",
            },
        ],
        "price_anchors": [
            {"item": "Casual meal or brunch", "range": "NZD 22~38", "basis": "Local reference"},
            {"item": "Flat white or Americano", "range": "NZD 5.5~7", "basis": "Local reference"},
            {"item": "City bus or ferry ride", "range": "NZD 2.8~7", "basis": "AT HOP/contactless"},
            {"item": "AKL Airport to downtown", "range": "NZD 20~75", "basis": "SkyDrive or Uber"},
        ],
        "local_pitfalls": [
            {"when": "Strict biosecurity declaration", "tip": "Declare all food, outdoor hiking boots, and plant products on the New Zealand Traveller Declaration (NZTD); undeclared items carry instant NZD 400 fines."},
            {"when": "Contactless card surcharges", "tip": "Some cafes and shops add a 1.5~2.5% PayWave surcharge for contactless taps."},
        ],
        "faqs": [
            {"q": "Do I need an NZeTA before flying to New Zealand?", "a": "Yes, most visa-waiver visitors must obtain an NZeTA and pay the IVL conservation levy online or via the official app before departure."},
            {"q": "Can I use contactless cards on Auckland public transport?", "a": "Yes, Auckland Transport buses, trains, and ferries accept contactless Visa/Mastercard as well as AT HOP cards."},
            {"q": "What plug adapter does New Zealand use?", "a": "New Zealand uses angled 3-pin Type I sockets (same as Australia) at 230V / 50Hz."},
        ],
    },
    "ae-dubai": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Dubai International Airport (DXB)",
                "mode": "Dubai Metro Red Line or official RTA airport taxi",
                "duration": "About 25~30 min to Downtown Dubai (Burj Khalifa)",
                "fare": "Metro approx. AED 5~7.5 / RTA airport taxi approx. AED 70~100",
                "note": "Metro Red Line serves Terminals 1 and 3 directly; taxis have an AED 25 airport flag-fall and run strictly on the meter.",
            },
        ],
        "price_anchors": [
            {"item": "Food court or casual meal", "range": "AED 40~95", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "AED 18~28", "basis": "Local reference"},
            {"item": "Dubai Metro ride (Nol card)", "range": "AED 3~7.5", "basis": "Zone-based"},
            {"item": "DXB Airport to Downtown", "range": "AED 5~100", "basis": "Metro or taxi"},
        ],
        "local_pitfalls": [
            {"when": "Extreme summer heat and dress norms", "tip": "From May to September temperatures exceed 40 C; wear modest clothing in malls and mosques, and bring a light layer for strong indoor AC."},
            {"when": "Check regional travel advisories", "tip": "Before departing, always review the latest government travel advisories for the UAE and surrounding region."},
        ],
        "faqs": [
            {"q": "How do I pay for the Dubai Metro?", "a": "Buy a Silver Nol Card at any Metro station ticket window or kiosk; cash and cards are accepted."},
            {"q": "Should I use Uber or Careem in Dubai?", "a": "Both work well; Careem also lets you hail standard metered RTA taxis at lower rates than limousine sedans."},
            {"q": "What plug adapter do I need in Dubai?", "a": "Dubai uses UK-style 3-pin Type G sockets at 230V / 50Hz."},
        ],
    },
    "kr-seoul": {
        "as_of": "2026-11",
        "airport_transfers": [
            {
                "airport": "Incheon International Airport (ICN T1 / T2)",
                "mode": "AREX Airport Railroad (Express or All-Stop) or Airport Limousine Bus",
                "duration": "AREX Express 43 min (T1) / 51 min (T2) to Seoul Station; All-Stop 60~66 min",
                "fare": "AREX All-Stop approx. KRW 4,450~5,050 / Express KRW 11,000 / Limousine bus KRW 17,000",
                "note": "Airport limousine buses drop directly outside major hotels in Myeongdong, Hongdae, and Gangnam with luggage assistance.",
            },
        ],
        "price_anchors": [
            {"item": "Casual Korean meal", "range": "KRW 10,000~16,000", "basis": "Local reference"},
            {"item": "Cafe Americano", "range": "KRW 3,000~5,500", "basis": "Local reference"},
            {"item": "Seoul Subway or bus base fare", "range": "KRW 1,400~1,550", "basis": "T-money card"},
            {"item": "Incheon Airport to central Seoul", "range": "KRW 4,450~17,000", "basis": "Train or limousine bus"},
        ],
        "local_pitfalls": [
            {"when": "Use Naver Map or KakaoMap", "tip": "Google Maps walking and driving navigation is limited in South Korea; download Naver Map or KakaoMap (both have English modes) before landing."},
            {"when": "T-money card needs cash top-up", "tip": "Credit cards work almost everywhere in Seoul, but loading a T-money transit card at stations or convenience stores typically requires KRW cash (or use WOWPASS/Climate Card)."},
        ],
        "faqs": [
            {"q": "Do I need a K-ETA to visit Seoul?", "a": "Check the official K-ETA portal before flying, as South Korea offers temporary exemptions for select nationalities while others require approval prior to boarding."},
            {"q": "Can I use international credit cards in Seoul?", "a": "Yes, Visa and Mastercard work at virtually all restaurants, cafes, taxis, and convenience stores."},
            {"q": "What plug adapter do I need for South Korea?", "a": "South Korea uses European-style 2-round-pin Type C and F sockets at 220V / 60Hz."},
        ],
    },
}
