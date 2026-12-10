"""Structures of substances: PubChem lookups, sequence-defined molecules and structure drawings.

- `pubchem(name)`: PubChem CID, formula, molar mass and SMILES for a name, looked up once and kept in
  `pubchem_cache.yaml` (committed, so every rebuild gives the same compound; delete a line to look it up
  again). The builder writes the CID into the entry, so NOMAD fills `pure_substance` from that compound.
- `smiles_fields(smiles)`: formula, molar mass and InChI from a SMILES.
- `sequence_structure(sequence, sequence_type, n_acyl=None)`: formula, molar mass, SMILES and InChI of a
  peptide, DNA or RNA from its sequence (free termini unless an N-terminal acyl group is given).
- `bigsmiles_blocks(bigsmiles)`: the repeat units of each block of a BigSMILES string (checked);
  `bigsmiles_fields(bigsmiles)`: the repeat unit's formula and mass for a homopolymer.
- `structure_figure(smiles, title)` / `polymer_figure(bigsmiles, title)`: drawings as NOMAD figures.

Needs RDKit (`pip install rdkit`) for sequences and drawings.

Drawings are 2D on purpose: a 3D trial on central NOMAD (2026-12-10; computed conformers as entry
topology and as .cif files) did not show molecules well.
"""
import base64
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

CACHE = Path(__file__).with_name('pubchem_cache.yaml')
PUBCHEM = 'https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{}/property/MolecularFormula,MolecularWeight,SMILES/JSON'
PUBCHEM_M_DEF = 'nomad.datamodel.metainfo.basesections.PubChemPureSubstanceSection'

# N-terminal acyl groups, as the acid's acyl SMILES (attached to the N-terminal amine).
ACYL = {'acetyl': 'CC(=O)', 'myristoyl': 'CCCCCCCCCCCCCC(=O)', 'palmitoyl': 'CCCCCCCCCCCCCCCC(=O)',
        'stearoyl': 'CCCCCCCCCCCCCCCCCC(=O)'}
FLAVOR = {'peptide': 0, 'RNA': 2, 'DNA': 6}  # RDKit MolFromSequence flavours (no caps)

_cache = None


def _load():
    global _cache
    if _cache is None:
        _cache = (yaml.safe_load(CACHE.read_text()) or {}) if CACHE.exists() else {}
    return _cache


def pubchem(name):
    """{'cid', 'formula', 'molar_mass', 'smiles'} of the first PubChem compound for `name`; cached.
    Raises when PubChem knows no compound of that name."""
    cache = _load()
    if name not in cache:
        url = PUBCHEM.format(urllib.parse.quote(name, safe=''))
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                p = json.load(r)['PropertyTable']['Properties'][0]
        except urllib.error.HTTPError as e:
            raise ValueError(f'PubChem has no compound named "{name}" (HTTP {e.code})') from e
        cache[name] = {'cid': p['CID'], 'formula': p['MolecularFormula'],
                       'molar_mass': float(p['MolecularWeight']), 'smiles': p['SMILES']}
        CACHE.write_text('# PubChem lookups by name (tools/prg_eln/chemistry.py). Reviewed: each name maps to the\n'
                         '# compound meant. Delete an entry to look it up again.\n'
                         + yaml.safe_dump(dict(sorted(cache.items())), sort_keys=False, allow_unicode=True))
    return cache[name]


def _mol_fields(mol):
    from rdkit import Chem
    from rdkit.Chem import Descriptors, rdMolDescriptors
    return {'molecular_formula': rdMolDescriptors.CalcMolFormula(mol),
            'molar_mass': round(Descriptors.MolWt(mol), 2),
            'monoisotopic_mass': round(Descriptors.ExactMolWt(mol), 4),
            'smile': Chem.MolToSmiles(mol), 'inchi': Chem.MolToInchi(mol), 'inchi_key': Chem.MolToInchiKey(mol)}


def smiles_fields(smiles):
    """`pure_substance` fields (formula, molar mass, InChI) computed from a SMILES; '*' marks a repeat unit's ends."""
    from rdkit import Chem
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f'cannot read SMILES "{smiles}"')
    f = _mol_fields(mol)
    f['smile'] = smiles
    if '*' in smiles:  # a repeat unit: no InChI, formula without the chain ends
        f['molecular_formula'] = f['molecular_formula'].replace('*2', '').replace('*', '')
        for k in ('inchi', 'inchi_key', 'monoisotopic_mass'):
            f.pop(k)
    return f


def sequence_structure(sequence, sequence_type, n_acyl=None):
    """`pure_substance` fields of a peptide, DNA or RNA computed from its sequence: free termini, neutral,
    no counter-ions; `n_acyl` (a key of ACYL) adds an N-terminal acyl group to a peptide."""
    from rdkit import Chem
    if sequence_type not in FLAVOR:
        raise ValueError(f'no structure from a {sequence_type} sequence; give its SMILES instead')
    mol = Chem.MolFromSequence(sequence, flavor=FLAVOR[sequence_type])
    if mol is None or mol.GetNumAtoms() == 0:
        raise ValueError(f'cannot read {sequence_type} sequence "{sequence}"')
    if n_acyl:
        if sequence_type != 'peptide':
            raise ValueError('an N-terminal acyl group needs a peptide')
        n = mol.GetAtomWithIdx(0)
        assert n.GetSymbol() == 'N' and n.GetTotalNumHs() == 2, 'first atom is not the N-terminal amine'
        mol = Chem.MolFromSmiles(ACYL[n_acyl] + Chem.MolToSmiles(mol, rootedAtAtom=0))
    return _mol_fields(mol)


