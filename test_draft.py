import importlib.util
import types
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("goal_auto_draft", Path(__file__).with_name("__init__.py"))
plugin = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin)

def rewrite(text):
    return plugin.rewrite_goal(types.SimpleNamespace(text=text))

class DraftTests(unittest.TestCase):
    def test_draft_includes_behavioral_verification_policy(self):
        original = "Replace an obsolete integration and preserve compatibility"
        r = rewrite("/goal " + original)
        self.assertTrue(r["text"].startswith("/goal draft " + original))
        self.assertIn("Drafting guidance", r["text"])
        self.assertIn("negative regression tests", r["text"])
        self.assertIn("literal absence", r["text"])

    def test_explicit_draft_is_guided_and_idempotent(self):
        r = rewrite("/goal@bot draft Replace an integration")
        self.assertIsNotNone(r)
        self.assertTrue(r["text"].startswith("/goal@bot draft Replace an integration"))
        self.assertIsNone(rewrite(r["text"]))

    def test_explicit_draft_allows_reserved_objective_prefix(self):
        r = rewrite("/goal draft Remove an obsolete integration")
        self.assertIsNotNone(r)
        self.assertTrue(r["text"].startswith("/goal draft Remove an obsolete integration"))
        self.assertIn("Drafting guidance", r["text"])

    def test_controls_and_verbatim_escape_unchanged(self):
        for value in ("", "status", "show", "pause", "resume", "resume current goal", "continue", "unpause", "clear", "stop", "done", "unwait", "wait 1", "gate list", "add criterion", "remove 1", "remove all", "subgoals", "Remove an obsolete integration", "-- pause the cron", "--\npause the cron", "draft"):
            with self.subTest(value=value):
                self.assertIsNone(rewrite("/goal " + value))

    def test_inline_contract_preserved(self):
        self.assertIsNone(rewrite("/goal Remove old label\nverify: grep -r label src returns no matches"))

    def test_long_goal_not_truncated_or_augmented(self):
        original = "a" * 1900
        self.assertEqual(rewrite("/goal " + original), {"action": "rewrite", "text": "/goal draft " + original})

    def test_qa_goal_does_not_require_invented_test_framework(self):
        objective = "Testar todas as resoluções, animações e scrolls do site. Carregar skills relevantes."
        r = rewrite("/goal " + objective)
        self.assertTrue(r["text"].startswith("/goal draft " + objective))
        for phrase in ("Do not invent mandatory methods", "frameworks", "method-neutral",
                       "native, manual or programmatic verification", "coverage and findings",
                       "genuine blocker"):
            self.assertIn(phrase, r["text"])
        self.assertNotIn("npm test", r["text"])

    def test_guidance_does_not_expand_authority_or_mandate_methods(self):
        r = rewrite("/goal Audit service behavior without changing production")
        for phrase in ("only user-stated limits", "leave unspecified fields empty",
                       "authorized", "Preserve existing authorization and safety rules",
                       "required authorization"):
            self.assertIn(phrase, r["text"])

    def test_every_explicit_requirement_including_prerequisites_is_retained(self):
        objective = "Test every screen; load relevant skills; report keyboard and scroll findings."
        r = rewrite("/goal " + objective)
        self.assertTrue(r["text"].startswith("/goal draft " + objective))
        for phrase in ("EVERY explicit", "prerequisite (including skill loading)",
                       "verify each with appropriate evidence", "Copy explicit commands faithfully"):
            self.assertIn(phrase, r["text"])

    def test_discovery_and_alternatives_precede_clarification(self):
        r = rewrite("/goal Investigate the failure")
        for phrase in ("Discover actual project checks, targets and tools",
                       "inspection, discovery and reasonable alternatives first",
                       "unresolved decision"):
            self.assertIn(phrase, r["text"])

    def test_non_goal_unchanged(self):
        self.assertIsNone(rewrite("/new"))
        self.assertIsNone(rewrite("explain /goal"))
