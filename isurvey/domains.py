"""Registrable-domain helpers (Public Suffix List via tldextract).

tldextract ships a bundled snapshot of the Public Suffix List, so this works
offline. It is not allowed to fetch a fresh list at run time, so results are
reproducible for a given tldextract version.
"""
from functools import lru_cache
from urllib.parse import urlsplit

import tldextract

_extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)


@lru_cache(maxsize=100_000)
def registrable(host: str) -> str:
    """Return the registrable domain (eTLD+1) for a host, or the host itself."""
    host = (host or "").strip().lower().lstrip(".")
    if not host:
        return ""
    r = _extract(host)
    if r.domain and r.suffix:
        return f"{r.domain}.{r.suffix}"
    return host  # IP address, localhost, or bare suffix


def host_of(url: str) -> str:
    try:
        return (urlsplit(url).hostname or "").lower()
    except ValueError:
        return ""


def site_of(url: str) -> str:
    return registrable(host_of(url))
