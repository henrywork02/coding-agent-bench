"""Public regression tests against a live HTTP endpoint."""
import json
import os
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

BASE_URL = os.environ.get("BENCH_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
FILTER = "status=shipped&start=2026-11-10&end=2026-11-14"


class OrdersAPI(unittest.TestCase):
    def read(self, route):
        with urlopen(BASE_URL + route, timeout=5) as response:
            return json.load(response)

    def test_health(self):
        self.assertEqual(self.read("/healthz"), {"status": "ok"})

    def test_unfiltered(self):
        result = self.read("/api/orders")
        self.assertEqual((result["total"], len(result["items"])), (11, 3))

    def test_filtered_pages_are_stable_and_inclusive(self):
        expected = [["O-010", "O-009", "O-006"], ["O-008", "O-005", "O-002"], ["O-003"]]
        for page, ids in enumerate(expected, 1):
            with self.subTest(page=page):
                result = self.read(f"/api/orders?{FILTER}&page={page}")
                self.assertEqual((result["total"], result["page"], result["page_size"]), (7, page, 3))
                self.assertEqual([row["order_id"] for row in result["items"]], ids)

    def test_custom_page_size(self):
        result = self.read(f"/api/orders?{FILTER}&page=2&page_size=4")
        self.assertEqual([row["order_id"] for row in result["items"]], ["O-005", "O-002", "O-003"])

    def test_empty(self):
        result = self.read("/api/orders?status=cancelled&end=2026-11-11")
        self.assertEqual((result["total"], result["items"]), (0, []))

    def test_inverted_date_range(self):
        with self.assertRaises(HTTPError) as failure:
            self.read("/api/orders?start=2026-11-15&end=2026-11-10")
        self.assertEqual(failure.exception.code, 422)
        failure.exception.close()
