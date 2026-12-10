#!/usr/bin/env python3
"""NORD LIVE - collecte de données ouvertes officielles (Nord / Pas-de-Calais).

Aucune clé, aucun secret. Chaque source est isolée : si l'une tombe, les autres
continuent. Sortie : data/live.json  {generated_at, sources[], items[]}
Item : {id, cat, titre, detail, lat, lon, lieu, dep, niveau(1-3), heure(ISO UTC),
        source, lien}
Pour les médias, seuls le titre, l'heure et le lien sont repris (jamais l'article).
"""
import json, re, os, sys, html, hashlib, unicodedata, datetime as dt
import urllib.request, urllib.parse
from zoneinfo import ZoneInfo
PARIS = ZoneInfo('Europe/Paris')
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'live.json')
UA = 'NordLive/1.0 (+https://kruzkova.github.io/nord-live-maquette/; open data reuse)'
NOW = dt.datetime.now(dt.timezone.utc)
DEPS = ('59', '62')

def get(url, timeout=40, raw=False, tries=3):
    import time
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
            return b if raw else b.decode('utf-8', 'replace')
        except Exception:
            if k == tries - 1: raise
            time.sleep(2 + 3 * k)

def getjson(url, **k):
    return json.loads(get(url, **k))

def iso(d):
    if d is None: return None
    if d.tzinfo is None: d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def parse_dt(s):
    if not s: return None
    s = s.strip()
    try:
        return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
    except Exception:
        pass
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(s)
    except Exception:
        return None

def mel_dt(s):
    """dataMEL publie l'heure locale de Paris suffixée à tort par « Z »."""
    if not s: return None
    try:
        return dt.datetime.fromisoformat(s.replace('Z', '')[:19]).replace(tzinfo=PARIS)
    except Exception:
        return None

