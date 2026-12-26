"""Adaptadores de fuentes de cursos y centros de formación."""

from .base import SourceAdapter
from .ccaa import CcaaAdapter
from .fundae import FundaeAdapter
from .json_feed import JsonFeedAdapter
from .local_seed import LocalSeedAdapter
from .sepe_sede import SepoSedeAdapter

ADAPTADORES = {
    "semilla": LocalSeedAdapter,
    "json_feed": JsonFeedAdapter,
    "sepe_sede": SepoSedeAdapter,
    "fundae": FundaeAdapter,
    "ccaa": CcaaAdapter,
}

__all__ = ["SourceAdapter", "ADAPTADORES", "LocalSeedAdapter",
           "JsonFeedAdapter", "SepoSedeAdapter", "FundaeAdapter", "CcaaAdapter"]
