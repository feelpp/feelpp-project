# SPDX-FileContributor: Christophe Prud'homme <christophe.prudhomme@cemosis.fr>
# SPDX-FileCopyrightText: 2025-2026 University of Strasbourg
# SPDX-License-Identifier: GPL-3.0-only

"""Read case data independently of the native Feel++ and MPI libraries."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_specs(jsonfile: str | Path) -> dict[str, Any]:
    """Read a Laplacian model from a UTF-8 JSON file.

    Parameters
    ----------
    jsonfile
        Absolute path or path relative to the current working directory.

    Returns
    -------
    dict
        A new model specification. Paths containing `$cfgdir` stay unexpanded
        until the solver loads the configured case.

    Raises
    ------
    OSError
        If the file cannot be read.
    json.JSONDecodeError
        If the contents are invalid JSON.
    TypeError
        If the root is not a JSON object.
    """
    with Path(jsonfile).open(encoding="utf-8") as stream:
        model = json.load(stream)
    if not isinstance(model, dict):
        message = f"Expected a JSON object in {jsonfile}"
        raise TypeError(message)
    return model
