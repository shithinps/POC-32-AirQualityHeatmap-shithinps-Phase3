import unittest
from pathlib import Path


class TestAssistantUIContract(unittest.TestCase):
    def setUp(self):
        self.fe = Path("frontend")
        self.da_dir = self.fe / "components" / "data-assistant"

    def test_all_eight_components_types_and_service_exist(self):
        expected = [
            self.fe / "types" / "assistant.ts",
            self.fe / "services" / "assistantService.ts",
            self.da_dir / "AssistantPanel.tsx",
            self.da_dir / "SuggestedQuestions.tsx",
            self.da_dir / "QuestionInput.tsx",
            self.da_dir / "AnswerCard.tsx",
            self.da_dir / "EvidenceReferences.tsx",
            self.da_dir / "LimitationNotice.tsx",
            self.da_dir / "UnsupportedQuestionState.tsx",
            self.da_dir / "AssistantStatus.tsx",
        ]
        for path in expected:
            self.assertTrue(path.exists(), f"Missing required assistant UI file: {path}")

    def test_page_integrates_assistant_without_replacing_intelligence_workspace(self):
        page = (self.fe / "app" / "data-intelligence" / "page.tsx").read_text(encoding="utf-8")
        for token in [
            "IntelligenceHeader",
            "IntelligenceSummaryCards",
            "AssistantPanel",
            "PrimaryIntelligenceView",
            "KeyFindingsPanel",
            "IntelligenceFilters",
            "PriorityOrExceptionTable",
            "EvidencePanel",
            "MethodologyPanel",
            "LimitationsPanel",
        ]:
            self.assertIn(token, page)

    def test_no_llm_csv_disputed_numbers_or_persistent_storage_in_assistant_ui(self):
        targets = list(self.da_dir.glob("*.tsx")) + [
            self.fe / "services" / "assistantService.ts",
            self.fe / "types" / "assistant.ts",
        ]
        forbidden = [
            "openai",
            "anthropic",
            "gemini",
            "intelligence_data.csv",
            "73.41",
            "5.29",
            "India ranks #1",
            "india ranks #1",
            "localStorage",
            "sessionStorage",
        ]
        for path in targets:
            txt = path.read_text(encoding="utf-8")
            for token in forbidden:
                self.assertNotIn(token, txt, f"Forbidden token '{token}' found in {path}")


if __name__ == "__main__":
    unittest.main()
