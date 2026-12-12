"""Keyword detection for NaKet: locations, sports and food."""
import re

import geonamescache

# ---------------------------------------------------------------- helpers
def _plural_forms(word):
    forms = {word}
    if word.endswith("y") and not word.endswith(("ay", "ey", "oy", "uy")):
        forms.add(word[:-1] + "ies")
    elif word.endswith(("s", "x", "z", "ch", "sh", "o")):
        forms.add(word + "es")
    else:
        forms.add(word + "s")
    return forms


def _build_regex(words, flags=re.IGNORECASE):
    # Longest first so "ice hockey" wins over "hockey"
    words = sorted(set(words), key=len, reverse=True)
    return re.compile(r"(?<![\w'])(" + "|".join(re.escape(w) for w in words) + r")(?![\w'])", flags)


# ---------------------------------------------------------------- sports
_SPORT_SINGLE = """
football soccer rugby afl nrl nfl nba mlb nhl cricket tennis golf basketball baseball netball
volleyball hockey lacrosse softball handball badminton squash pickleball boxing mma ufc wrestling
judo karate taekwondo kickboxing fencing swimming surfing sailing rowing kayaking canoeing cycling
bmx motocross f1 nascar motorsport skiing snowboarding skateboarding skating curling bobsled luge
biathlon triathlon marathon athletics sprinting gymnastics archery bowling darts snooker billiards
bouldering climbing weightlifting powerlifting crossfit dodgeball kickball futsal esports chess
sumo bjj olympics wimbledon footy
""".split()
_SPORT_PHRASES = [
    "rugby league", "rugby union", "ice hockey", "field hockey", "table tennis", "ping pong",
    "water polo", "formula 1", "formula one", "horse racing", "figure skating", "track and field",
    "ten pin bowling", "lawn bowls", "rock climbing", "ultimate frisbee", "disc golf", "jiu jitsu",
    "muay thai", "world cup", "super bowl", "grand final", "state of origin", "aussie rules",
]
SPORT_RE = _build_regex(set(_SPORT_SINGLE) | set(_SPORT_PHRASES))

# ---------------------------------------------------------------- food
_FOOD = """
food meal snack breakfast brunch lunch dinner dessert
apple banana orange mango pineapple grape strawberry blueberry raspberry cherry peach pear plum
kiwi lemon lime watermelon melon coconut avocado papaya lychee passionfruit fig apricot
tomato potato carrot onion garlic broccoli cauliflower cabbage lettuce spinach kale cucumber
pumpkin zucchini eggplant capsicum pepper chilli chili corn pea bean lentil mushroom celery beetroot
bread toast bagel croissant muffin pancake waffle crumpet scone pastry pie cake cupcake cookie
biscuit brownie donut doughnut tart pudding custard icecream gelato sorbet chocolate candy lolly
pizza pasta spaghetti lasagne lasagna noodle ramen pho udon rice risotto sushi sashimi dumpling
burger hamburger cheeseburger sandwich wrap taco burrito quesadilla nacho enchilada kebab souvlaki
gyro falafel hummus curry stew soup salad steak chicken beef pork lamb bacon ham sausage snag
mince turkey duck fish salmon tuna prawn shrimp crab lobster oyster mussel calamari squid
egg cheese butter milk yoghurt yogurt honey jam vegemite peanut almond cashew walnut nut
chips fries crisps popcorn pretzel cracker cereal oat porridge granola
tofu tempeh bacon sauce ketchup mayo mustard gravy
lamington pavlova barramundi meatpie sausage roll parmi parma schnitzel
coffee tea juice smoothie milkshake
""".split()
_FOOD_PHRASES = ["ice cream", "hot dog", "fish and chips", "fried rice", "spring roll",
                 "sausage roll", "meat pie", "fairy bread", "hot chips", "dim sum"]
FOOD_WORDS = set()
for w in _FOOD:
    FOOD_WORDS |= _plural_forms(w)
FOOD_WORDS |= set(_FOOD_PHRASES)
FOOD_RE = _build_regex(FOOD_WORDS)

# ---------------------------------------------------------------- locations
# Generic place words (case-insensitive)
_PLACE_WORDS = """
beach park city town village suburb country island mountain river lake ocean airport station
mall shopping centre center cafe restaurant pub bar school uni university library museum
gym stadium zoo hospital church office downtown cbd
""".split()
PLACE_WORD_RE = _build_regex({f for w in _PLACE_WORDS for f in _plural_forms(w)})

# Proper place names (must be Capitalised in the message to count, to avoid
# false hits on words like "nice", "reading" or "mobile")
_gc = geonamescache.GeonamesCache()
_names = set()
for c in _gc.get_countries().values():
    _names.add(c["name"])
for s in _gc.get_us_states().values():
    _names.add(s["name"])
for city in _gc.get_cities().values():
    if city["population"] >= 100_000 or city["countrycode"] == "AU":
        _names.add(city["name"])