def strip_html(s):
    s = re.sub(r'<br\s*/?>', ' ', s or '', flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\u200b', ' ')
    return re.sub(r'\s+', ' ', s).strip()

def slug(s):
    s = unicodedata.normalize('NFD', s.lower())
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def short(s, n=280):
    s = s.strip()
    return s if len(s) <= n else s[:n - 1].rsplit(' ', 1)[0] + '…'

# ---------------------------------------------------------------- communes 59/62
COMMUNES = {}   # slug -> {nom, dep, lat, lon, pop}
def load_communes():
    for d in DEPS:
        try:
            for c in getjson(f'https://geo.api.gouv.fr/departements/{d}/communes?fields=nom,centre,population'):
                lon, lat = c['centre']['coordinates']
                COMMUNES[slug(c['nom'])] = {'nom': c['nom'], 'dep': d, 'lat': lat, 'lon': lon, 'pop': c.get('population') or 0}
        except Exception as e:
            print('communes', d, e, file=sys.stderr)
    COMMUNES.setdefault('lille', {'nom': 'Lille', 'dep': '59', 'lat': 50.6311, 'lon': 3.0468, 'pop': 236000})
    COMMUNES.setdefault('arras', {'nom': 'Arras', 'dep': '62', 'lat': 50.2898, 'lon': 2.7652, 'pop': 41000})

def commune(name):
    return COMMUNES.get(slug(name))

def h(x):
    return hashlib.md5(str(x).encode()).hexdigest()[:10]

def nearest(lat, lon):
    best, bd = None, 1e9
    for c in COMMUNES.values():
        if c['pop'] < 2000: continue
        d = (c['lat'] - lat) ** 2 + ((c['lon'] - lon) * 0.64) ** 2
        if d < bd: best, bd = c, d
    return best

def find_commune_in(text, min_pop=8000):
    t = ' ' + slug(text).replace('-', ' ') + ' '
    hits = [c for c in COMMUNES.values() if c['pop'] >= min_pop and ' ' + slug(c['nom']).replace('-', ' ') + ' ' in t]
    return max(hits, key=lambda c: c['pop']) if hits else None

def reverse(lat, lon):
    try:
        r = getjson(f'https://geo.api.gouv.fr/communes?lat={lat}&lon={lon}&fields=nom,codeDepartement', timeout=15)
        if r: return r[0]['nom'], r[0]['codeDepartement']
    except Exception:
        pass
    return None, None

ITEMS, SOURCES = [], []
CUR = {'sid': None}
try:
    PREV = json.load(open(OUT, encoding='utf-8')).get('items', [])
except Exception:
    PREV = []
def add(**it):
    it['sid'] = CUR['sid']
    it.setdefault('niveau', 1); it.setdefault('detail', '')
    it['lat'] = round(float(it['lat']), 5); it['lon'] = round(float(it['lon']), 5)
    ITEMS.append(it)

def source(sid, nom, url, licence, freq, cats):
    def deco(fn):
        def run():
            n0 = len(ITEMS)
            rec = {'id': sid, 'nom': nom, 'url': url, 'licence': licence, 'frequence': freq, 'cats': cats}
            CUR['sid'] = sid
            try:
                fn(); rec['statut'] = 'ok'
            except Exception as e:
                del ITEMS[n0:]
                rec['erreur'] = f'{type(e).__name__}: {e}'[:200]
                old = [i for i in PREV if i.get('sid') == sid]
                ITEMS.extend(old)
                rec['statut'] = 'cache' if old else 'erreur'
                print('SOURCE', sid, 'ERREUR', e, '-> cache' if old else '', file=sys.stderr)
            rec['items'] = len(ITEMS) - n0
            SOURCES.append(rec)
        return run
    return deco

# ---------------------------------------------------------------- MÉTÉO
METEO_CITIES = ['Lille', 'Dunkerque', 'Calais', 'Boulogne-sur-Mer', 'Arras', 'Lens', 'Valenciennes', 'Maubeuge', 'Cambrai', 'Douai']
WMO = {0: 'Ciel clair', 1: 'Plutôt dégagé', 2: 'Partiellement nuageux', 3: 'Couvert', 45: 'Brouillard', 48: 'Brouillard givrant',
       51: 'Bruine légère', 53: 'Bruine', 55: 'Bruine forte', 56: 'Bruine verglaçante', 57: 'Bruine verglaçante forte',
       61: 'Pluie faible', 63: 'Pluie modérée', 65: 'Pluie forte', 66: 'Pluie verglaçante', 67: 'Pluie verglaçante forte',
       71: 'Neige faible', 73: 'Neige modérée', 75: 'Neige forte', 77: 'Grains de neige', 80: 'Averses faibles',
       81: 'Averses', 82: 'Averses violentes', 85: 'Averses de neige', 86: 'Fortes averses de neige', 95: 'Orage',
       96: 'Orage avec grêle', 99: 'Orage avec forte grêle'}

@source('open-meteo', 'Open-Meteo (modèles Météo-France AROME/ARPEGE…)', 'https://open-meteo.com/',
        'CC BY 4.0', 'toutes les 15 min', ['meteo'])
def s_meteo():
    cs = [commune(n) for n in METEO_CITIES]
    url = ('https://api.open-meteo.com/v1/forecast?latitude=' + ','.join(str(c['lat']) for c in cs) +
           '&longitude=' + ','.join(str(c['lon']) for c in cs) +
           '&current=temperature_2m,weather_code,wind_speed_10m,wind_gusts_10m,precipitation&timezone=UTC&models=meteofrance_seamless')
    data = getjson(url)
    for c, d in zip(cs, data):
        cur = d['current']
        g = cur.get('wind_gusts_10m') or 0
        code = cur.get('weather_code')
        niv = 3 if g >= 90 or code in (66, 67, 75, 82, 86, 96, 99) else 2 if g >= 60 or code in (56, 57, 65, 73, 81, 95) else 1
        add(id=f'om-{slug(c["nom"])}', cat='meteo', lieu=c['nom'], dep=c['dep'], lat=c['lat'], lon=c['lon'],
            titre=f'{c["nom"]} : {round(cur["temperature_2m"])} °C, {WMO.get(code, "—").lower()}, rafales {round(g)} km/h',
            detail=f'Conditions actuelles : température {cur["temperature_2m"]} °C, vent moyen {cur["wind_speed_10m"]} km/h, '
                   f'rafales {g} km/h, précipitations {cur["precipitation"]} mm (dernier quart d\'heure).',
            niveau=niv, heure=iso(dt.datetime.fromisoformat(cur['time']).replace(tzinfo=dt.timezone.utc)),
            source='Open-Meteo', lien=f'https://open-meteo.com/en/docs#latitude={c["lat"]}&longitude={c["lon"]}')

# ---------------------------------------------------------------- VIGILANCE MÉTÉO-FRANCE
PHEN = {'1': 'Vent violent', '2': 'Pluie-inondation', '3': 'Orages', '4': 'Crues', '5': 'Neige-verglas', '6': 'Canicule',
        '7': 'Grand froid', '8': 'Avalanches', '9': 'Vagues-submersion'}
COUL = {1: 'verte', 2: 'jaune', 3: 'orange', 4: 'rouge'}
VIGI = {}

@source('vigilance', 'Météo-France – Vigilance météorologique (data.gouv.fr)', 'https://www.data.gouv.fr/datasets/vigilance-meteorologique',
        'Licence Ouverte 2.0 (Etalab)', '2 fois par jour (≈ 6 h et 16 h) et en cas d\'évolution', ['officiel'])
def s_vigi():
    base = 'https://files.data.gouv.fr/meteofrance/data/vigilance/'
    tree = getjson(base + 'vigilance-hexagone-tree.json', timeout=60)
    best = None
    for y in sorted(tree, reverse=True):
        for m in sorted(tree[y], reverse=True):
            for d in sorted(tree[y][m], reverse=True):
                for hh in sorted(tree[y][m][d], reverse=True):
                    if 'CDP_CARTE_EXTERNE.json' in tree[y][m][d][hh]:
                        best = f'{y}/{m}/{d}/{hh}'; break
                if best: break
            if best: break
        if best: break
    data = getjson(base + 'metropole/' + best + '/CDP_CARTE_EXTERNE.json')
    p = data['product']; upd = p['update_time']
    VIGI['maj'] = upd
    for per in p['periods']:
        for dz in per['timelaps']['domain_ids']:
            did = dz['domain_id']
            if did not in ('59', '62', '5999', '6299'): continue
            phen = {PHEN.get(x['phenomenon_id'], x['phenomenon_id']): int(x['phenomenon_max_color_id']) for x in dz['phenomenon_items']}
            VIGI.setdefault(per['echeance'], {})[did] = {'max': int(dz['max_color_id']), 'phen': phen}
    for dep, ville in (('59', 'Lille'), ('62', 'Arras')):
        j = VIGI.get('J', {}).get(dep)
        if not j: continue
        c = commune(ville)
        coast = VIGI.get('J', {}).get(dep + '99')
        mx = max([j['max']] + ([coast['max']] if coast else []))
        actifs = [f'{k} ({COUL[v]})' for k, v in j['phen'].items() if v > 1]
        nom = 'Nord' if dep == '59' else 'Pas-de-Calais'
        titre = (f'Vigilance {COUL[mx]} – {nom} ({dep})' + (f' : {", ".join(actifs)}' if actifs else ' : pas de vigilance particulière'))
        j1 = VIGI.get('J1', {}).get(dep)
        detail = (f'Niveau de vigilance Météo-France pour aujourd\'hui : {COUL[mx]}. ' +
                  ('Phénomènes : ' + ', '.join(f'{k} {COUL[v]}' for k, v in j['phen'].items()) + '. ') +
                  (f'Demain : vigilance {COUL[j1["max"]]}.' if j1 else ''))
        add(id=f'vigi-{dep}', cat='officiel', lieu=f'{nom} ({dep})', dep=dep, lat=c['lat'], lon=c['lon'],
            titre=titre, detail=detail, niveau=min(3, max(1, mx - 1)) if mx > 1 else 1, heure=upd,
            source='Météo-France', lien='https://vigilance.meteofrance.fr/fr/' + ('nord' if dep == '59' else 'pas-de-calais'))

# ---------------------------------------------------------------- VIGICRUES
@source('vigicrues', 'Vigicrues – vigilance crues (Ministère de la Transition écologique)', 'https://www.vigicrues.gouv.fr/',
        'Licence Ouverte 2.0 (Etalab)', 'au moins 2 fois par jour (10 h et 16 h)', ['officiel'])
def s_vigicrues():
    d = getjson('https://www.vigicrues.gouv.fr/services/1/InfoVigiCru.geojson', timeout=60)
    maj = d.get('DtHrInfoVigiCru')
    when = parse_dt(maj.replace('/', '-').replace(' ', 'T')) if maj else NOW
    if when and when.tzinfo is None: when = when.replace(tzinfo=dt.timezone(dt.timedelta(hours=1)))
    region = []
    for f in d['features']:
        coords = []
        def walk(x):
            if isinstance(x, (list, tuple)) and x and isinstance(x[0], (int, float)): coords.append(x)
            elif isinstance(x, (list, tuple)):
                for y in x: walk(y)
        walk(f['geometry']['coordinates'])
        if not coords: continue
        lon = sum(c[0] for c in coords) / len(coords); lat = sum(c[1] for c in coords) / len(coords)
        if not (50.0 < lat < 51.12 and 1.55 < lon < 4.25): continue
        region.append((f['properties'], lat, lon))
    COUL2 = {1: 'vert', 2: 'jaune', 3: 'orange', 4: 'rouge'}
    alert = [r for r in region if int(r[0].get('NivInfViCr') or 1) > 1]
    for p, lat, lon in alert:
        n = int(p['NivInfViCr']); c = nearest(lat, lon)
        add(id=f'vc-{p["CdEntCru"]}', cat='officiel', lieu=c['nom'] if c else p['lbentcru'], dep=c['dep'] if c else '59',
            lat=lat, lon=lon, titre=f'Vigilance crues {COUL2[n]} : {p["lbentcru"]}',
            detail=f'Le tronçon « {p["lbentcru"]} » est placé en vigilance {COUL2[n]} par Vigicrues.',
            niveau=min(3, n - 1), heure=iso(when), source='Vigicrues', lien='https://www.vigicrues.gouv.fr/')
    noms = sorted({p['lbentcru'] for p, _, _ in region})
    c = commune('Armentières')
    add(id='vc-synthese', cat='officiel', lieu='Bassins du Nord', dep='59', lat=c['lat'], lon=c['lon'],
        titre=(f'Vigicrues : {len(region)} tronçons surveillés, ' +
               ('tous en vigilance verte' if not alert else f'{len(alert)} en vigilance jaune ou plus')),
        detail='Tronçons suivis dans le Nord et le Pas-de-Calais : ' + ', '.join(noms) + '.',
        niveau=1 if not alert else 2, heure=iso(when), source='Vigicrues', lien='https://www.vigicrues.gouv.fr/')

# ---------------------------------------------------------------- QUALITÉ DE L'AIR
@source('atmo', 'Atmo Hauts-de-France – indice ATMO « 3 jours »', 'https://data-atmo-hdf.opendata.arcgis.com/',
        'ODbL 1.0', '1 fois par jour (vers 12 h)', ['meteo'])
def s_atmo():
    codes = {'59350': 'Lille', '59183': 'Dunkerque', '62041': 'Arras', '62193': 'Calais', '62498': 'Lens',
             '59606': 'Valenciennes', '62160': 'Boulogne-sur-Mer', '59178': 'Douai'}
    q = urllib.parse.urlencode({'where': "code_zone IN (" + ','.join(f"'{c}'" for c in codes) + ") AND date_ech >= CURRENT_DATE - 1",
                                'outFields': 'date_ech,code_qual,lib_qual,lib_zone,code_zone,date_dif', 'outSR': '4326', 'f': 'json'})
    d = getjson('https://services8.arcgis.com/rxZzohbySMKHTNcy/arcgis/rest/services/ind_hdf_3j/FeatureServer/0/query?' + q)
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=1))).date()
    by = {}
    for f in d.get('features', []):
        a = f['attributes']
        day = dt.datetime.fromtimestamp(a['date_ech'] / 1000, dt.timezone.utc).date()
        by.setdefault(a['code_zone'], {})[day] = (a, f['geometry'])
    for code, nom in codes.items():
        days = by.get(code, {})
        if today not in days: continue
        a, g = days[today]
        dem = days.get(today + dt.timedelta(days=1))
        q_ = int(a['code_qual'] or 0)
        add(id=f'atmo-{code}', cat='meteo', lieu=nom, dep=code[:2], lat=g['y'], lon=g['x'],
            titre=f'Qualité de l\'air à {nom} : {a["lib_qual"].lower()} (indice {q_}/6)',
            detail=f'Indice ATMO du jour : {a["lib_qual"]} ({q_}/6).' + (f' Prévision pour demain : {dem[0]["lib_qual"].lower()}.' if dem else ''),
            niveau=3 if q_ >= 5 else 2 if q_ >= 4 else 1,
            heure=iso(dt.datetime.fromtimestamp(a['date_dif'] / 1000, dt.timezone.utc)) if a.get('date_dif') else iso(NOW),
            source='Atmo Hauts-de-France', lien='https://www.atmo-hdf.fr/')

