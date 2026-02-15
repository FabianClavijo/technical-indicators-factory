from __future__ import annotations

import pandas as pd

from ti_factory.io.lineage import hash_schema


def test_hash_schema_stable() -> None:
    df = pd.DataFrame({"a": [1, 2], "b": [1.0, 2.0]})
    h1 = hash_schema(df)
    h2 = hash_schema(df.copy())
    assert h1 == h2