# ---- Australia: every state/territory and extra regional cities & towns
AU_STATES = {
    "Queensland", "New South Wales", "Victoria", "Tasmania", "South Australia",
    "Western Australia", "Northern Territory", "Australian Capital Territory",
    "QLD", "Qld", "NSW", "VIC", "Vic", "TAS", "Tassie", "SA", "WA", "NT", "ACT",
}
AU_EXTRA_PLACES = {
    "Australia", "Straya", "Byron Bay", "Noosa", "Noosa Heads", "Port Douglas", "Airlie Beach",
    "Bowen", "Ayr", "Ingham", "Innisfail", "Mission Beach", "Atherton", "Mareeba", "Cooktown",
    "Weipa", "Charters Towers", "Longreach", "Winton", "Emerald", "Roma", "Charleville",
    "Dalby", "Kingaroy", "Stanthorpe", "Goondiwindi", "Yeppoon", "Biloela", "Moranbah",
    "Proserpine", "Hamilton Island", "Magnetic Island", "Fraser Island", "K'gari",
    "Stradbroke Island", "Moreton Island", "Redcliffe", "Fortitude Valley", "South Bank",
    "West End", "New Farm", "Ipswich", "Logan City", "Redland City", "Coolangatta",
    "Burleigh Heads", "Broadbeach", "Tweed Heads", "Ballina", "Lismore", "Grafton",
    "Yamba", "Kempsey", "Nambucca Heads", "Forster", "Port Stephens", "Nelson Bay",
    "Lake Macquarie", "Gosford", "Katoomba", "Lithgow", "Mudgee", "Parkes", "Forbes",
    "Wagga Wagga", "Albury", "Queanbeyan", "Nowra", "Kiama", "Ulladulla", "Bega", "Eden",
    "Jindabyne", "Thredbo", "Cooma", "Yass", "Moree", "Narrabri", "Inverell", "Glen Innes",
    "Tenterfield", "Bourke", "Cobar", "Deniliquin", "Leeton", "Bondi", "Manly",
    "Daylesford", "Lorne", "Apollo Bay", "Phillip Island", "Sorrento", "Portsea",
    "Healesville", "Bright", "Mansfield", "Beechworth", "Benalla", "Castlemaine",
    "Kyneton", "Swan Hill", "Sale", "Lakes Entrance", "Ararat", "Stawell", "Hamilton",
    "Portland", "Colac", "Wonthaggi", "Moe", "Morwell", "Echuca", "Fitzroy", "Collingwood",
    "St Kilda", "Fremantle", "Joondalup", "Broome", "Exmouth", "Carnarvon", "Esperance",
    "Margaret River", "Dunsborough", "Denmark", "Northam", "Kununurra", "Derby",
    "Newman", "Tom Price", "Rottnest Island", "Port Augusta", "Port Pirie", "Port Lincoln",
    "Victor Harbor", "Murray Bridge", "Mount Barker", "Kangaroo Island", "Coober Pedy",
    "Roxby Downs", "Barossa Valley", "Clare Valley", "McLaren Vale", "Glenelg",
    "Katherine", "Tennant Creek", "Nhulunbuy", "Jabiru", "Yulara", "Kakadu", "Uluru",
    "Kings Canyon", "Devonport", "Burnie", "Ulverstone", "Queenstown", "Strahan",
    "St Helens", "Bicheno", "Swansea", "Port Arthur", "Huonville", "Kingston",
    "Bruny Island", "Cradle Mountain", "Belconnen", "Gungahlin", "Woden", "Jervis Bay",
    "Christmas Island", "Norfolk Island", "Lord Howe Island", "Great Barrier Reef",
    "Gold Coast", "Sunshine Coast", "Central Coast", "Hunter Valley", "Blue Mountains",
    "Whitsundays", "Daintree", "Gippsland", "Kimberley", "Pilbara", "Outback",
}
_names |= AU_STATES | AU_EXTRA_PLACES
_names |= {"Europe", "Asia", "Africa", "Antarctica", "North America", "South America",
           "Oceania", "USA", "UK", "NZ", "England", "Scotland", "Wales", "Hawaii", "Bali"}
# Names that are also common English words or first names
_LOCATION_STOPLIST = {
    "Of", "Best", "Man", "Split", "Mobile", "Reading", "Nice", "Bath", "Chad", "Jordan",
    "Georgia", "Florence", "Phoenix", "Eugene", "Jackson", "Lincoln", "Austin",
    "Mesa", "Laval", "Gary", "Orange", "Santa", "Bay", "Union", "Independence", "Concord",
    "Columbia", "Surprise", "Turkey", "March", "May", "Hope", "Faith", "Pearl", "Kent",
    "Warren", "Troy", "Sandy", "Taylor", "Davis", "Tyler", "Allen", "Logan", "Paris",
    "Delta", "Officer", "Reservoir", "Preston", "Warwick", "Clayton",
    "Morley", "Bright", "Eden", "Newman", "Hillside", "Carnegie", "Moe", "Sale", "Mercedes", "Bergen", "Linz", "Halle", "Bonn", "Ede", "Ise",
}
_names -= _LOCATION_STOPLIST
_names = {n for n in _names if len(n) > 2 or n.isupper()}
PLACE_NAME_RE = _build_regex(_names, flags=0)  # case-sensitive

# Common-word places still count when used after "in/to/from/at/visit"
_AMBIGUOUS_RE = re.compile(
    r"\b(?:in|to|from|at|visit(?:ing|ed)?|near|around)\s+(?:" +
    "|".join(sorted(_LOCATION_STOPLIST, key=len, reverse=True)) + r")\b"
)


# ---------------------------------------------------------------- API
def mentions_location(text):
    return bool(PLACE_NAME_RE.search(text) or PLACE_WORD_RE.search(text) or _AMBIGUOUS_RE.search(text))


def mentions_sport(text):
    return bool(SPORT_RE.search(text))


def mentions_food(text):
    return bool(FOOD_RE.search(text))


def responses_for(text):
    """Return the list of replies NaKet should send for a message."""
    out = []
    if mentions_location(text):
        out.append("that's a gay beat")
    if mentions_sport(text):
        out.append("that's not a sport")
    if mentions_food(text):
        out.append("that's Chinese")
    return out