# ---------------------------------------------------------------- TRAFIC BISON FUTÉ (DATEX II)
D2 = '{http://datex2.eu/schema/2/2_0}'
TYPES = {'MaintenanceWorks': ('Travaux', 1), 'ConstructionWorks': ('Chantier', 1), 'ReroutingManagement': ('Déviation', 1),
         'GeneralObstruction': ('Obstacle sur la chaussée', 2), 'Accident': ('Accident', 3), 'VehicleObstruction': ('Véhicule gênant', 2),
         'AbnormalTraffic': ('Trafic perturbé', 2), 'RoadOrCarriagewayOrLaneManagement': ('Fermeture / restriction de voie', 2),
         'PoorEnvironmentConditions': ('Conditions météo difficiles', 2), 'NetworkManagement': ('Gestion du trafic', 1),
         'AnimalPresenceObstruction': ('Animal sur la chaussée', 2), 'WeatherRelatedRoadConditions': ('Route glissante', 2),
         'EnvironmentalObstruction': ('Obstacle (environnement)', 2), 'GeneralNetworkManagement': ('Gestion du trafic', 1)}
ROADS = {}

@source('bison-fute', 'Bison Futé / DIR Nord – événements routiers DATEX II (tipi.bison-fute.gouv.fr)',
        'https://transport.data.gouv.fr/datasets/etat-de-circulation-en-temps-reel-sur-le-reseau-national-routier-non-concede',
        'Licence Ouverte 2.0 (Etalab)', 'temps réel (snapshot ≈ 6 min)', ['trafic'])
