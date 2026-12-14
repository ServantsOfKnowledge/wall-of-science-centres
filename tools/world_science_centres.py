"""Build data/world-science-centres.json: every planetarium, science centre, science museum and public
observatory on Wikidata that has coordinates.

    python3 tools/world_science_centres.py [out]

Places are items that are an instance of one of the ROOTS classes or a direct subclass of one. Roots are found by
English label, so no class id is hard-coded; only direct subclasses are taken, because the full tree under
"science museum" runs into every railway and car museum, which the Wall of Museums already maps. Wikidata is CC0.
Runs weekly in GitHub Actions (.github/workflows/world-science-centres.yml); the sandbox this was written in
could not reach Wikidata, so the first run there is the first real test.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date

# Closed, or no longer a place you can visit, though Wikidata does not say so yet (Om, 2026-12-10). Same list in all four walls.
CLOSED = {'Q7433553',    # Science Gallery Dublin, closed 2022
          'Q124618436'}  # Science Gallery Atlanta, now pop-ups only, no gallery

UA = {'User-Agent': 'wall-of-science-centres-data/1.0 (open data project)', 'Accept': 'application/sparql-results+json'}
ROOTS = ['planetarium', 'science centre', 'science center', 'science museum', 'public observatory', 'space center']  # research observatories belong to the Wall of Observatories
# Order matters: first match wins.
KINDS = [('planetarium', r'planetari'),
         ('space', r'observator|space|astronom|aerospace|rocket'),
         ('centre', r'science cent|science park|discovery|children|interactive|hands-on|exploratorium'),
         ('technology', r'technolog|industr|railway|transport|aviation|computer|engineering|science museum|mining|medic')]


def sparql(query, tries=6):
    for attempt in range(tries):
        try:
            body = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', urllib.parse.urlencode({'query': query}).encode(), UA), timeout=120).read()
            return json.loads(body)['results']['bindings']
        except urllib.error.HTTPError as error:
            if error.code in (400, 500):  # 500 is usually a query timeout: the caller splits the batch
                raise
            print('retry', error, file=sys.stderr)
        except Exception as error:  # 429s, resets and client timeouts: back off
            print('retry', error, file=sys.stderr)
        time.sleep(10 * (attempt + 1))
    raise SystemExit('Wikidata did not answer')


def qid(uri):
    return uri.rsplit('/', 1)[1]


def kind_of(label):
    for kind, pattern in KINDS:
        if re.search(pattern, label or '', re.I):
            return kind
    return 'science'


def fetch(batch, classes, seen):
    """One query for a batch of classes; on a server timeout, split the batch in two and try each half."""
    try:
        rows = sparql(f'''SELECT ?a ?aLabel ?c ?coord ?countryLabel WHERE {{ VALUES ?c {{ {' '.join('wd:' + c for c in batch)} }}
          ?a wdt:P31 ?c ; wdt:P625 ?coord . FILTER NOT EXISTS {{ ?a wdt:P576|wdt:P3999 [] }} OPTIONAL {{ ?a wdt:P17 ?country }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul,fr,es,de,it,pt,ru,ja,zh,hi". }} }}''')
    except urllib.error.HTTPError:
        if len(batch) == 1:
            print('gave up on', batch[0], file=sys.stderr); return
        half = len(batch) // 2
        fetch(batch[:half], classes, seen); fetch(batch[half:], classes, seen); return
    for b in rows:
        point = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', b['coord']['value'])
        key = qid(b['a']['value'])
        name = b.get('aLabel', {}).get('value', key)
        if not point or key in seen or key in CLOSED or re.fullmatch(r'Q\d+', name):
            continue
        # 3 decimals is about 100 m, plenty for a world map, and keeps the file small.
        seen[key] = [name, round(float(point[2]), 3), round(float(point[1]), 3), b.get('countryLabel', {}).get('value', ''), key, kind_of(classes.get(qid(b['c']['value']), ''))]
    time.sleep(0.5)


def main(out):
    labels = ' '.join(f'"{l}"@en' for l in ROOTS)
    found = sparql(f'''SELECT DISTINCT ?c ?cLabel WHERE {{ VALUES ?l {{ {labels} }} ?root rdfs:label ?l ; wdt:P279 [] . ?c wdt:P279? ?root .
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}''')
    classes = {qid(b['c']['value']): b.get('cLabel', {}).get('value', '') for b in found}
    assert any('planetari' in l for l in classes.values()), 'planetarium class not found by label'
    seen = {}
    # Specific classes first, so a place that is both "planetarium" and "science museum" gets the more useful kind.
    order = sorted(classes, key=lambda c: [k for k, _ in KINDS].index(kind_of(classes[c])) if kind_of(classes[c]) != 'science' else 9)
    for i in range(0, len(order), 40):
        fetch(order[i:i + 40], classes, seen)
    assert len(seen) > 1000, f'only {len(seen)} places: refusing to overwrite'
    json.dump({'source': 'Wikidata (CC0)', 'retrieved': date.today().isoformat(), 'count': len(seen), 'fields': ['name', 'lat', 'lon', 'country', 'wikidata', 'kind'],
               'science-centres': sorted(seen.values())}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(seen), 'places from', len(classes), 'classes')


if __name__ == '__main__':
    assert [kind_of(x) for x in ('planetarium', 'public observatory', 'science centre', 'science museum', "children's museum", 'museum')] == ['planetarium', 'space', 'centre', 'technology', 'centre', 'science']
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/world-science-centres.json')
