import unittest
from pathlib import Path


class TestIntelligenceUIContract(unittest.TestCase):
    def setUp(self):
        self.fe = Path("frontend")
        self.di_dir = self.fe / "components" / "data-intelligence"

    def test_required_routes_and_components_exist(self):
        expected = [
            self.fe / "app" / "page.tsx",
            self.fe / "app" / "data-intelligence" / "page.tsx",
            self.fe / "types" / "intelligence.ts",
            self.fe / "services" / "intelligenceValidator.ts",
            self.fe / "services" / "intelligenceService.ts",
            self.di_dir / "IntelligenceHeader.tsx",
            self.di_dir / "IntelligenceSummaryCards.tsx",
            self.di_dir / "IntelligenceFilters.tsx",
            self.di_dir / "PrimaryIntelligenceView.tsx",
            self.di_dir / "PriorityOrExceptionTable.tsx",
            self.di_dir / "KeyFindingsPanel.tsx",
            self.di_dir / "EvidencePanel.tsx",
            self.di_dir / "MethodologyPanel.tsx",
            self.di_dir / "LimitationsPanel.tsx",
            self.di_dir / "DataFreshnessBadge.tsx",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing required frontend file: {path}")

    def test_topbar_links_both_views(self):
        topbar = (self.fe / "components" / "Topbar.tsx").read_text(encoding="utf-8")
        self.assertIn('href="/"', topbar)
        self.assertIn('href="/data-intelligence"', topbar)
        self.assertIn("Operational View", topbar)
        self.assertIn("Data Intelligence", topbar)

    def test_no_canonical_csv_disputed_numbers_or_llm_in_di_ui(self):
        targets = list(self.di_dir.glob("*.tsx")) + [
            self.fe / "app" / "data-intelligence" / "page.tsx",
            self.fe / "services" / "intelligenceService.ts",
            self.fe / "services" / "intelligenceValidator.ts",
        ]
        forbidden = [
            "intelligence_data.csv",
            "73.41",
            "5.29",
            "India ranks #1",
            "india ranks #1",
            "openai",
            "anthropic",
            "gemini",
        ]
        for path in targets:
            txt = path.read_text(encoding="utf-8")
            for token in forbidden:
                self.assertNotIn(token, txt, f"Forbidden token '{token}' found in {path}")


if __name__ == "__main__":
    unittest.main()
