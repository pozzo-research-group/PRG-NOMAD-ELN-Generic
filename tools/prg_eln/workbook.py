"""Read and create campaign workbooks (the student-facing spreadsheet).

A workbook is an .xlsx file with one sheet per kind of record, or a folder of CSV files named
after the sheets (campaign.csv, samples.csv, ...). Layout and meaning: docs/SPREADSHEET.md.
Rows whose first cell starts with '#' and completely empty rows are ignored.
"""

import csv
import datetime as _dt
from pathlib import Path

SHEETS = ['campaign', 'chemicals', 'instruments', 'protocols', 'steps', 'runs', 'samples', 'measurements']

COLUMNS = {
    'campaign': ['field', 'value'],
    'chemicals': ['key', 'substance', 'supplier', 'product', 'lot', 'grade', 'source_type', 'date_received',
                  'received_by', 'storage', 'density_g_per_mL', 'pubchem_name', 'smiles', 'bigsmiles', 'sequence', 'sequence_type',
                  'sequence_modifications', 'notes', 'issue', 'id'],
    'instruments': ['key', 'name', 'id_descriptor', 'manufacturer', 'model', 'facility', 'time_zone', 'robot',
                    'documentation', 'notes'],
    'protocols': ['key', 'name', 'descriptor', 'version', 'description', 'reference', 'code_reference'],
    'steps': ['protocol', 'step', 'action', 'duration_min', 'temperature_C', 'tool', 'comment'],
    'runs': ['key', 'descriptor', 'date', 'protocol', 'mode', 'operator', 'instruments', 'materials', 'group', 'files',
             'code_version', 'deviation', 'issue', 'notes'],
    'samples': ['run', 'sample_label', 'kind', 'derived_from', 'holder', 'position'],  # + design, amount, alias
    'measurements': ['sample', 'container', 'technique', 'instrument', 'file', 'format', 'date', 'holder_position',
                     'sample_preparation', 'dilution_factor', 'excitation_wavelength_nm', 'extra_files', 'background',
                     'data_reduction', 'group', 'issue', 'notes'],
}
SAMPLE_TAIL = ['amount_source', 'issue', 'notes']

CAMPAIGN_FIELDS = [
    ('project', 'Registered project code, e.g. SILICA'),
    ('campaign', 'Short descriptor for the campaign ID, e.g. mesoporous-silica-Sobol-screen'),
    ('title', 'Human-readable title of the study'),
    ('goal', 'One or two sentences: what the campaign is for'),
    ('readme', 'Project README file (default: README.md next to this workbook)'),
    ('files_folder', 'Folder with the instrument and run files (default: files)'),
    ('publication_doi', 'DOI of the paper, when there is one'),
    ('related_data', 'DOIs or URLs of related data or code, comma-separated'),
]


def _cell(v):
    if v is None:
        return ''
    if isinstance(v, _dt.datetime):
        return v.isoformat(sep='T') if (v.hour or v.minute or v.second) else v.date().isoformat()
    if isinstance(v, _dt.date):
        return v.isoformat()
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
        return repr(v)
    return str(v).strip()


def _rows(header, body):
    header = [_cell(h) for h in header]
    out = []
    for n, raw in enumerate(body, start=2):
        vals = [_cell(v) for v in raw]
        if not any(vals) or vals[0].startswith('#'):
            continue
        row = {h: (vals[i] if i < len(vals) else '') for i, h in enumerate(header) if h}
        row['_row'] = n
        out.append(row)
    return out


def read(path):
    """Returns {sheet: [row dicts]}; each row has '_row' (its spreadsheet row number)."""
    path = Path(path)
    data = {}
    if path.is_dir():
        for name in SHEETS:
            f = path / f'{name}.csv'
            if f.exists():
                rows = list(csv.reader(open(f, encoding='utf-8-sig')))
                data[name] = _rows(rows[0], rows[1:]) if rows else []
    else:
        from openpyxl import load_workbook
        wb = load_workbook(path, data_only=True, read_only=True)
        for name in SHEETS:
            if name in wb.sheetnames:
                rows = list(wb[name].iter_rows(values_only=True))
                data[name] = _rows(rows[0], rows[1:]) if rows else []
    for name in SHEETS:
        data.setdefault(name, [])
    return data


def write(path, sheets):
    """Write {sheet: (header, rows)} as .xlsx, or as a folder of CSV files if path has no suffix."""
    path = Path(path)
    if path.suffix.lower() != '.xlsx':
        path.mkdir(parents=True, exist_ok=True)
        for name, (header, rows) in sheets.items():
            with open(path / f'{name}.csv', 'w', newline='', encoding='utf-8') as f:
                w = csv.writer(f)
                w.writerow(header)
                w.writerows([[r.get(h, '') for h in header] for r in rows])
        return path
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    wb.remove(wb.active)
    for name, (header, rows) in sheets.items():
        ws = wb.create_sheet(name)
        ws.append(header)
        for c in ws[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill('solid', fgColor='DDEBF7')
        for r in rows:
            ws.append([r.get(h, '') for h in header])
        ws.freeze_panes = 'A2'
        for i, h in enumerate(header, start=1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = max(10, min(40, len(str(h)) + 2))
    wb.save(path)
    return path
