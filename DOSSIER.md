# Dossier — The World in One Day (news-image-20261203, v9)

One-page newspaper summing up Thursday 3 December 2026 in a single 1024×1024
image. 44 stories, 12 regions, 13 illustrated scenes, 8 moments in UTC, one
world map with 18 numbered pins and a Europe close-up inset. All art drawn by
hand — no photographs. Every story happened, or was first reported, on
Thursday 3 December 2026 (see DATE CHECK).

## The 44 stories

**3 leads** — (1) Kyiv mall strike kills four (Reuters); (2) Kim wraps up
first state visit to China (Reuters, KCNA); (3) November first month ever
above 2°C (Copernicus, WMO).

**10 features** — (4) Migrant boat toll reaches 224 off Mauritania (BBC);
(5) Europa Clipper flies by Earth tonight (NASA); (6) Gukesh draws Game 8,
Sindarov leads 5–3 (FIDE); (7) Kim Keon Hee's five years upheld, total now
nine (Reuters); (8) UN: war crimes in Lebanon, both sides (UN);
(9) NATO ministers meet, Rubio warns of spread (Reuters); (10) 41 elephants
found dead in Kalahari drought (AP); (11) Syria's embassy reopens in Ankara
after 14 years (Reuters); (12) WMO: El Niño's damage will persist into 2027
(WMO); (13) Sánchez steps down as Spain's prime minister (WSJ).

**31 more stories** (14–44) — Delhi, Dhaka, Moscow, Washington, Brasília ×2,
London, Ottawa, Kabul, Beijing, Islamabad, Dhaka, Jakarta, Tokyo, Mexico
City, Montevideo, Madrid, Lisbon, Cairo, Tunis, Wellington, Tokyo, Berlin,
Paris, Rome, Athens, Riyadh, Manila, Kathmandu, Nairobi, Berlin. Full texts
are printed on the page under "ALSO ON THURSDAY — 31 MORE STORIES".

## Regions (12)

EASTERN EUROPE 6, WESTERN EUROPE 11, LEVANT 4, TÜRKIYE & GULF 3,
EAST ASIA 4, SOUTH ASIA 4, SOUTHEAST ASIA 1, AFRICA 3, NORTH AMERICA 2,
SOUTH AMERICA 3, OCEANIA 1, WORLD 2.

## The day in UTC (8 moments)

OVERNIGHT Kyiv mall hit; OVERNIGHT Moscow: 918 drones downed; MORNING Seoul:
Kim Keon Hee 5 years upheld; MORNING Kim tours Tianjin dairy; MIDDAY WMO
warns El Niño will persist; MIDDAY UN presses Israel on Lebanon findings;
AFTERNOON NATO ministers meet in Brussels; EVENING Europa Clipper flies by,
20:14 UTC. Order approximate — all 8 moments from the 44 stories.

## The map — WHERE IT HAPPENED

141px world map, 18 numbered pins. Beirut & Ankara share one marker
("8 / 11"); Geneva & Brussels share one ("6 / 9"); London shares its inset
marker with story 20 ("3 / 20"). Europe close-up inset (240×127px, ×1.7) at
bottom-left with 7 markers. Programmatic land-check: all 18 main-map pins
are on land except coastal Beirut (by design, shares its pill); all 7 inset
markers are on land. Coastlines traced from real geography: Iberia follows
the true coast, Africa retraced without self-intersection, Borneo, New
Guinea and Madagascar present, Korea's east bulge to lon 129.3, Ireland in
its true shape, Cuba reshaped, no fake Canaries speck.

## DATE CHECK

NOT from today: the 2024 US election (5 Nov), the 2025 G20 in Johannesburg
(22 Nov), the Paris Olympics (2024). All 44 stories above happened, or were
first reported, on Thursday 3 December 2026.

## How it was built

`render.py` (775 lines, Python + Pillow) draws `entry.png` from hand-written
vector art and transcribed text, runs the land-check, and prints the file's
md5. `main.ts` (128 lines, Node) validates the PNG byte by byte — signature,
IHDR 8-bit RGB, CRC32 of every chunk (table-driven), IDAT chain, IEND —
and exits 0 only for a valid 1024×1024 8-bit RGB PNG. Render is
deterministic (two runs give the same md5). Sources: Reuters, AP,
Copernicus, WMO, KCNA, BBC, UN News, FIDE, NASA, PortCalls Asia, The Star.
