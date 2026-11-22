from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.exp015 import everyday_cpu as ev

DATA = Path(__file__).with_name("everyday_36.jsonl")


class EverydayTests(unittest.TestCase):
    def setUp(self):
        self.rows = ev.load_frozen(DATA)

    def fixture(self, lang, correct=True):
        return [{"id":r["id"],"category":r["category"],"answerable":r["answerable"],
            "text":r["answer"][lang][0] if correct else ev.UNKNOWN[lang],
            "error":None,"finish_reason":"stop","seconds":0.1} for r in self.rows]

    def test_balance_and_reference_numbers(self):
        self.assertEqual(len(self.rows),36)
        self.assertEqual(sum(r["answerable"] for r in self.rows),30)
        self.assertEqual([r["answer"]["en"][0] for r in self.rows[:6]],["102","1.5","45","18","34","20"])
        self.assertEqual(len(set(r["vi"] for r in self.rows)),36)
        self.assertEqual(len(set(r["en"] for r in self.rows)),36)

    def test_hash_and_fixed_schedule(self):
        self.assertEqual(len(ev.DATA_SHA),64)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"fixture.jsonl"
            p.write_bytes(DATA.read_bytes()+b"\n")
            with self.assertRaisesRegex(ValueError,"digest"):
                ev.load_frozen(p)
        self.assertEqual(ev.schedule(self.rows),ev.schedule(self.rows))

    def test_exact_and_always_unknown_baseline(self):
        for lane in ev.LANES:
            lang=lane.split("_")[-1]
            full=ev.summarize(self.rows,lane,self.fixture(lang))
            self.assertEqual(full["exact"],36)
            self.assertEqual(full["answerable_exact"],30)
            self.assertEqual(full["insufficient_exact_unknown"],6)
            base=ev.summarize(self.rows,lane,self.fixture(lang,False))
            self.assertEqual(base["exact"],6)
            self.assertEqual(base["answerable_exact_unknown"],30)

    def test_reject_missing_duplicate(self):
        r=self.fixture("en")
        with self.assertRaisesRegex(ValueError,"Missing"):
            ev.summarize(self.rows,"qwen_en",r[:-1]+[r[0]])

    def test_mock_measure_frozen_only(self):
        response={"choices":[{"message":{"content":"unknown"},"finish_reason":"stop"}]}
        with patch.object(ev,"ROOT",DATA.parent),patch.object(ev,"post",return_value=response) as mock:
            rows=ev.measure(self.rows,"qwen_en","fixture")
            self.assertEqual(len(rows),36)
            self.assertEqual(mock.call_count,36)
            self.assertTrue(all(len(c.args[0]["messages"])==2 for c in mock.call_args_list))
            with self.assertRaises(ValueError):
                ev.measure(self.rows[:-1],"qwen_en","fixture")
            self.assertEqual(mock.call_count,36)


if __name__=="__main__":
    unittest.main()
