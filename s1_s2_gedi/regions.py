""" Sites of interest within a country. """
import dataclasses
from dataclasses import dataclass
from . import config as c
import re
from .settings import PersonalSettings as PS

@dataclass
class Site:
    aoi: dict
    name: str
    country: str
    tile_km2: float | None = None
    s2_max_cloud: float | None = None
    parent: str | None = None
    parent_aoi: dict | None = None

    def get_cloud_limit(self) -> float:
        if self.s2_max_cloud is not None:
            return self.s2_max_cloud
        else:
            return PS.get_s2_max_cloud()
        # return c.Config.get_s2_max_cloud() if self.s2_max_cloud is None else self.s2_max_cloud

    def __post_init__(self):
        self.country = self.country.strip()
        self.name = self.name.strip()
        if self.s2_max_cloud is not None and not (0 <= self.s2_max_cloud <= 100):
            raise ValueError('S2_MAX_CLOUD must be between 0 and 100')

        if self.parent is not None and (not re.fullmatch(rf'{re.escape(self.parent)}\d+', self.name) or not re.fullmatch(r'[A-Za-z](?:[A-Za-z0-9]*[A-Za-z])?', self.parent)):
            raise ValueError(f'Invalid region name {self.name}, piece names must end with digits and parent name must start and end with alphabetical characters')
        if self.parent is None and not re.fullmatch(r'[A-Za-z](?:[A-Za-z0-9]*[A-Za-z])?', self.name):
            raise ValueError(f'Invalid region name {self.name}, full region names must start and end with alphabetical characters')
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9]*', self.country):
            raise ValueError('Invalid country name')
        if len(self.country) + len(self.name) > 75:
            raise ValueError('Earth Engine rejects names this long; maximum 75 characters allowed')
        if self.tile_km2 is not None and self.tile_km2 <= 0: raise ValueError('Tile_km2 should be positive')
        if not isinstance(self.aoi, dict):
            raise ValueError('AOI must be of dictionary type')
        if 'type' not in self.aoi or self.aoi['type'] not in ['asset', 'bbox', 'polygon', 'gaul', 'piece']:
            raise ValueError('Invalid AOI type')
        if 'type' not in self.aoi or (self.aoi['type'] == 'piece' and (not self.parent or not self.parent_aoi)):
            raise ValueError('Invalid AOI type, type either does not exist or parent aoi does not exist')
        if self.parent_aoi and (not isinstance(self.parent_aoi, dict) or self.parent_aoi['type'] == 'piece'):
            raise ValueError('Invalid parent AOI type or key')

    def to_dict(self):
        return dataclasses.asdict(self)

