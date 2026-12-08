"""Read our NOMAD data from Python: a small helper for notebooks and scripts.

    import sys; sys.path.insert(0, "tools")          # from the repository root
    from nomad_data import whoami, find, entry, nexus, items, UPLOADS

Needs numpy, h5py (and pandas, matplotlib for the examples in docs/USING_NOMAD_DATA.md).
The token comes from NOMAD_TOKEN in the environment or in the repository's .env file; it is never
printed. Outside the repository, copy this file next to your notebook and set NOMAD_TOKEN.
"""
import http.client
import io
import json
import os
import time
import urllib.request
from pathlib import Path

import h5py

API = os.environ.get("NOMAD_URL", "https://nomad-lab.eu/prod/v1/api/v1").rstrip("/")
UPLOADS = {"P3HT": "SCae7mfrS02QjOTpa7FbWQ", "SILICA": "ulsP0I3gQvutNuHFzPZasA", "CDSE": "1xHgeAkORv2n8KqLaOWyVg"}


def _token():
    if "NOMAD_TOKEN" not in os.environ:
        for d in [Path.cwd(), *Path.cwd().parents, Path(__file__).resolve().parents[1]]:
            env = d / ".env"
            if env.is_file():
                for line in env.read_text().splitlines():
                    if line.strip().startswith("NOMAD_TOKEN="):
                        os.environ["NOMAD_TOKEN"] = line.split("=", 1)[1].strip().strip("'\"")
                break
    if not os.environ.get("NOMAD_TOKEN"):
        raise SystemExit("No NOMAD_TOKEN: put it in .env (see .env.example) or set it in the environment.")
    return os.environ["NOMAD_TOKEN"]


def fetch(url, body=None):
    """GET a URL, or POST a JSON body; retries, because the server sometimes drops connections."""
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {_token()}",
                                          "Content-Type": "application/json", "Accept": "application/json"})
    for attempt in range(4):
        try:
            return urllib.request.urlopen(req, timeout=300).read()
        except (OSError, http.client.HTTPException):
            if attempt == 3:
                raise
            time.sleep(10 * (attempt + 1))


def call(path, body=None):
    """Call an API endpoint, e.g. call("/entries/query", {...}); returns the JSON answer."""
    return json.loads(fetch(API + path, body))


def whoami():
    """Name of the account the token belongs to: a quick check that everything is set up."""
    return call("/users/me")["name"]


def find(upload_id, entry_type, owner="visible"):
    """All entries of one type in an upload, each as a dict {field: value}.

    Field names are those of the schema (e.g. "press_temperature"); repeated parts are numbered
    ("samples.0.lab_id", "components.1.name"). A blank field is absent: read it with .get()."""
    out, after = [], None
    while True:
        page = {"page_size": 500, **({"page_after_value": after} if after else {})}
        d = call("/entries/query", {"owner": owner, "pagination": page,
                                    "query": {"upload_id": upload_id, "entry_type": entry_type}})
        for e in d["data"]:
            f = {"entry_id": e["entry_id"], "upload_id": e["upload_id"]}
            for q in e["search_quantities"]:
                for k, v in q.items():
                    if k.endswith("_value"):
                        f[q["path_archive"].removeprefix("data.")] = v
            out.append(f)
        after = d["pagination"].get("next_page_after_value")
        if not after:
            return out


def items(fields, prefix, key):
    """Values of a repeated part, in order: items(sample, "components", "name") -> [names]."""
    found = {}
    for k, v in fields.items():
        parts = k.split(".")
        if len(parts) == 3 and parts[0] == prefix and parts[2] == key and parts[1].isdigit():
            found[int(parts[1])] = v
    return [found[i] for i in sorted(found)]


def entry(entry_id):
    """The full data section of one entry (everything shown on its page, including figures)."""
    return call(f"/entries/{entry_id}/archive/query", {"required": {"data": "*"}})["data"]["archive"]["data"]


def nexus(upload_id, path):
    """Open a NeXus (HDF5) file of an upload, e.g. a measurement's nexus_file, with h5py."""
    return h5py.File(io.BytesIO(fetch(f"{API}/uploads/{upload_id}/raw/{path}")), "r")
