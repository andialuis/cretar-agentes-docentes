"""Suite de pruebas unitarias para cretar-agentes-docentes."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import validar_y_compilar as vc  # noqa: E402


class TestCretarAgents(unittest.TestCase):
    def test_all_templates_valid_and_synced(self):
        agents = vc.validate_all()
        self.assertGreaterEqual(len(agents), 7)

    def test_plan_b_flag_enabled(self):
        agents = vc.validate_all()
        for ag in agents:
            self.assertTrue(ag["plan_b_sin_enchufe"], f"{ag['slug']} debe contemplar Plan B sin enchufe")

    def test_compile_prompt_contains_all_six_blocks(self):
        agents = vc.validate_all()
        compiled = vc.compile_prompt_text(agents[0])
        for sec in vc.SECTIONS_MD:
            self.assertIn(sec, compiled)

    def test_builder_html_synced_with_plantillas(self):
        agents = vc.validate_all(check_builder=True)
        builder_agents, _, _ = vc.extract_builder_agents()
        self.assertEqual(builder_agents, agents)


if __name__ == "__main__":
    unittest.main()
