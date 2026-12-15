# SPDX-FileContributor: Christophe Prud'homme <christophe.prudhomme@cemosis.fr>
# SPDX-FileCopyrightText: 2025-2026 University of Strasbourg
# SPDX-License-Identifier: GPL-3.0-only

"""Construct Laplacian operators from the installed extension."""

from __future__ import annotations

import feelpp.core as fppc

from . import load_specs as loadSpecs
from ._laplacian import Laplacian2DP1, Laplacian2DP2

__all__ = ["Laplacian2DP1", "Laplacian2DP2", "get", "loadSpecs"]

_OPERATORS = {(2, 1): Laplacian2DP1, (2, 2): Laplacian2DP2}


def get(
    dim: int = 2, order: int = 1, worldComm: fppc.WorldComm | None = None
) -> Laplacian2DP1 | Laplacian2DP2:
    """Create an unconfigured operator after initializing the Feel++ environment.

    Parameters
    ----------
    dim
        Spatial dimension. The extension provides two-dimensional operators.
    order
        Polynomial order, either 1 or 2.
    worldComm
        Compatibility argument. Both bound constructors use the active Feel++
        environment. Passing a communicator does not switch the solver to it.

    Returns
    -------
    Laplacian2DP1 or Laplacian2DP2
        A new operator. Call `setSpecs(loadSpecs(path))` before `run()`.

    Raises
    ------
    RuntimeError
        If the requested dimension and order are unavailable.
    """
    operator = _OPERATORS.get((dim, order))
    if operator is None:
        message = f"Laplacian({dim},{order}) is not available"
        raise RuntimeError(message)
    del worldComm  # Kept for callers of the original factory signature.
    return operator()
