"""Read our NOMAD data from Python: a small helper for notebooks and scripts.

    import sys; sys.path.insert(0, "tools")          # from the repository root
    from nomad_data import whoami, find, search, parameters, with_parameters, entry, nexus, items, UPLOADS

Needs numpy, h5py (and pandas, matplotlib for the examples in docs/USING_NOMAD_DATA.md).
The token comes from NOMAD_TOKEN in the environment or in the repository's .env file; it is never
printed. Outside the repository, copy this file next to your notebook and set NOMAD_TOKEN.
"""
import fnmatch
import http.client
import io
import json
import os
import re
import time
import urllib.request
from pathlib import Path

import h5py

API = os.environ.get("NOMAD_URL", "https://nomad-lab.eu/prod/v1/api/v1").rstrip("/")
UPLOADS = {"P3HT": "SCae7mfrS02QjOTpa7FbWQ", "SILICA": "ulsP0I3gQvutNuHFzPZasA", "CDSE": "1xHgeAkORv2n8KqLaOWyVg",
           "AUPEP": "16CgxmDVSsCFqUTAlCRpAQ", "AGPLATE": "bUq2_BXsRY2KCip9n2EbDA", "AUPHASE": "s_ekv-DCRn-54qNc0-ebVg",
           "AUTIME": "0TJxcoV7TtOC-1FCmGfAlw", "MEMDIFF": "OnL75FP4TB-zruUsOF9zXg"}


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

    Field names are those of the schema (e.g. "total_volume"; parameters: see parameters()); repeated parts are numbered
    ("samples.0.lab_id", "components.1.name"). A blank field is absent: read it with .get()."""
    return _query({"upload_id": upload_id, "entry_type": entry_type}, owner)


_OPS = {"=": lambda a, b: a == b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
        "<": lambda a, b: a < b, "<=": lambda a, b: a <= b}


def parameters(fields, prefix="parameters"):
    """The parameters of a search result as {name: (value or text, unit)}; prefix "properties" for substances."""
    return {n: (v if v is not None else t, u) for n, v, t, u in zip(
        items(fields, prefix, "name"), _column(fields, prefix, "value"),
        _column(fields, prefix, "text_value"), _column(fields, prefix, "unit"))}


def with_parameters(fields):
    """The fields of a result plus one entry per parameter, keyed by its name (value, or text for text
    parameters), ready for a table: pd.DataFrame(with_parameters(s) for s in find(upload, "PRGSample"))."""
    return {**fields, **{n: v for n, (v, u) in parameters(fields).items()}}


def _column(fields, prefix, key):
    n = len(items(fields, prefix, "name"))
    return [fields.get(f"{prefix}.{i}.{key}") for i in range(n)]


def _quantity_of(pattern):
    """The quantity part of a parameter name or pattern: 'molar concentration of peptide-*' -> 'molar concentration'."""
    head = re.split(r"[*?\[]", pattern)[0]
    return head.rsplit(" of ", 1)[0].strip() if " of " in head else head.split(" (")[0].strip()


def _matches(have, cond):
    """cond: a text or number (equal), or (op, number) or (op, number, unit) with op in = > >= < <=."""
    value, unit = have
    if not isinstance(cond, tuple):
        return value == cond
    op, target, *target_unit = cond
    if value is None or isinstance(value, str):
        return False
    if target_unit and target_unit[0] != (unit or ""):
        import pint  # only needed when the query unit differs from the entry's unit
        target = pint.UnitRegistry().Quantity(target, target_unit[0]).to(unit or "").magnitude
    return _OPS[op](value, target)


def search(entry_type=None, uploads=None, owner="shared", params=None, **where):
    """Entries from every project at once, each as a dict {field: value} (as from find).

    Searches your own uploads and all uploads shared with you or your NOMAD groups (published or
    not), which can include other groups' uploads; uploads=[...] limits it to some upload IDs.
    Conditions are exact field values; entry_type may be one type or a list:
        search(kind="stock")                                 # stock solutions of all projects
        search(entry_type="PRGSample", kind="final")        # final samples of every project
        search(kind="stock", uploads=UPLOADS.values())       # only the uploads named in UPLOADS
    Use this rather than NOMAD's field keys, which differ between uploads (each upload carries its
    own copy of the schema). Fields of repeated parts carry their position, as in find, with "__"
    for the dots: search(components__0__name="PRG_SUB_RRa-P3HT_RiekeMetals-4007").

    params matches parameters by name and value together (names from schema/parameters.yaml):
        search(params={"pH": (">", 7)})                                        # pH above 7
        search(params={"molar concentration of HAuCl4": (">=", 50, "umol/L")}) # converted to the entry's unit
        search(params={"treatment (sonication)": "yes", "replicate number": 1})  # equal to a text or number
        search(params={"molar concentration of Z2*": (">", 50, "umol/L")})  # Z2 and its variants (* ? [] patterns)
    A chemical may be named by any synonym in schema/substances.yaml ("AgNO3" finds "silver nitrate"),
    when the repository and PyYAML are at hand.
    NOMAD's search keeps a parameter's name and value apart, so NOMAD returns every entry that has
    these names and the pairs are checked here."""
    params = {_standard_name(n): c for n, c in (params or {}).items()}
    conditions = []
    for name in params:   # narrow on the server; names and values are paired below
        conditions.append({"search_quantities": {"str_value.keyword": _quantity_of(name) if _WILD.search(name) else name}})
    if uploads:
        conditions.append({"upload_id:any": list(uploads)})
    if entry_type:
        conditions.append({"entry_type:any": [entry_type] if isinstance(entry_type, str) else list(entry_type)})
    for field, value in where.items():
        kind = {bool: "bool_value", int: "int_value", float: "float_value"}.get(type(value), "str_value.keyword")
        conditions.append({"search_quantities": {"path_archive": "data." + field.replace("__", "."), kind: value}})
    if not where and not entry_type and not params:
        raise ValueError("give entry_type, params or at least one field condition")
    found = _query({"and": conditions}, owner)
    if params:
        found = [f for f in found if all(_any_match(parameters(f), n, c) for n, c in params.items())]
    return found


_WILD = re.compile(r"[*?\[]")


def _standard_name(name):
    """A parameter name with its chemical subject replaced by the registered label, if the registry is at hand."""
    m = re.fullmatch(r"(.+? of )(.+?)( stock)?( \(.*\))?", name)
    labels = _chemical_labels()
    if not m or not labels or _WILD.search(m.group(2)):
        return name
    label = labels.get(re.sub(r"[^a-z0-9]", "", m.group(2).lower()))
    return m.group(1) + label + (m.group(3) or "") + (m.group(4) or "") if label else name


_LABELS = None


def _chemical_labels():
    """{normalized name or synonym: label} from schema/substances.yaml ({} without the repository or PyYAML)."""
    global _LABELS
    if _LABELS is None:
        _LABELS = {}
        f = Path(__file__).resolve().parents[1] / "schema/substances.yaml"
        try:
            import yaml
            reg = yaml.safe_load(f.read_text()) or {}
        except (ImportError, OSError):
            return _LABELS
        for label, e in reg.items():
            for n in [label, e.get("name"), *(e.get("synonyms") or [])]:
                if n:
                    _LABELS.setdefault(re.sub(r"[^a-z0-9]", "", str(n).lower()), label)
    return _LABELS


def _any_match(have, name, cond):
    if not _WILD.search(name):
        return name in have and _matches(have[name], cond)
    return any(fnmatch.fnmatchcase(n, name) and _matches(v, cond) for n, v in have.items())


def _query(query, owner):
    out, after = [], None
    while True:
        page = {"page_size": 500, **({"page_after_value": after} if after else {})}
        d = call("/entries/query", {"owner": owner, "pagination": page, "query": query})
        for e in d["data"]:
            f = {"entry_id": e["entry_id"], "upload_id": e["upload_id"], "entry_type": e.get("entry_type")}
            for q in e.get("search_quantities", []):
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
