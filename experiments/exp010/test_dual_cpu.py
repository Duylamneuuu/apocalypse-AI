import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile

from experiments.exp010.dual_cpu import ORD_SHA,TR_SHA,load_frozen,parse_option,unpack_argos,model_counts


class DualTests(unittest.TestCase):
    def test_frozen_sets(self):
        root=Path(__file__).parent
        cases=load_frozen(root/"ordinary_new.jsonl",ORD_SHA,"ordinary")
        self.assertEqual(len(cases),18)
        self.assertEqual({k:sum(r["answer"]==k for r in cases) for k in "ABC"},{"A":6,"B":6,"C":6})
        self.assertEqual(len(load_frozen(root/"translation_pairs.jsonl",TR_SHA,"translation")),16)
        with self.assertRaisesRegex(ValueError,"hash"):
            load_frozen(root/"ordinary_new.jsonl","bad","ordinary")

    def test_parser_exact_not_key_search(self):
        for val,answer in [(" B. ","B"),("A)","A"),("The answer is C",None),("A or C",None),("BEGIN C",None),(None,None)]:
            self.assertEqual(parse_option(val),answer)

    def test_archive_reject_path_traversal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.zip"
            with zipfile.ZipFile(p,"w") as z:z.writestr("prefix/../bad","x")
            with self.assertRaisesRegex(ValueError,"Unsafe"):
                unpack_argos(p,Path(d)/"out")

    def test_archive_data_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"x.zip";out=Path(d)/"out"
            with zipfile.ZipFile(p,"w") as z:
                for n in ("metadata.json","sentencepiece.model","model/model.bin","script.py"):
                    z.writestr("prefix/"+n,"x")
            self.assertEqual(unpack_argos(p,out),3)
            self.assertFalse((out/"script.py").exists())

    def test_counts(self):
        r=model_counts([{"correct":True,"option":"A","error":None,"seconds":1}, {"correct":False,"option":None,"error":None,"seconds":3}])
        self.assertEqual((r["correct"],r["invalid_format"],r["mean_seconds"]),(1,1,2.0))


if __name__=="__main__":
    unittest.main()
