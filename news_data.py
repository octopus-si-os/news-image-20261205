"""Verified world news editorial data for Saturday, 5 December 2026 (18:00 UTC edition).

All facts below were verified from live international news wires published on
Saturday, 5 December 2026 (BBC, Reuters, Al Jazeera, The Guardian, AP, France 24,
CNBC, DW, ABC Australia, SpaceNews).
"""

EDITION = {
    "masthead": "THE WORLD TODAY",
    "date_banner": "SATURDAY, 5 DECEMBER 2026",
    "subline": "GLOBAL BRIEFING  *  ALL 6 CONTINENTS  *  18:00 UTC VERIFIED EDITION",
    "sources": "SOURCES (5 DEC 2026): BBC * REUTERS * AL JAZEERA * GUARDIAN * AP * FRANCE 24 * CNBC * DW * ABC AU * SPACENEWS",
    "footer_right": "11 VERIFIED STORIES  |  6 CONTINENTS",
}

# Category accent colors (RGB) tuned for high contrast on warm archival newsprint
CATEGORIES = {
    "security": {"label": "CONFLICT & SECURITY", "color": (182, 34, 42)},
    "disaster": {"label": "DISASTER", "color": (196, 92, 20)},
    "economy": {"label": "MARKETS & TECH", "color": (26, 78, 138)},
    "politics": {"label": "ELECTIONS & LAW", "color": (24, 112, 92)},
    "science": {"label": "SPACE & CULTURE", "color": (98, 62, 148)},
}

# Numbered map pins (lon, lat) in degrees, ordered clearly across the globe
MAP_PINS = [
    {"num": 1, "lon": 55.8, "lat": 26.2, "label": "Hormuz & Doha", "cat": "security", "dx": -92, "dy": -22},
    {"num": 2, "lon": 62.1, "lat": 29.1, "label": "Reko Diq", "cat": "security", "dx": 14, "dy": -14},
    {"num": 3, "lon": 30.5, "lat": 50.4, "label": "Kyiv & Dam", "cat": "security", "dx": -18, "dy": -24},
    {"num": 4, "lon": 118.2, "lat": 26.1, "label": "Fujian", "cat": "disaster", "dx": 14, "dy": -8},
    {"num": 5, "lon": -74.0, "lat": 40.7, "label": "BTC <$41K", "cat": "economy", "dx": 14, "dy": -12},
    {"num": 6, "lon": -16.6, "lat": 13.4, "label": "Gambia", "cat": "politics", "dx": -68, "dy": 8},
    {"num": 7, "lon": 8.9, "lat": 9.2, "label": "Nigeria", "cat": "security", "dx": 14, "dy": 10},
    {"num": 8, "lon": -97.8, "lat": 31.1, "label": "Fort Hood", "cat": "politics", "dx": -80, "dy": -16},
    {"num": 9, "lon": -82.4, "lat": 23.1, "label": "Havana", "cat": "politics", "dx": -66, "dy": 12},
    {"num": 10, "lon": -47.9, "lat": -15.8, "label": "Brasilia", "cat": "politics", "dx": 14, "dy": 4},
    {"num": 11, "lon": 151.2, "lat": -33.9, "label": "Sydney", "cat": "science", "dx": -68, "dy": -12},
]

# Top-right Lead Dispatches (beside the world map)
LEAD_STORIES = [
    {
        "num": 1,
        "region": "MIDDLE EAST * HORMUZ & DOHA",
        "cat": "security",
        "headline": "US F-16 Down Near Hormuz; Pilot Rescued",
        "deck": "Cause probed as US pilot survives ejection near Oman; Saudi downs Houthi missile toward Riyadh. At Doha Forum, MI6 chief warns of AI weapons and Russian sabotage.",
        "scene": "hormuz",
        "source": "BBC / CNBC / Al Jazeera",
    },
    {
        "num": 2,
        "region": "SOUTH ASIA * BALOCHISTAN, PAKISTAN",
        "cat": "security",
        "headline": "8 Killed in Reko Diq Mine Raid; Hostages Held",
        "deck": "Separatist militants storm Barrick copper-gold camp in Balochistan. Three foreign nationals among eight dead; dozens of workers still held hostage.",
        "scene": "mine",
        "source": "BBC / Guardian / DW",
    },
]

# Middle Row: 3 Illustrated Feature Pillar Cards
FEATURE_STORIES = [
    {
        "num": 3,
        "region": "EUROPE * UKRAINE",
        "cat": "security",
        "headline": "Russian Strikes Kill 12 in Ukraine; Dam Hit",
        "deck": "Missiles hit Kyiv homes and a key dam; drone strike injures five by Zaporizhzhia Christmas tree. Poland scrambles jets.",
        "scene": "ukraine",
        "stat": "12 KILLED",
        "source": "Reuters / Guardian",
    },
    {
        "num": 4,
        "region": "EAST ASIA * FUJIAN, CHINA",
        "cat": "disaster",
        "headline": "26 Dead in China Highway Tunnel Fire",
        "deck": "A lorry tyre caught fire and ignited cargo inside an expressway tunnel in Fujian province, trapping motorists in dense smoke.",
        "scene": "tunnel",
        "stat": "26 KILLED",
        "source": "BBC / Guardian / DW",
    },
    {
        "num": 5,
        "region": "GLOBAL MARKETS & TECH",
        "cat": "economy",
        "headline": "Bitcoin Plunges Below $41K (-13.8%)",
        "deck": "Crypto halved in a month on AI encryption fears. Nvidia CEO Huang House transcripts show 250+ 'do not recall' replies.",
        "scene": "bitcoin",
        "stat": "$40.9K",
        "source": "Reuters / CNBC / BBC",
    },
]

# Bottom Row: 4 Global Breadth Cards (Africa, Americas, Space/Science, Oceania/Sport/Culture)
BREADTH_STORIES = [
    {
        "nums": "6-7",
        "region": "AFRICA * GAMBIA & NIGERIA",
        "cat": "politics",
        "headline": "Gambia Polls Close; 30 Killed in Nigeria",
        "deck": "Voters cast traditional marbles as Barrow seeks a 3rd term. In central Nigeria, village attacks kill at least 30.",
        "icon": "africa",
        "source": "Reuters / Al Jazeera",
    },
    {
        "nums": "8-10",
        "region": "AMERICAS * US, CUBA, BRAZIL",
        "cat": "politics",
        "headline": "Fort Hood Firing Squad Set After Court Ruling",
        "deck": "US Supreme Court denies stay for Nidal Hasan's Sat execution. Cuba condemns Havana leaflet flight; Brazil weighs Bolsonaro bill.",
        "icon": "americas",
        "source": "BBC / France 24 / AJ",
    },
    {
        "nums": "SCI",
        "region": "SPACE & SCIENCE * ORBIT",
        "cat": "science",
        "headline": "Tianwen-2 Grabs First Asteroid Samples",
        "deck": "China's probe collects material from Earth's quasi-moon Kamo'oalewa. UN talks stall on curbing lethal autonomous arms.",
        "icon": "space",
        "source": "SpaceNews / SCMP / RNZ",
    },
    {
        "nums": "11",
        "region": "OCEANIA * SPORT & CULTURE",
        "cat": "science",
        "headline": "Hadjar Takes F1 Pole; Sixers Win WBBL",
        "deck": "Red Bull rookie leads Abu Dhabi finale; Sydney Sixers edge Scorchers by 1 wicket. UNESCO lists Algerian zellige mosaic art.",
        "icon": "sport",
        "source": "BBC Sport / ABC / F24",
    },
]
