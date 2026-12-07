""" Preset regions, manipulation of new ones. """
import json, os, math
from pathlib import Path
from . import config as c
from .regions import Site
from .naming import site_file
from .settings import PersonalSettings as PS

PRESETS = {
    'VietNam': {
        'CaMau': {'aoi': {'type': 'asset', 'id': 'projects/gen-lang-client-0104242715/assets/mangrove_aoi'}},
        'CanGio': {'aoi': {'type': 'bbox', 'coords': [106.7254, 10.3707, 107.0591, 10.6867]}},
    },
    'Indonesia': {
        'Papua': {'aoi': {'type': 'gaul', 'level': 1, 'country': 'Indonesia', 'keywords': ['Papua']},
                  'tile_km2': PS.get_tile_km2(), 's2_max_cloud': 60},
        'Sumatra': {'aoi': {'type': 'gaul', 'level': 1, 'country': 'Indonesia',
                            'keywords': ['Sumat', 'Aceh', 'Riau', 'Jambi', 'Bengkulu', 'Lampung', 'Bangka']},
                    'tile_km2': PS.get_tile_km2()},
        'Kalimantan': {'aoi': {'type': 'gaul', 'level': 1, 'country': 'Indonesia', 'keywords': ['Kalimantan']},
                       'tile_km2': PS.get_tile_km2()},
        'Bintuni': {'aoi': {'type': 'bbox', 'coords': [132.6, -2.75, 134.4, -1.85]}, 's2_max_cloud': 60},
    },
}



def save_new_region(site: Site, overwrite: bool = True) -> None:

    file_path = site_file(site.country, site.name)

    if os.path.exists(file_path) and not overwrite:
        raise FileExistsError(f'Region {site.name} in country {site.country} already saved, overwrite disabled unless set to True')
    
    if site.country in PRESETS and site.name in PRESETS[site.country]:
        raise FileExistsError(f'Region {site.name} in country {site.country} is preset, saving prohibited')
    
    Path(file_path).parent.mkdir(parents = True, exist_ok = True)
    with open(file_path, 'w', encoding = 'utf-8') as f:
        site_d = site.to_dict()
        json.dump(site_d, f, indent = 2)


def read_region(country: str, name: str) -> Site:

    file_path = site_file(country, name)

    if not os.path.exists(file_path):
        raise FileNotFoundError('Region file path does not exist')

    with open(file_path, encoding = 'utf-8') as f:
        data = json.load(f)
        return Site(**data)


def saved_sites(country = None) -> dict[tuple, Site]:

    parent = '*.json' if country is None else os.path.join(country, '*.json')
    base = c.Config.get_work_dir()
    files = list(Path(os.path.join(base, 'sites')).rglob(parent))
    sites = []

    for file in files:
        with open(file, encoding = 'utf-8') as f:
            try: 
                data = json.load(f)
                sites.append(Site(**data))

            except Exception as e:
                raise ValueError('Corrupt file')

    return {(s.country, s.name) : s for s in sites}

def all_sites() -> dict[tuple, Site]:

    presets = {}
    for country, regs in PRESETS.items():
        for name, specs in regs.items():
            presets[(country, name)] = Site(**specs, country = country, name = name)

    saved, s = saved_sites(), {}
    for n, site in saved.items():
        if n in presets: continue
        s[n] = site

    d = presets | s
    return dict(sorted(d.items()))

def check_bbox_validity(E: float, W: float, N: float, S: float) -> bool:

    return (-180 <= float(W) < float(E) <= 180) and (-90 <= float(S) < float(N) <= 90)

def bbox_area(E: float, W: float, N: float, S: float) -> float:

    return ((E - W) * 111.32 * math.cos(math.radians((N + S) / 2))) * ((N - S) * 110.57)


def site_from_bbox(E: float, W: float, N: float, S: float, country: str, name: str) -> Site:
    """ The app interface must provide the name and the country name associated with the site,
    together with the coordinates from the user specifications."""

    E, W, N, S = float(E), float(W), float(N), float(S)

    if not check_bbox_validity(E, W, N, S):
        raise ValueError(f'Invalid coordinates (E={E}, W={W}, N={N}, S={S}), should have -180 <= W < E <= 180 and -90 <= S < N <= 90')

    W, S, E, N = round(W, 6), round(S, 6), round(E, 6), round(N, 6)
    aoi = {'type' : 'bbox',
           'coords' : [W, S, E, N]}

    approx_area = bbox_area(E, W, N, S)
    proxy_tile_km2 = PS.get_tile_km2()
    max_site_km2 = PS.get_max_site_km2()
    tile_km2 = proxy_tile_km2 if max_site_km2 < approx_area else None 

    return Site(name = name,
                country = country,
                aoi = aoi,
                tile_km2 = tile_km2) 



        


     


    



