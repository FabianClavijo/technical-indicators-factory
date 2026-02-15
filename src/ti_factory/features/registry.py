from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml


@dataclass(frozen=True)
class IndicatorCatalog:
    payload: Dict[str, Any]

    @property
    def version(self) -> str:
        return str(self.payload.get("version", "v1"))


def load_catalog(path: str) -> IndicatorCatalog:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return IndicatorCatalog(payload=data)
