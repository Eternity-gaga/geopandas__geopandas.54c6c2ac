from warnings import warn

import numpy

from shapely.geometry import MultiPoint

from geopandas.array import from_shapely, points_from_xy
from geopandas.geoseries import GeoSeries


def uniform(geom, size, rng=None):
    """

    Sample uniformly at random from a geometry.

    For polygons, this samples uniformly within the area of the polygon. For lines,
    this samples uniformly along the length of the linestring. For multi-part
    geometries, the weights of each part are selected according to their relevant
    attribute (area for Polygons, length for LineStrings), and then points are
    sampled from each part uniformly.

    Any other geometry type (e.g. Point, GeometryCollection) are ignored, and an
    empty MultiPoint geometry is returned.

    Parameters
    ----------
    geom : any shapely.geometry.BaseGeometry type
        the shape that describes the area in which to sample.

    size : integer
        an integer denoting how many points to sample

    Returns
    -------
    shapely.MultiPoint geometry containing the sampled points

    Examples
    --------
    >>> from shapely.geometry import box
    >>> square = box(0,0,1,1)
    >>> uniform(square, size=102) # doctest: +SKIP
    """
    generator = numpy.random.default_rng(seed=rng)

    if geom is None or geom.is_empty:
        return MultiPoint()

    if geom.geom_type in ("Polygon", "MultiPolygon"):
        return _uniform_polygon(geom, size=size, generator=generator)

    if geom.geom_type in ("LineString", "MultiLineString"):
        return _uniform_line(geom, size=size, generator=generator)

    warn(
        f"Sampling is not supported for {geom.geom_type} geometry type.",
        UserWarning,
        stacklevel=8,
    )
    return MultiPoint()


def _uniform_line(geom, size, generator):
    """
    Sample points from an input shapely linestring
    """

    fracs = generator.uniform(size=size)
    return from_shapely(geom.interpolate(fracs, normalized=True)).union_all()


def _uniform_polygon(geom, size, generator):
    """
    Sample uniformly from within a polygon using batched sampling.
    """
    if geom.geom_type == "MultiPolygon":
        # For multipolygon, sample proportionally to area
        polygons = list(geom.geoms)
        areas = numpy.array([p.area for p in polygons])
        probs = areas / areas.sum()
        counts = generator.multinomial(size, probs)
        
        points = []
        for polygon, count in zip(polygons, counts):
            if count > 0:
                points.extend(_sample_single_polygon(polygon, count, generator))
        return MultiPoint(points)
    else:
        # Single polygon case
        return MultiPoint(_sample_single_polygon(geom, size, generator))

def _sample_single_polygon(polygon, size, generator):
    """
    Helper function to sample points from a single polygon.
    """
    minx, miny, maxx, maxy = polygon.bounds
    points = []
    
    # Batch sampling for efficiency
    batch_size = min(1000, size * 2)
    remaining = size
    
    while remaining > 0:
        # Generate random points in bounding box
        x = generator.uniform(minx, maxx, size=batch_size)
        y = generator.uniform(miny, maxy, size=batch_size)
        
        # Check which points are inside the polygon
        mask = polygon.contains(MultiPoint(points_from_xy(x, y)))
        valid_points = points_from_xy(x[mask], y[mask])
        
        # Add to our collection
        points.extend(valid_points)
        remaining = size - len(points)
        
        # Adjust batch size if we're close to target
        if remaining > 0:
            batch_size = min(batch_size, remaining * 2)
    
    return points[:size]