def s_bison():
    xml = get('https://tipi.bison-fute.gouv.fr/bison-fute-ouvert/publicationsDIR/Evenementiel-DIR/grt/RRN/content.xml', raw=True, timeout=90)
    root = ET.fromstring(xml)
    seen = set(); cache = {}
    for rec in root.iter(D2 + 'situationRecord'):
        la = rec.find(f'.//{D2}latitude'); lo = rec.find(f'.//{D2}longitude')
        if la is None or lo is None: continue
        lat, lon = float(la.text), float(lo.text)
        if not (49.98 < lat < 51.12 and 1.55 < lon < 4.3): continue
        st = parse_dt(rec.findtext(f'.//{D2}overallStartTime')); en = parse_dt(rec.findtext(f'.//{D2}overallEndTime'))
        if en and en < NOW: continue
        if st and st > NOW + dt.timedelta(hours=12): continue
        key = (round(lat, 3), round(lon, 3))
        if key not in cache: cache[key] = reverse(lat, lon)
        nom, dep = cache[key]
        if dep not in DEPS: continue
        typ = (rec.get('{http://www.w3.org/2001/XMLSchema-instance}type') or '').split(':')[-1]
        lib, niv = TYPES.get(typ, ('Événement', 1))
        rn = rec.findtext(f'.//{D2}roadNumber') or ''
        m = re.match(r'([ADNM])0*(\d+)', rn)
        road = f'{m.group(1)}{m.group(2)}' if m else (rn or 'Bretelle')
        com = [strip_html(v.text) for c in rec.findall(D2 + 'generalPublicComment') for v in c.iter(D2 + 'value') if v.text]
        direction = next((c for c in com if c.startswith('De ')), '')
        lieu_txt = next((c for c in com if 'situé' in c), '')
        lanes = rec.findtext(f'.//{D2}numberOfLanesRestricted')
        if typ == 'Accident' or (lanes and lanes.isdigit() and int(lanes) > 0): niv = max(niv, 2)
        if rec.findtext(f'.//{D2}overallSeverity') in ('high', 'highest'): niv = 3
        rid = rec.get('id')
        if rid in seen: continue
        seen.add(rid)
        heure = parse_dt(rec.findtext(f'.//{D2}situationRecordVersionTime')) or st or NOW
        titre = f'{road} · {lib}' + (f' · {direction}' if direction else '') + (f' ({nom})' if nom else '')
        detail = ' · '.join(x for x in [lieu_txt.replace('Point particulier : ', ''), direction,
                                         'Hors voie de circulation' if 'Hors voie de circulation' in com else '',
                                         (f'Fin prévue : {en.astimezone(dt.timezone(dt.timedelta(hours=1))).strftime("%d/%m %H:%M")}' if en else '')] if x)
        add(id=f'bf-{rid}', cat='trafic', lieu=nom or road, dep=dep, lat=lat, lon=lon, titre=titre, detail=short(detail, 400),
            niveau=niv, heure=iso(heure), source='Bison Futé / DIR Nord', lien='https://www.bison-fute.gouv.fr/', route=road)
        ROADS.setdefault(road, []).append({'type': lib, 'niveau': niv, 'lieu': nom, 'dir': direction})

