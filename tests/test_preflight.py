import unittest
from tools.preflight import digest, POINTER, SENSITIVE, ASSIGN


class PreflightTests(unittest.TestCase):
    def test_pointer(self):
        self.assertEqual(digest(POINTER+b'oid sha256:'+b'e'*64+b'\nsize 10\n'),'e'*64)
        with self.assertRaises(ValueError):
            digest(POINTER+b'oid sha256:bad\nsize 10\n')

    def test_credential_patterns(self):
        self.assertTrue(SENSITIVE.search(b'ghp_'+b'A'*36))
        self.assertTrue(ASSIGN.search(b'client_'+b'secret='+bytes([34])+b'123456789'+bytes([34])))
        self.assertFalse(SENSITIVE.search(b'https://github.com/envarel/3d-lab'))
