from geopandas import read_file, clip
from shapely.geometry import box

try:
    from geopandas.tests.util import _NATURALEARTH_LOWRES
    from geopandas.tests.util import _NATURALEARTH_CITIES
except:
    # geopandas <=0.14 compat
    from geopandas.datasets import get_path

    _NATURALEARTH_LOWRES = get_path("naturalearth_lowres")
    _NATURALEARTH_CITIES = get_path("naturalearth_cities")


class Bench:
    def setup(self, *args):
        """Load data and create test bounds for clipping benchmark"""
        self.points = read_file(_NATURALEARTH_CITIES)
        world = read_file(_NATURALEARTH_LOWRES)
    
        # Create several bounding boxes of different sizes
        minx, miny, maxx, maxy = world.total_bounds
        width = maxx - minx
        height = maxy - miny
    
        # Create bounds at different scales (full world, half world, quarter world)
        self.bounds = [
            box(minx, miny, maxx, maxy),  # full world
            box(minx, miny, minx + width/2, miny + height/2),  # half world
            box(minx, miny, minx + width/4, miny + height/4),  # quarter world
        ]

    def time_clip(self):
        for bound in self.bounds:
            clip(self.points, bound)
