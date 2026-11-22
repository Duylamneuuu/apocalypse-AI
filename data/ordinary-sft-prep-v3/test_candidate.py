import csv
import importlib.util
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from build_candidate import ROOT, artifacts, build_rows, expected, lexical_flags, load_previous, prompt_entries


class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.checks = build_rows()
        cls.previous = load_previous()

    def test_reference_checks(self):
        self.assertEqual(self.checks, 110)
        self.assertEqual(expected(["time_spans","08:00","08:12","08:20","08:42"]),"34")
        self.assertEqual(expected(["ceil_divide",41,9]),"5")
        self.assertEqual(expected(["rank2",["a",5],["b",8],["c",4]]),"a")
        self.assertEqual(expected(["json",{"n":2}]),'{"n":2}')

    def test_invalid_references_fail_closed(self):
        for case in (["divide",7,2],["argmax",["a",3],["b",3]],["time_add","23:50",20],["lookup",4,["a",9]]):
            with self.subTest(case=case), self.assertRaises(AssertionError): expected(case)
        with self.assertRaises(ValueError): expected(["unknown"])

    def test_paired_splits_and_role_structure(self):
        pairs=defaultdict(list)
        for r in self.rows:
            pairs[r["scenario"]].append(r)
            expected_roles=["system","user","assistant"]+(["user","assistant"] if r["category"]=="dialogue" else [])
            self.assertEqual([m["role"] for m in r["messages"]],expected_roles)
        self.assertEqual(len(pairs),100)
        self.assertTrue(all(len(p)==2 and {r["language"] for r in p}=={"vi","en"} and len({r["split"] for r in p})==1 for p in pairs.values()))

    def test_balance(self):
        self.assertEqual(Counter((r["split"],r["language"]) for r in self.rows),{("train","vi"):80,("train","en"):80,("validation","vi"):20,("validation","en"):20})

    def test_previous_unchanged_and_exact_disjoint(self):
        self.assertEqual(len(self.previous),400)
        self.assertFalse({p for _,_,p in prompt_entries(self.previous)}&{p for _,_,p in prompt_entries(self.rows)})

    def test_regeneration(self):
        files,_=artifacts()
        for name,payload in files.items():
            self.assertEqual((ROOT/name).read_bytes(),payload,name)

    def test_lexical_flags_fixture(self):
        data=[("A","en","please read this short notice")]
        matches=lexical_flags(data,[("B","en","please read this short notice")])
        self.assertEqual(len(matches),1)
        self.assertEqual(matches[0]["jaccard"],1.0)
        self.assertEqual(lexical_flags(data,[("B","vi","please read this short notice")]),[])

    def test_review_is_blank_and_existing_checker_accepts_format(self):
        old_verifier=ROOT.parent/"ordinary-sft-prep-v2"/"verify_review.py"
        spec=importlib.util.spec_from_file_location("review_verifier_v2",old_verifier)
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        queue=ROOT/"review_queue.csv"
        result=module.check(queue,original=queue)
        self.assertEqual(result["counts"]["pending"],200)
        self.assertFalse(result["training_approved"])


if __name__=="__main__": unittest.main()
