# Wall of Science Centres

[![Wall of Science Centres: a world map of the planetariums and science centres in the guide](assets/og.png)](https://servantsofknowledge.github.io/wall-of-science-centres/)

**The world's planetariums, hands-on science centres, public observatories and science museums on one map and one wall, with their sky shows, star nights and science festivals.**

It is a sister of **[Wall of Museums](https://servantsofknowledge.github.io/wall-of-museums/)**, **[Wall of Archives](https://servantsofknowledge.github.io/wall-of-archives/)**, **[Wall of Galleries](https://servantsofknowledge.github.io/wall-of-galleries/)** and **[Wall of Libraries](https://servantsofknowledge.github.io/wall-of-libraries/)**, made by [Servants of Knowledge](https://servantsofknowledge.in/) and built the same way: one static site, no account, no ads, works offline after the first visit.

## Two layers

- **The world map** (`data/world-science-centres.json`, built by `tools/world_science_centres.py`): every item on Wikidata that is a planetarium, science centre, science museum, astronomical or public observatory, or space centre (or a direct subclass of one) and has coordinates. Refreshed every Monday by `.github/workflows/world-science-centres.yml`, which also adds states and cities (`tools/places.py`), photos and websites (`tools/photos.py`) and logos (`tools/logos.py`). It ships empty: the first push to `main` fills it.
- **The wall** (`data/science-centres.json`, built by `tools/science_centres.py`): a hand-picked list of 82 places in 36 countries, from the Nehru planetariums, Science City Kolkata and Jantar Mantar to the Eise Eisinga Planetarium, Griffith Observatory, the Adler, Miraikan, ALMA and Questacon. Each has a short description, one treasure to look for where there is one, and its shows and events.

All data work runs in GitHub Actions: the weekly world refresh, logos on wall changes, a weekly copy of wall photos (`photo-copies.yml`) and daily news (`news.yml`).

## Run it

Any static server: `python3 -m http.server` in this folder, then open http://localhost:8000.

## Add a place or an event

Add a row to `A` (or an event to `DAYS`) in `tools/science_centres.py`, run `python3 tools/science_centres.py`, and open a pull request. Places added on Wikidata reach the map at the next weekly refresh.

## Licence

Code: MIT. Data: see [LICENSE-DATA.md](LICENSE-DATA.md).