# ---------------------------------------------------------------- ILÉVIA PERTURBATIONS
LINES = {'ME1': 'Métro ligne 1', 'ME2': 'Métro ligne 2', 'RME1': 'Bus relais métro 1', 'RME2': 'Bus relais métro 2',
         'TRA': 'Tramway', 'TRB': 'Tramway', 'TRR': 'Tramway R', 'TRT': 'Tramway T'}

@source('ilevia', 'Ilévia – perturbations du réseau (dataMEL, Métropole Européenne de Lille)',
        'https://data.lillemetropole.fr/geoserver/ogc/features/v1/collections/dsp_ilevia:perturbations',
        'Licence Ouverte 2.0 (Etalab)', 'temps réel', ['transports'])
def s_ilevia():
    d = getjson('https://data.lillemetropole.fr/geoserver/ogc/features/v1/collections/dsp_ilevia:perturbations/items?limit=500')
    lille = commune('Lille'); seen = set()
    for f in d['features']:
        p = f['properties']
        fin = mel_dt(p.get('heure_fin_prevue'))
        if fin and fin < NOW: continue
        mid = p.get('identifiant_message') or p.get('identifiant_perturbation')
        if mid in seen: continue
        seen.add(mid)
        line = re.sub(r'^.*LineRef::|:LOC$', '', p.get('cible') or '')
        lname = LINES.get(line, f'Ligne {line}')
        msg = strip_html(p.get('message'))
        # incident ponctuel « interrompue jusque 08h45 » déjà terminé aujourd'hui -> ignoré
        mod = mel_dt(p.get('date_modification'))
        mj = re.search(r"jusqu(?:e|'à|’à)\s+(\d{1,2})\s*h\s*(\d{2})?", msg)
        if mj and mod:
            nowp = NOW.astimezone(PARIS)
            end = mod.replace(hour=int(mj.group(1)) % 24, minute=int(mj.group(2) or 0), second=0)
            if end < mod: end += dt.timedelta(days=1)
            if end < nowp: continue
        c = find_commune_in(msg) or lille
        first = re.split(r'(?<=[.!])\s', msg)[0]
        niv = 2 if (p.get('type_perturbation') == 'Perturbation') else 1
        if re.search(r'interromp|ne circul|supprim', msg, re.I): niv = max(niv, 2)
        add(id=f'il-{h(mid)}', cat='transports', lieu=c['nom'], dep='59', lat=c['lat'], lon=c['lon'],
            titre=f'Ilévia {lname} : {short(first, 120)}', detail=short(msg, 500), niveau=niv,
            heure=iso(mel_dt(p.get('date_modification')) or NOW), source='Ilévia (dataMEL)',
            lien='https://www.ilevia.fr/fr/infos-trafic', ligne=lname)

# ---------------------------------------------------------------- V'LILLE
@source('vlille', 'V\'Lille – disponibilité en temps réel (dataMEL / Ilévia)',
        'https://transport.data.gouv.fr/datasets/ilevia-vlille-disponibilite-en-temps-reel',
        'Licence Ouverte 2.0 (Etalab)', 'temps réel (≈ 1 min)', ['transports'])
