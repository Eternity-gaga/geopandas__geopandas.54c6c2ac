import pandas as pd

from shapely.geometry import MultiLineString, MultiPoint, MultiPolygon
from shapely.geometry.base import BaseGeometry

_multi_type_map = {
    "Point": MultiPoint,
    "LineString": MultiLineString,
    "Polygon": MultiPolygon,
}


def collect(x, multi=False):
    """
    Collect single part geometries into their Multi* counterpart

    Parameters
    ----------
    x : an iterable or Series of Shapely geometries, a GeoSeries, or
        a single Shapely geometry
    multi : boolean, default False
        if True, force returned geometries to be Multi* even if they
        only have one component.

    """
    if isinstance(x, BaseGeometry):
        # Single geometry case
        if x.is_empty:
            return x
        geom_type = x.geom_type
        if multi or geom_type in _multi_type_map:
            multi_class = _multi_type_map.get(geom_type, lambda x: x)
            return multi_class([x])
        return x
    
    # Handle iterables (including Series)
    geoms = list(x) if not isinstance(x, (pd.Series, pd.DataFrame)) else x.values
    
    if not geoms:
        return None
    
    # Get the first non-empty geometry to determine type
    first_geom = next((g for g in geoms if not g.is_empty), None)
    if first_geom is None:
        return None
    
    geom_type = first_geom.geom_type
    multi_class = _multi_type_map.get(geom_type, lambda x: x)
    
    if multi or len(geoms) > 1 or geom_type in _multi_type_map:
        return multi_class(geoms)
    
    return geoms[0] if len(geoms) == 1 else multi_class(geoms)
