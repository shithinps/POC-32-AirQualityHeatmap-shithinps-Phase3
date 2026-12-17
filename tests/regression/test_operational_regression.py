import unittest
from fastapi.testclient import TestClient
import main


class TestOperationalRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(main.app)

    def test_operational_endpoints_intact(self):
        h = self.client.get("/api/health")
        self.assertEqual(h.status_code, 200)
        self.assertEqual(h.json()["status"], "ok")

        s = self.client.get("/api/stats")
        self.assertEqual(s.status_code, 200)
        self.assertIn("total_stations", s.json())
        self.assertGreater(s.json()["total_stations"], 0)

        st = self.client.get("/api/stations?country=India")
        self.assertEqual(st.status_code, 200)
        self.assertIn("data", st.json())
        self.assertGreater(st.json()["count"], 0)

        g = self.client.get("/api/geojson")
        self.assertEqual(g.status_code, 200)
        self.assertEqual(g.json()["type"], "FeatureCollection")
        self.assertGreater(len(g.json()["features"]), 0)


if __name__ == "__main__":
    unittest.main()
