"""Offline tests, runnable without Home Assistant dependencies."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock

spec = importlib.util.spec_from_file_location('auth_v2', Path(__file__).resolve().parents[1] / 'custom_components/perfectdraft/auth_v2.py')
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

class AuthTests(unittest.TestCase):
    def setUp(self):
        self.data = dict(accessToken='fake-access', idToken='fake-id', refreshToken='fake-refresh', expiresIn=3600, tokenType='Bearer')
    def test_valid(self):
        tokens = module.AuthTokens.from_response(self.data)
        self.assertEqual(tokens.expires_in, 3600)
        client = Mock()
        tokens.apply(client)
        client.set_tokens.assert_called_once_with(access_token='fake-access', id_token='fake-id', refresh_token='fake-refresh')
        self.assertNotIn('fake-', repr(tokens))
    def test_missing(self):
        for key in self.data:
            with self.subTest(key=key), self.assertRaises(ValueError):
                module.AuthTokens.from_response({k:v for k,v in self.data.items() if k != key})
    def test_invalid(self):
        for key, value in [('expiresIn', True), ('expiresIn', 0), ('accessToken', ''), ('tokenType', 'Basic')]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                module.AuthTokens.from_response(dict(self.data, **{key:value}))
        with self.assertRaises(ValueError):
            module.AuthTokens.from_response([])

if __name__ == '__main__':
    unittest.main()
