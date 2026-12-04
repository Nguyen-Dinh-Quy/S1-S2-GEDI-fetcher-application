""" Contains a Site (with basic Python data types) and Earth Engine results computed from it. """
from .regions import Site
import ee
from dataclasses import dataclass

@dataclass
class RegionInfo:
    site: Site
    aoi: ee.Geometry
    how: str
    gedi_proj: ee.Projection
    crs: str
    gx: list[float]
    tables: list[str]
    area_km2: float | None = None
    mangrove_km2: float | None = None



