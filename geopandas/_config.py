"""
Lightweight options machinery.

Based on https://github.com/topper-123/optioneer, but simplified (don't deal
with nested options, deprecated options, ..), just the attribute-style dict
like holding the options and giving a nice repr.
"""

import textwrap
import warnings
from collections import namedtuple

Option = namedtuple("Option", "key default_value doc validator callback")


class Options(object):
    """Provide attribute-style access to configuration dict."""

    def __init__(self, options):
        """Initialize with a dictionary of Option namedtuples."""
        object.__setattr__(self, "_options", options)
        # Set default values
        for opt in options.values():
            object.__setattr__(self, opt.key, opt.default_value)

    def __setattr__(self, key, value):
        """Set an option value with validation and callback."""
        if key in self._options:
            opt = self._options[key]
            if opt.validator is not None:
                opt.validator(value)
            if opt.callback is not None:
                opt.callback(value)
            object.__setattr__(self, key, value)
        else:
            raise AttributeError(f"No such option: {key}")

    def __getattr__(self, key):
        """Get an option value."""
        if key in self._options:
            return object.__getattribute__(self, key)
        raise AttributeError(f"No such option: {key}")

    def __dir__(self):
        """Return list of available options for tab completion."""
        return sorted(list(self._options.keys()) + list(object.__dir__(self)))

    def __repr__(self):
        """Return formatted representation of all options."""
        lines = []
        for key in sorted(self._options.keys()):
            opt = self._options[key]
            value = getattr(self, key)
            lines.append(f"{key}: {value!r}")
            if opt.doc:
                doc = textwrap.dedent(opt.doc).strip()
                lines.append(f"    {doc}")
            lines.append("")  # empty line between options
        return "\n".join(lines)


def _validate_display_precision(value):
    if value is not None:
        if not isinstance(value, int) or not (0 <= value <= 16):
            raise ValueError("Invalid value, needs to be an integer [0-16]")


display_precision = Option(
    key="display_precision",
    default_value=None,
    doc=(
        "The precision (maximum number of decimals) of the coordinates in "
        "the WKT representation in the Series/DataFrame display. "
        "By default (None), it tries to infer and use 3 decimals for projected "
        "coordinates and 5 decimals for geographic coordinates."
    ),
    validator=_validate_display_precision,
    callback=None,
)


def _warn_use_pygeos_deprecated(_value):
    warnings.warn(
        "pygeos support was removed in 1.0. "
        "geopandas.use_pygeos is a no-op and will be removed in geopandas 1.1.",
        stacklevel=3,
    )


def _validate_io_engine(value):
    if value is not None:
        if value not in ("pyogrio", "fiona"):
            raise ValueError(f"Expected 'pyogrio' or 'fiona', got '{value}'")


io_engine = Option(
    key="io_engine",
    default_value=None,
    doc=(
        "The default engine for ``read_file`` and ``to_file``. "
        "Options are 'pyogrio' and 'fiona'."
    ),
    validator=_validate_io_engine,
    callback=None,
)

# TODO: deprecate this
use_pygeos = Option(
    key="use_pygeos",
    default_value=False,
    doc=(
        "Deprecated option previously used to enable PyGEOS. "
        "It will be removed in GeoPandas 1.1."
    ),
    validator=_warn_use_pygeos_deprecated,
    callback=None,
)

options = Options(
    {
        "display_precision": display_precision,
        "use_pygeos": use_pygeos,
        "io_engine": io_engine,
    }
)
