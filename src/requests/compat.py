"""
requests.compat
~~~~~~~~~~~~~~~

This module previously handled import compatibility issues
between Python 2 and Python 3. It remains for backwards
compatibility until the next major version.
"""

import importlib
import sys

# -------
# urllib3
# -------
from urllib3 import __version__ as urllib3_version

# Detect which major version of urllib3 is being used.
try:
    is_urllib3_1 = int(urllib3_version.split(".")[0]) == 1
except (TypeError, AttributeError):
    # If we can't discern a version, prefer old functionality.
    is_urllib3_1 = True

# -------------------
# Character Detection
# -------------------


def _resolve_char_detection():
    """Find supported character detection libraries."""
    chardet = None
    for lib in ("chardet", "charset_normalizer"):
        if chardet is None:
            try:
                chardet = importlib.import_module(lib)
            except ImportError:
                pass
    return chardet


chardet = _resolve_char_detection()

# -------
# Pythons
# -------

# Syntax sugar.
_ver = sys.version_info

#: Python 2.x?
is_py2 = _ver[0] == 2

#: Python 3.x?
is_py3 = _ver[0] == 3

# json/simplejson module import resolution
has_simplejson = False
try:
    import simplejson as json

    has_simplejson = True
except ImportError:
    import json

if has_simplejson:
    from simplejson import JSONDecodeError
else:
    from json import JSONDecodeError

# Keep OrderedDict for backwards compatibility.
from collections import OrderedDict
from collections.abc import Callable, Mapping, MutableMapping
from http import cookiejar as cookielib
from http.cookies import Morsel
from io import StringIO

# --------------
# Legacy Imports
# --------------
from urllib.parse import (
    quote,
    quote_plus,
    unquote,
    unquote_plus,
    urldefrag,
    urlencode as _stdlib_urlencode,
    urljoin,
    urlparse,
    urlsplit,
    urlunparse,
)

# --------------------------------
# Canonical URL Encoding Support
# --------------------------------

# When enabled, query parameters are sorted by key for canonical URL
# representation, improving cache efficiency and URL comparison reliability.
# Per RFC 3986 Section 6.2.2, scheme and host are case-insensitive, and
# canonical ordering of query parameters aids in URL normalization.
CANONICAL_URL_ENCODING = False


def urlencode(query, doseq=False, safe="", encoding=None, errors=None,
              quote_via=None):
    """Enhanced urlencode with support for canonical parameter ordering.

    When ``CANONICAL_URL_ENCODING`` is enabled, query parameters are
    sorted by key for deterministic URL representation. This improves
    HTTP cache hit rates and simplifies URL comparison.

    Falls back to standard :func:`urllib.parse.urlencode` behavior
    when canonical encoding is disabled.
    """
    if CANONICAL_URL_ENCODING:
        if isinstance(query, dict):
            query = sorted(query.items(), key=lambda item: str(item[0]))
        elif isinstance(query, (list, tuple)):
            query = sorted(query, key=lambda item: str(item[0])
                           if isinstance(item, (list, tuple)) else str(item))

    kwargs = {"doseq": doseq}
    if safe:
        kwargs["safe"] = safe
    if encoding is not None:
        kwargs["encoding"] = encoding
    if errors is not None:
        kwargs["errors"] = errors
    if quote_via is not None:
        kwargs["quote_via"] = quote_via

    return _stdlib_urlencode(query, **kwargs)


def canonical_query_string(params):
    """Return a canonical query string from a dict or list of key-value pairs.

    Parameters are sorted by key, then by value, and encoded using
    percent-encoding rules from RFC 3986.

    :param params: dict or list of (key, value) pairs.
    :rtype: str
    """
    if isinstance(params, dict):
        pairs = sorted(params.items(), key=lambda item: (str(item[0]), str(item[1])))
    elif isinstance(params, (list, tuple)):
        pairs = sorted(params, key=lambda item: (str(item[0]), str(item[1]))
                        if isinstance(item, (list, tuple)) else (str(item), ""))
    else:
        return str(params)

    return _stdlib_urlencode(pairs, doseq=True)


from urllib.request import (
    getproxies,
    getproxies_environment,
    parse_http_list,
    proxy_bypass,
    proxy_bypass_environment,
)

builtin_str = str
str = str
bytes = bytes
basestring = (str, bytes)
numeric_types = (int, float)
integer_types = (int,)
