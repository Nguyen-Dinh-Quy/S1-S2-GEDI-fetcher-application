import os, re
from pathlib import Path
from .config import Config
from .regions import Site

def _base_path() -> str:
    return Config.get_work_dir()

def site_file(country: str, name: str) -> Path:

    base_path = _base_path()
    path = os.path.join(base_path, 'sites', country, f'{name}.json')
    return Path(path)


def window(year: int) -> tuple[str, str]:
    return f'{year}-{Config.get_window_start()}', f'{year + 1}-{Config.get_window_start()}'


def s1s2_name(site: Site, year: int) -> str:
    return f'{site.country}_{site.name}_{year}_{year + 1}_S1_S2_GEDI'


def shot_name(site: Site, year: int) -> str:
    return f'{site.country}_{site.name}_{year}_{year + 1}_GEDI_shot_number'


def s1s2_folder(site: Site) -> str:       
    return f'Biomass_{site.country}_{site.name}_S1_S2_GEDI'


def shot_dir(site: Site) -> Path:

    base_path = _base_path()
    path = os.path.join(base_path, 'data', site.country, site.name, 'shot_number')
    return Path(path)

def s1s2_dir(site: Site) -> Path:

    base_path = _base_path()
    path = os.path.join(base_path, 'data', site.country, site.name, 'S1_S2_GEDI')
    return Path(path)

def repo_dir(site: Site) -> str:
    parent = site.parent
    return f'{parent}/{site.name}' if parent else site.name

def tiling_file(site: Site) -> Path:
    base_path = _base_path()
    path = os.path.join(base_path, 'tiling', site.country, f'{site.name}.json')
    return Path(path)

def job_file(site: Site) -> Path:
    base_path = _base_path()
    path = os.path.join(base_path, 'jobs', f'{site.country}_{site.name}.json')
    return Path(path)

