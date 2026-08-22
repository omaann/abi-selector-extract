'''ABI parsing and signature canonicalization.'''

import json
from pathlib import Path

from .keccak import keccak256

def load_abi(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if isinstance(data, dict):
        data = data.get('abi')
    if not isinstance(data, list):
        raise ValueError("ABI must be a JSON array or an object with an 'abi' array")
    return data

def canonical_type(param):
    if not isinstance(param, dict):
        raise ValueError('ABI input must be an object')
    t = param.get('type')
    if not isinstance(t, str) or not t:
        raise ValueError('ABI input is missing a type')
    if t == 'uint':
        return 'uint256'
    if t == 'int':
        return 'int256'
    if t == 'tuple' or t.startswith('tuple['):
        suffix = t[5:] if t.startswith('tuple[') else ''
        comps = param.get('components', [])
        if not isinstance(comps, list):
            raise ValueError('tuple components must be an array')
        return '(' + ','.join(canonical_type(c) for c in comps) + ')' + suffix
    return t

def signature(entry):
    name = entry.get('name')
    if not isinstance(name, str) or not name:
        raise ValueError('entry is missing a name')
    inputs = entry.get('inputs', [])
    if not isinstance(inputs, list):
        raise ValueError(f'{name} inputs must be an array')
    return f"{name}({','.join(canonical_type(i) for i in inputs)})"

def function_rows(abi):
    rows = []
    for entry in abi:
        if not isinstance(entry, dict) or entry.get('type') != 'function':
            continue
        sig = signature(entry)
        rows.append({'name': entry['name'], 'signature': sig, 'selector': '0x' + keccak256(sig.encode()).hex()[:8]})
    return rows

def event_rows(abi):
    rows = []
    for entry in abi:
        if not isinstance(entry, dict) or entry.get('type') != 'event':
            continue
        sig = signature(entry)
        rows.append({'name': entry['name'], 'signature': sig, 'topic': '0x' + keccak256(sig.encode()).hex()})
    return rows