def s_vlille():
    d = getjson('https://data.lillemetropole.fr/geoserver/ogc/features/v1/collections/dsp_ilevia:vlille_temps_reel/items?limit=1000')
    F = [f['properties'] for f in d['features']]
    act = [p for p in F if p['etat'] != 'RÉFORMÉ']
    ok = [p for p in act if p['etat'] == 'EN SERVICE']
    vides = [p for p in ok if (p.get('nb_velos_dispo') or 0) == 0]
    velos = sum(p.get('nb_velos_dispo') or 0 for p in ok)
    last = max((mel_dt(p.get('date_modification')) for p in F if p.get('date_modification')), default=NOW)
    lille = commune('Lille')
    hs = [p for p in act if p['etat'] in ('HORS SERVICE', 'IN_MAINTENANCE', 'EN MAINTENANCE')]
    add(id='vl-synthese', cat='transports', lieu='Métropole lilloise', dep='59', lat=lille['lat'], lon=lille['lon'],
        titre=f'V\'Lille : {velos} vélos disponibles dans {len(ok)} stations, {len(vides)} stations vides',
        detail=f'{len(act)} stations actives, {len(ok)} en service, {len(hs)} hors service ou en maintenance, {len(vides)} sans vélo disponible.',
        niveau=2 if len(vides) > len(ok) * 0.25 else 1, heure=iso(last), source='V\'Lille (dataMEL)',
        lien='https://www.ilevia.fr/fr/vlille')
    for p in [x for x in hs if not x['nom'].lower().startswith('station mobile')][:12]:
        etat = 'en maintenance' if 'MAINT' in p['etat'] else 'hors service'
        add(id=f'vl-{p["identifiant_station"]}', cat='transports', lieu=p['commune'].title(), dep='59', lat=p['y'], lon=p['x'],
            titre=f'Station V\'Lille « {p["nom"].title()} » {etat}', detail=f'{p["adresse"]}, {p["commune"].title()}. État : {etat}.',
            niveau=1, heure=iso(mel_dt(p.get('date_modification')) or last), source='V\'Lille (dataMEL)',
            lien='https://www.ilevia.fr/fr/vlille')

# ---------------------------------------------------------------- SNCF / TER HAUTS-DE-FRANCE
@source('sncf', 'SNCF – alertes GTFS-RT TER/Intercités/TGV (transport.data.gouv.fr)',
        'https://transport.data.gouv.fr/datasets/horaires-sncf', 'ODbL 1.0', 'temps réel (≈ 2 min)', ['transports'])
def s_sncf():
    from google.transit import gtfs_realtime_pb2 as g
    feed = g.FeedMessage(); feed.ParseFromString(get('https://proxy.transport.data.gouv.fr/resource/sncf-gtfs-rt-service-alerts', raw=True))
    KW = ['Hauts-de-France', 'HDF', 'Lille', 'Dunkerque', 'Arras', 'Calais', 'Boulogne', 'Lens', 'Valenciennes', 'Douai',
          'Béthune', 'Hazebrouck', 'Maubeuge', 'Cambrai', 'Saint-Omer', 'Roubaix', 'Tourcoing', 'Armentières', 'Aulnoye']
    fr = lambda ts: next((t.text for t in ts.translation if t.language.lower().startswith('fr')),
                         ts.translation[0].text if ts.translation else '')
    generic = {}
    for e in feed.entity:
        a = e.alert
        head, desc = strip_html(fr(a.header_text)), strip_html(fr(a.description_text))
        for k_, v_ in {'Boulogne Ville': 'Boulogne-sur-Mer', 'Lille Flandres': 'Lille', 'Lille Europe': 'Lille', 'Calais Ville': 'Calais', 'Calais Fréthun': 'Calais'}.items():
            if head.strip() == k_: head = v_
        txt = head + ' ' + desc
        if not any(k in txt for k in KW): continue
        if a.active_period:
            act = any((p.start == 0 or p.start <= NOW.timestamp()) and (p.end == 0 or p.end >= NOW.timestamp()) for p in a.active_period)
            if not act: continue
        start = min((p.start for p in a.active_period if p.start), default=feed.header.timestamp)
        trains = sorted({re.sub(r'\D', '', ie.trip.trip_id)[:6] for ie in a.informed_entity if ie.trip.trip_id})
        if re.search(r'Votre train', desc) and not commune(head.strip()):
            k = head.strip()
            generic.setdefault(k, {'trains': set(), 't': start, 'desc': desc})
            generic[k]['trains'].update(trains); generic[k]['t'] = max(generic[k]['t'], start)
            continue
        c = commune(head.strip()) or find_commune_in(txt, 15000) or commune('Lille')
        add(id=f'sncf-{h(e.id)}', cat='transports', lieu=c['nom'], dep=c['dep'], lat=c['lat'], lon=c['lon'],
            titre=f'TER HDF : {short(head if not commune(head.strip()) else desc, 130)}', detail=short(desc, 500),
            niveau=2 if a.effect in (1, 2, 3) or re.search(r'suppress|supprim|interromp', txt, re.I) else 1,
            heure=iso(dt.datetime.fromtimestamp(start, dt.timezone.utc)), source='SNCF (GTFS-RT)',
            lien='https://www.ter.sncf.com/hauts-de-france/se-deplacer/info-trafic')
    lille = commune('Lille')
    for head, gk in generic.items():
        n = len(gk['trains'])
        add(id=f'sncf-g-{slug(head)[:30]}', cat='transports', lieu='Réseau TER HDF', dep='59', lat=lille['lat'], lon=lille['lon'],
            titre=f'TER HDF : {n} train{"s" if n > 1 else ""} supprimé{"s" if n > 1 else ""} ou modifié{"s" if n > 1 else ""} – {head.strip().lower()}',
            detail=short(gk['desc'], 300) + (' Trains concernés : ' + ', '.join(sorted(gk['trains'])[:20]) + '.' if gk['trains'] else ''),
            niveau=2, heure=iso(dt.datetime.fromtimestamp(gk['t'], dt.timezone.utc)), source='SNCF (GTFS-RT)',
            lien='https://www.ter.sncf.com/hauts-de-france/se-deplacer/info-trafic')

