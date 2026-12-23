import json
import unittest
from pathlib import Path

from rdflib import Graph
from rdflib.compare import isomorphic


class OutputTests(unittest.TestCase):
    def test_saved_results(self):
        expected = Path("expected")
        actual = Path("actual")
        self.assertTrue((expected / "summary.json").is_file())
        for path in expected.glob("*.json"):
            with self.subTest(file=path.name):
                self.assertEqual(json.loads(path.read_bytes()),
                                 json.loads((actual / path.name).read_bytes()))
        self.assertTrue(isomorphic(Graph().parse(expected / "mapped.ttl"),
                                   Graph().parse(actual / "mapped.ttl")))
