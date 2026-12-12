# NaKet

A Discord bot that auto-replies:

- mentions a location → **that's a spot**
- mentions a sport → **that's sport**
- mentions food → **that's a good**

If a message hits more than one, NaKet sends each line in one reply.

## Setup

1. Go to https://discord.com/developers/applications → **New Application** → name it `NaKet`.
2. **Bot** tab → **Reset Token** and copy it. On the same page, turn on **Message Content Intent**.
3. **OAuth2 → URL Generator**: tick `bot`, then permissions `Read Messages/View Channels` and `Send Messages`. Open the generated URL to invite NaKet to your server.
4. Run it (Python 3.9+):

```bash
pip install -r requirements.txt
export DISCORD_TOKEN=your-token-here      # Windows: set DISCORD_TOKEN=your-token-here
python bot.py
```

## Tweaking

Word lists live in `detectors.py`:

- `_SPORT_SINGLE` / `_SPORT_PHRASES`: sports
- `_FOOD` / `_FOOD_PHRASES`: food (plurals are added automatically)
- Locations: countries, US states and world cities over 100k people (from `geonamescache`),
  every Australian city in that data regardless of size, all Australian states and territories
  (`AU_STATES`, including abbreviations like QLD, NSW, WA, ACT and "Tassie"), every suburb of Greater Brisbane and Greater Melbourne (`au_suburbs.py`),
  extra regional Aussie towns and spots (`AU_EXTRA_PLACES`), and generic place words in `_PLACE_WORDS`.
  Place names only count when they're capitalised. Names that double as everyday words
  ("Nice", "Reading", "Turkey") are in `_LOCATION_STOPLIST`, and those only count after
  words like "in", "to" or "visit".

Suburbs that are everyday phrases ("spring hill", "the gap") are in `SUBURBS_NEED_CAPITAL` and only
count when typed with a capital. Suburbs that are names or common words ("Sunshine", "Nathan") are in
`SUBURBS_NEED_PREPOSITION` and only count after "in", "to", "from", "at" and so on.