DESCRIPTOR = re.compile(r'\[(?:[$<>]\d*)?\]')  # BigSMILES bonding/terminal descriptors: [], [$], [<], [>1]


def bigsmiles_blocks(bigsmiles):
    """Repeat units of each stochastic object {...} of a BigSMILES string, as SMILES with '*' for the
    bonding descriptors: [[unit, ...], ...]. Raises on a malformed string or an unreadable unit."""
    from rdkit import Chem
    if bigsmiles.count('{') != bigsmiles.count('}') or not bigsmiles.count('{'):
        raise ValueError(f'BigSMILES "{bigsmiles}": needs one {{...}} per block')
    blocks = []
    for body in re.findall(r'\{([^{}]*)\}', bigsmiles):
        lt, rt = DESCRIPTOR.match(body), re.search(DESCRIPTOR.pattern + '$', body)
        if not (lt and rt and lt.end() < rt.start()):
            raise ValueError(f'BigSMILES block "{{{body}}}": needs a terminal descriptor at each end, e.g. {{[]...[]}}')
        units = body[lt.end():rt.start()].split(';')[0].split(',')
        smiles = []
        for u in units:
            s = DESCRIPTOR.sub('*', u)
            if s.count('*') < 2 or Chem.MolFromSmiles(s) is None:
                raise ValueError(f'BigSMILES repeat unit "{u}": not a readable unit with two bonding descriptors')
            smiles.append(s)
        blocks.append(smiles)
    return blocks


def bigsmiles_fields(bigsmiles):
    """`pure_substance` fields of a homopolymer's repeat unit (one block, one unit); {} otherwise."""
    blocks = bigsmiles_blocks(bigsmiles)
    if len(blocks) != 1 or len(blocks[0]) != 1:
        return {}
    f = smiles_fields(blocks[0][0])
    return {k: f[k] for k in ('molecular_formula', 'molar_mass')}


def polymer_figure(bigsmiles, title):
    """A NOMAD figure with the repeat units of each block of a BigSMILES string, labelled by block."""
    from rdkit import Chem
    from rdkit.Chem import Draw
    blocks = bigsmiles_blocks(bigsmiles)
    mols, legends = [], []
    for i, units in enumerate(blocks, 1):
        for j, s in enumerate(units, 1):
            mols.append(Chem.MolFromSmiles(s))
            legends.append(('repeat unit' if len(blocks) == 1 else f'block {i}')
                           + (f', alternative {j}' if len(units) > 1 else ''))
    img = Draw.MolsToGridImage(mols, molsPerRow=min(len(mols), 3), subImgSize=(900, 720), legends=legends,
                               drawOptions=_draw_options())
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    uri = 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()
    return _image_figure(uri, title)


def structure_png(smiles, size=(1500, 1050)):
    """PNG data URI of a 2D drawing of `smiles` (repeat units may use '*' for the chain ends)."""
    from rdkit import Chem
    from rdkit.Chem.Draw import rdMolDraw2D
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f'cannot read SMILES "{smiles}"')
    d = rdMolDraw2D.MolDraw2DCairo(*size)
    _draw_options(d.drawOptions())
    rdMolDraw2D.PrepareAndDrawMolecule(d, mol)
    d.FinishDrawing()
    return 'data:image/png;base64,' + base64.b64encode(d.GetDrawingText()).decode()


def _draw_options(o=None):
    """Line widths and fonts that stay legible when NOMAD shrinks the high-resolution drawing."""
    if o is None:
        from rdkit.Chem.Draw import rdMolDraw2D
        o = rdMolDraw2D.MolDrawOptions()
    o.clearBackground = True
    o.bondLineWidth = 6
    o.minFontSize = 36
    o.legendFontSize = 40
    return o


def structure_figure(smiles, title):
    """A NOMAD figure (PlotSection entry) showing the drawn structure."""
    return _image_figure(structure_png(smiles), title)


def _image_figure(uri, title):
    return {'label': 'Structure', 'index': 0, 'open': True, 'figure': {
        'data': [{'type': 'image', 'source': uri}],
        # image rows run downward: pin the y axis (NOMAD otherwise flips the drawing) and keep pixels square
        'layout': {'title': {'text': title}, 'xaxis': {'visible': False, 'constrain': 'domain'},
                   'yaxis': {'visible': False, 'autorange': 'reversed', 'scaleanchor': 'x', 'constrain': 'domain'},
                   'margin': {'l': 10, 'r': 10, 't': 40, 'b': 10}}}}
