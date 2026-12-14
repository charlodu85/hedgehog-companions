import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts import select_pet


class SelectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.available, cls.config = select_pet.load_config()

    def check(self, message, current, slug, reason):
        result = select_pet.recommend(message, current, self.available, self.config)
        self.assertEqual(result["slug"], slug)
        self.assertEqual(result["reason"], reason)
        self.assertEqual(result["action"], "select" if reason == "clear_topic" else "keep")

    def test_city_builder_beats_general_game_terms(self):
        self.check("Cities: Skylines 2 is my favorite video game. Help with the city layout.",
                   "gamer", "city-builder", "clear_topic")

    def test_task_beats_game_project_context(self):
        self.check("I need to bake textures for a Cities: Skylines model in Blender.",
                   "city-builder", "3d-modeler", "clear_topic")

    def test_same_topic_does_not_repeat_selection(self):
        self.check("Aide-moi à changer l'embrayage.", "mechanic", "mechanic", "already_selected")

    def test_progress_does_not_move_current_pet(self):
        self.check("Tu en es où ?", "welder", "welder", "low_confidence")

    def test_no_switch_on_a_tie(self):
        self.check("Talk about a telescope and a bodywork question.", "nature", "nature", "ambiguous")

    def test_neglects_incidental_quoted_text(self):
        self.check('What do you think about “cities skylines”?', "science", "science", "low_confidence")

    def test_bodywork_uses_its_own_companion(self):
        self.check("Comment appliquer du mastic carrosserie ?", "graphic-designer", "bodywork", "clear_topic")

    def test_bodywork_and_3d_have_distinct_action_phrases(self):
        self.check("Comment optimiser un maillage pour un carrossier ?", "mechanic", "3d-modeler", "clear_topic")

    def test_garage_logo_is_graphic_design(self):
        self.check("Can you design a logo for my car repair shop?", "weekend", "graphic-designer", "clear_topic")
        self.check("Can you design a logo for my garage?", "mechanic", "graphic-designer", "clear_topic")

    def test_french_accents_and_english_plants(self):
        self.check("Rempoter un citronnier", "weekend", "nature", "clear_topic")
        self.check("How do I repot my rosemary?", "weekend", "nature", "clear_topic")

    def test_do_not_suggest_unavailable_or_unknown_slug(self):
        result = select_pet.recommend("Use a telescope", "private-unknown", {"gamer"}, self.config)
        self.assertEqual(result, {"action": "keep", "slug": None, "reason": "low_confidence"})

    def test_slang_does_not_match_an_ordinary_substring(self):
        self.check("Let's adjust our budget.", "workshop", "workshop", "low_confidence")

    def test_cli_stdin(self):
        command = [sys.executable, "scripts/select_pet.py", "--current", "weekend", "-"]
        run = subprocess.run(command, input="Quelle est la météo ?", text=True, capture_output=True,
                             cwd=Path(__file__).resolve().parents[1], check=True)
        self.assertEqual(json.loads(run.stdout)["slug"], "weather")


if __name__ == "__main__":
    unittest.main()