# ---------------------------------------------------------------- SORTIES (OpenAgenda via Opendatasoft)
@source('openagenda', 'OpenAgenda – événements publics (jeu Opendatasoft « evenements-publics-openagenda »)',
        'https://public.opendatasoft.com/explore/dataset/evenements-publics-openagenda/', 'Licence Ouverte 1.0 (Etalab)',
        'quotidienne', ['sorties'])
def s_agenda():
    q = urllib.parse.urlencode({
        'where': 'location_department in ("Nord","Pas-de-Calais") and lastdate_end >= now() and firstdate_begin <= now(days=2)',
        'select': 'uid,title_fr,daterange_fr,firstdate_begin,lastdate_begin,lastdate_end,location_city,location_name,location_coordinates,location_postalcode,canonicalurl,timings,keywords_fr',
        'order_by': 'lastdate_end', 'limit': '100'})
    d = getjson('https://public.opendatasoft.com/api/explore/v2.1/catalog/datasets/evenements-publics-openagenda/records?' + q)
    out = []
    SKIP = re.compile(r'recrut|france ?travail|emploi|cv\b|candidat|permanence|job ?dating|mission locale|atelier|senior|sophrologie|scolaires|licenci|passeport num', re.I)
    seen_t = set()
    for r in d.get('results', []):
        if not r.get('location_coordinates') or not r.get('title_fr'): continue
        if SKIP.search(r['title_fr']): continue
        k = slug(r['title_fr'] + (r.get('location_city') or ''))
        if k in seen_t: continue
        seen_t.add(k)
        try: tim = json.loads(r.get('timings') or '[]')
        except Exception: tim = []
        nxt = None
        for t in tim:
            b, e = parse_dt(t.get('begin')), parse_dt(t.get('end'))
            if e and e >= NOW and b and b <= NOW + dt.timedelta(days=2):
                nxt = b; break
        if not nxt: continue
        out.append((nxt, r))
    out.sort(key=lambda x: x[0])
    for nxt, r in out[:30]:
        dep = (r.get('location_postalcode') or '59')[:2]
        if dep not in DEPS: dep = '59'
        add(id=f'oa-{r["uid"]}', cat='sorties', lieu=r.get('location_city') or '', dep=dep,
            lat=r['location_coordinates']['lat'], lon=r['location_coordinates']['lon'],
            titre=short(r['title_fr'], 140), detail=f'{r.get("daterange_fr") or ""} · {r.get("location_name") or ""}, {r.get("location_city") or ""}'.strip(' ·,'),
            niveau=1, heure=iso(nxt), source='OpenAgenda', lien=r.get('canonicalurl') or 'https://openagenda.com/')

# ---------------------------------------------------------------- MÉDIAS RÉGIONAUX (titres + liens uniquement)
TEAMS = [(r'\bLOSC\b|Lille OSC|\bDogues\b', "Villeneuve-d'Ascq"), (r'RC ?Lens|Sang et Or|Bollaert', 'Lens'),
         (r'USL Dunkerque|Dunkerque', 'Dunkerque'), (r'\bVAFC\b|Valenciennes', 'Valenciennes'),
         (r'Lille M[ée]tropole|\bLMRCV\b|\bLMHB\b', 'Lille'), (r'Arras', 'Arras'), (r'Boulogne', 'Boulogne-sur-Mer'),
         (r'Calais', 'Calais'), (r'Roubaix', 'Roubaix'), (r'Tourcoing', 'Tourcoing'), (r'\bLille\b', 'Lille')]
FAITS = re.compile(r'faits? divers|police|gendarm|justice|tribunal|procès|accident|incendie|meurtre|agress|interpell|trafic de drogue|'
                   r'drogue|braquage|vol\b|disparu|secours|pompiers|enquête|mort\b|décès|blessé|condamn|garde à vue|noyade|collision|feu\b', re.I)
SPORT = re.compile(r'sport|football|ligue 1|ligue des champions|losc|rc ?lens|basket|handball|rugby|cyclisme|tennis|athl|boxe|hockey|natation', re.I)

