import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from abiextract.cli import main
from abiextract.core import canonical_type, event_rows, function_rows, load_abi
from abiextract.keccak import keccak256

ABI = [
    {
        'type': 'function',
        'name': 'transfer',
        'inputs': [
            {'name': 'to', 'type': 'address'},
            {'name': 'amount', 'type': 'uint256'},
        ],
        'outputs': [{'name': '', 'type': 'bool'}],
    },
    {
        'type': 'event',
        'name': 'Transfer',
        'inputs': [
            {'name': 'from', 'type': 'address', 'indexed': True},
            {'name': 'to', 'type': 'address', 'indexed': True},
            {'name': 'value', 'type': 'uint256', 'indexed': False},
        ],
    },
]

class KeccakTest(unittest.TestCase):
    def test_empty_digest(self):
        self.assertEqual(
            keccak256(b'').hex(),
            'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470',
        )

class CoreTest(unittest.TestCase):
    def test_selector(self):
        self.assertEqual(function_rows(ABI)[0]['selector'], '0xa9059cbb')

    def test_event_topic(self):
        self.assertEqual(
            event_rows(ABI)[0]['topic'],
            '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
        )

    def test_tuple_array(self):
        param = {'type': 'tuple[]', 'components': [{'type': 'uint'}, {'type': 'address'}]}
        self.assertEqual(canonical_type(param), '(uint256,address)[]')

    def test_load_object(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.json'
            path.write_text(json.dumps({'abi': ABI}), encoding='utf-8')
            self.assertEqual(load_abi(path), ABI)

class CliTest(unittest.TestCase):
    def test_selectors_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.json'
            path.write_text(json.dumps(ABI), encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(path), '--selectors'])
            self.assertEqual(code, 0)
            self.assertIn('transfer(address,uint256)', out.getvalue())
            self.assertIn('0xa9059cbb', out.getvalue())

    def test_events_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.json'
            path.write_text(json.dumps(ABI), encoding='utf-8')
            out = io.StringIO()
            with redirect_stdout(out):
                code = main([str(path), '--events', '--json'])
            self.assertEqual(code, 0)
            payload = json.loads(out.getvalue())
            self.assertEqual(payload['functions'], [])
            self.assertEqual(payload['events'][0]['topic'][:10], '0xddf252ad')

    def test_missing_file(self):
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = main(['does-not-exist.json'])
        self.assertEqual(code, 2)
        self.assertIn('abiextract:', err.getvalue())
