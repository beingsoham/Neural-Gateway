"""
Makes the actual HTTP calls to the real backend APIs listed in
config.API_CATALOG. This is the only file that talks to the outside
world - healing.py wraps calls to this file with retry/fallback logic.
"""

import httpx
from gateway.config import API_CATALOG

_catalog_by_name = {api["name"]: api for api in API_CATALOG}


async def call_backend(api_name: str, params: dict, timeout: float = 5.0) -> dict:
    """
    Looks up `api_name` in the catalog, builds the real URL, and calls it.
    Raises on failure - healing.py is responsible for catching and recovering.
    """
    api = _catalog_by_name.get(api_name)
    if api is None:
        raise ValueError(f"Unknown API: {api_name}")

    url = api["base_url"] + api["path_template"].format(**params)

    # Strip params already baked into the URL path (e.g. user_id) before
    # sending the rest as query params.
    path_params = set(_extract_path_params(api["path_template"]))
    query_params = {k: v for k, v in params.items() if k not in path_params}

    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.get(url, params=query_params)
        response.raise_for_status()
        return response.json()


def _extract_path_params(path_template: str) -> list[str]:
    """Pulls out {names} from a path template like '/users/{user_id}'."""
    import re
    return re.findall(r"\{(\w+)\}", path_template)