def media_locate(link, title):
    path = urllib.parse.urlparse(link).path.strip('/').split('/')
    dep = None; com = None
    for i, seg in enumerate(path):
        if seg.startswith('nord-') or seg == 'nord': dep = '59'
        elif seg.startswith('pas-de-calais'): dep = '62'
        elif seg in ('somme', 'aisne', 'oise') or seg.startswith(('somme-', 'aisne-', 'oise-')): dep = 'X'
        if dep and i + 1 < len(path) and path[i + 1] in COMMUNES and dep in DEPS:
            com = COMMUNES[path[i + 1]]; break
    if dep == 'X': return None
    if not com:
        for rx, name in TEAMS:
            if re.search(rx, title): com = commune(name); break
    if not com: com = find_commune_in(title, 10000)
    if not com and dep: com = commune('Lille' if dep == '59' else 'Arras')
    return com

def rss(url):
    root = ET.fromstring(get(url, raw=True))
    for it in root.iter('item'):
        yield (strip_html(it.findtext('title') or ''), (it.findtext('link') or '').split('?')[0],
               parse_dt(it.findtext('pubDate')), ' '.join(c.text or '' for c in it.findall('category')))

def media(sid, nom, url, src, cat_fn, region_required=True, maxn=15, cats=None):
    @source(sid, nom, url, 'Titres et liens issus du flux RSS public (contenu © ' + src + ', non reproduit)', 'à chaque publication', cats)
    def run():
        n = 0
        for titre, link, when, cats_ in rss(url):
            if not titre or not when or NOW - when > dt.timedelta(hours=48): continue
            cat = cat_fn(titre, cats_, link)
            if not cat: continue
            if any(i['lien'] == link for i in ITEMS): continue
            com = media_locate(link, titre)
            if not com:
                if region_required: continue
                com = commune('Lille')
            add(id=f'{sid}-{h(link)}', cat=cat, lieu=com['nom'], dep=com['dep'], lat=com['lat'], lon=com['lon'],
                titre=titre, detail='', niveau=1, heure=iso(when), source=src, lien=link, media=True)
            n += 1
            if n >= maxn: break
    return run

def cat_faits(t, c, l): return 'faits' if FAITS.search(t + ' ' + c) and not SPORT.search(c) else None
def cat_sport(t, c, l): return 'sport' if SPORT.search(t + ' ' + c + ' ' + l) else None
def cat_ici_sport(t, c, l): return 'sport'

RUNS = [s_meteo, s_vigi, s_vigicrues, s_atmo, s_bison, s_ilevia, s_vlille, s_sncf, s_agenda,
        media('ici-sport', 'ICI Nord (ex-France Bleu) – flux RSS Sports', 'https://www.francebleu.fr/rss/nord/rubrique/sports.xml', 'ICI Nord', cat_ici_sport, False, 12, ['sport']),
        media('f3-sport', 'France 3 Hauts-de-France – flux RSS (filtre sport)', 'https://france3-regions.francetvinfo.fr/hauts-de-france/rss', 'France 3 Hauts-de-France', cat_sport, True, 8, ['sport']),
        media('ici-faits', 'ICI Nord – flux RSS Infos (filtre faits divers)', 'https://www.francebleu.fr/rss/nord/rubrique/infos.xml', 'ICI Nord', cat_faits, True, 12, ['faits']),
        media('f3-faits', 'France 3 Hauts-de-France – flux RSS (filtre faits divers)', 'https://france3-regions.francetvinfo.fr/hauts-de-france/rss', 'France 3 Hauts-de-France', cat_faits, True, 12, ['faits'])]

def main():
    load_communes()
    for r in RUNS: r()
    ITEMS.sort(key=lambda i: i['heure'] or '', reverse=True)
    out = {'generated_at': iso(NOW), 'zone': 'Nord (59) et Pas-de-Calais (62)', 'vigilance': VIGI, 'routes': ROADS,
           'sources': SOURCES + [{'id': 'fond', 'nom': 'Fond de carte © OpenStreetMap contributors, © CARTO / Esri', 'url': 'https://www.openstreetmap.org/copyright',
                                  'licence': 'ODbL (OSM)', 'frequence': '—', 'statut': 'ok', 'items': 0, 'cats': []},
                                 {'id': 'geo', 'nom': 'API Découpage administratif (geo.api.gouv.fr) – géolocalisation des communes', 'url': 'https://geo.api.gouv.fr/',
                                  'licence': 'Licence Ouverte 2.0 (Etalab)', 'frequence': '—', 'statut': 'ok' if COMMUNES else 'erreur', 'items': 0, 'cats': []}],
           'items': ITEMS}
    ok = sum(1 for s in SOURCES if s['statut'] == 'ok')
    if not ITEMS:
        print('Aucun item collecté, live.json conservé', file=sys.stderr); sys.exit(1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=0, separators=(',', ':'))
    print(f'{len(ITEMS)} items, {ok}/{len(SOURCES)} sources OK')
    for s in SOURCES: print(f'  {s["statut"]:7} {s["items"]:3}  {s["id"]}  {s.get("erreur", "")}')

if __name__ == '__main__':
    main()
