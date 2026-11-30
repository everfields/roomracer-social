"""grid's own tests, offline (no Chrome, no voice): python -m unittest discover -s formats/grid -p "test_*.py" """

import copy
import importlib.util
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("grid_make", HERE / "make.py")
make = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make)
SAMPLES = json.loads((HERE / "example.json").read_text(encoding="utf-8"))["posts"]


def say(text: str) -> float:
    return 0.06 * len(text)  # about a voice's pace


class Check(unittest.TestCase):
    def test_samples_pass(self):
        for post in SAMPLES:
            make.check(copy.deepcopy(post["prompts"]["spec"]))

    def bad(self, edit, why):
        spec = copy.deepcopy(SAMPLES[1]["prompts"]["spec"])
        edit(spec)
        with self.assertRaisesRegex(ValueError, why):
            make.check(spec)

    def test_winner_must_be_p1_after_the_rules(self):
        self.bad(lambda s: s["winner"].update(id=s["rows"][0]["id"]), "must be P1")

    def test_winner_price_is_the_rows(self):
        self.bad(lambda s: s["winner"].update(price="$1"), "row's value")

    def test_cannot_knock_out_twice(self):
        self.bad(lambda s: s["rounds"][1]["out"].append(dict(s["rounds"][0]["out"][0])), "not on the grid")

    def test_a_round_must_knock_someone_out(self):
        self.bad(lambda s: s["rounds"][0].update(out=[]), "knocks nothing out")

    def test_order_lists_exactly_the_survivors(self):
        self.bad(lambda s: s["rounds"][0].update(order=[s["rows"][0]["id"]]), "exactly the survivors")

    def test_row_limits(self):
        self.bad(lambda s: s.update(rows=s["rows"] + [dict(s["rows"][0], id="x")]), "3 to 12 rows")
        self.bad(lambda s: s["hook"].update(title="x" * 81), "over 80")
        self.bad(lambda s: s["rounds"][0]["out"][0].update(why="far too long a reason"), "1-14 characters")


class Timeline(unittest.TestCase):
    def test_times_run_forward(self):
        for post in SAMPLES:
            spec = copy.deepcopy(post["prompts"]["spec"])
            track = make.timeline(spec, say)
            self.assertAlmostEqual(sum(s for _, s in track), spec["total"], places=6)
            marks = [spec["hook"]["start"], spec["grid"]["start"]]
            for rd in spec["rounds"]:
                self.assertGreaterEqual(rd["out"][0]["at"], rd["start"])
                self.assertGreater(rd["settleAt"], rd["out"][-1]["at"])
                marks += [rd["start"], rd["settleAt"]]
            marks += [spec["winner"]["start"], spec["end"]["start"], spec["total"]]
            self.assertEqual(marks, sorted(marks), post["id"])
            self.assertLess(spec["total"], 60, "a Short stays under a minute")

    def test_each_line_is_voiced_once_in_order(self):
        spec = copy.deepcopy(SAMPLES[0]["prompts"]["spec"])
        lines = [t for t, _ in make.timeline(spec, say) if t]
        self.assertEqual(lines[0], spec["hook"]["say"])
        self.assertEqual(lines[-1], spec["end"]["say"])


if __name__ == "__main__":
    unittest.main()
