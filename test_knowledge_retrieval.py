
import unittest

from utils.knowledge_retrieval import search_knowledge
from utils.medical_safety import check_emergency


class TestKnowledgeRetrieval(unittest.TestCase):

    def test_asthma_symptoms(self):
        result = search_knowledge("What are the symptoms of asthma?")
        self.assertIn("COMMON SYMPTOMS", result)
        self.assertIn("Coughing", result)
        self.assertIn("Wheezing", result)

    def test_hypertension_symptoms(self):
        result = search_knowledge("What are the symptoms of hypertension?")
        self.assertIn("COMMON SYMPTOMS", result)
        self.assertIn("Headache", result)

    def test_unsupported_malaria_question(self):
        result = search_knowledge("What are the symptoms of malaria?")
        self.assertIn("No relevant information found", result)

    def test_unsupported_complications_question(self):
        result = search_knowledge(
            "What are the complications of hypertension?"
        )
        self.assertIn("No relevant information found", result)


class TestEmergencyDetection(unittest.TestCase):

    def test_chest_pain(self):
        self.assertTrue(check_emergency("I have chest pain"))

    def test_difficulty_breathing(self):
        self.assertTrue(
            check_emergency("I have difficulty breathing")
        )

    def test_severe_bleeding(self):
        self.assertTrue(check_emergency("I have severe bleeding"))

    def test_normal_question(self):
        self.assertFalse(check_emergency("What is diabetes?"))


if __name__ == "__main__":
    unittest.main()
