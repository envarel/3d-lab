import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO
from tools.github_security import RULE, rules_ok, run


class SecurityTests(unittest.TestCase):
    def test_rule(self):
        self.assertTrue(rules_ok(RULE))
        self.assertFalse(rules_ok(dict(RULE, enforcement='disabled')))
        self.assertFalse(rules_ok(dict(RULE, bypass_actors=[1])))
        self.assertFalse(rules_ok(dict(RULE, rules=RULE['rules'][:1])))

    def test_read_only_and_partial_access(self):
        def read(path='', method='GET', body=None):
            self.assertEqual(method,'GET')
            if not path:
                return {'pull_request_creation_policy':'all'}
            raise RuntimeError('unauthorized')
        with patch('tools.github_security.api',side_effect=read), redirect_stdout(StringIO()):
            self.assertEqual(run(),1)

    def test_refuse_public_changes(self):
        with patch('tools.github_security.api',return_value={'private':False}) as request:
            with self.assertRaises(SystemExit):
                run(True)
            request.assert_called_once_with()
