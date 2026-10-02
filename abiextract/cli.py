'''Command line interface for ABI selector extraction.'''

import argparse
import json
import sys
from pathlib import Path

from .core import event_rows, function_rows, load_abi

def build_parser():
    parser = argparse.ArgumentParser(prog='abiextract', description='Extract function selectors and event topics from an ABI JSON file.')
    parser.add_argument('abi_file', type=Path)
    parser.add_argument('--selectors', action='store_true', help='include function selectors')
    parser.add_argument('--events', action='store_true', help='include event topics')
    parser.add_argument('--json', action='store_true', help='emit JSON instead of text')
    return parser

def _text(functions, events):
    lines = []
    if functions:
        lines.append('Functions:')
        lines.extend(f"  {row['signature']}  {row['selector']}" for row in functions)
    if events:
        lines.append('Events:')
        lines.extend(f"  {row['signature']}  {row['topic']}" for row in events)
    return '\n'.join(lines)

def main(argv=None):
    args = build_parser().parse_args(argv)
    want_selectors = args.selectors or not (args.selectors or args.events)
    try:
        abi = load_abi(args.abi_file)
        functions = function_rows(abi) if want_selectors else []
        events = event_rows(abi) if args.events else []
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f'abiextract: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({'functions': functions, 'events': events}, indent=2))
    else:
        text = _text(functions, events)
        if text:
            print(text)
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
