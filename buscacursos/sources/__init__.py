"""Adaptadores de fuentes de cursos y centros de formación."""

from .base import SourceAdapter
from .fundae import FundaeAdapter
from .json_feed import JsonFeedAdapter
from .local_seed import LocalSeedAdapter
from .sepe_sede import SepoSedeAdapter

ADAPTADORES = {
    "semilla": LocalSeedAdapter,
    "json_feed": JsonFeedAdapter,
    "sepe_sede": SepoSedeAdapter,
    "fundae": FundaeAdapter,
}

__all__ = ["SourceAdapter", "ADAPTADORES", "LocalSeedAdapter",
           "JsonFeedAdapter", "SepoSedeAdapter", "FundaeAdapter"]
