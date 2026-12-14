import json
from pathlib import Path
import tempfile
import unittest
from connect_case import connect,check_agenda


class CaseTest(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]/"examples"
        self.b = json.loads((root/"budget.json").read_text(encoding="utf-8"))
        self.c = json.loads((root/"nano.json").read_text(encoding="utf-8"))

    def test_no_attribution(self):
        r = connect(self.b,self.c)
        self.assertEqual(r["acknowledged"],2)
        self.assertEqual(r["budget_grant"],"candidate")
        self.assertEqual(r["agenda_budget"],"later_record")
        self.assertIsNone(r["attributed_papers"])
        self.assertIsNone(r["attributed_amount"])

    def test_doi(self):
        self.c["papers"].append(self.c["papers"][0])
        with self.assertRaises(ValueError):
            connect(self.b,self.c)

    def test_award(self):
        self.c["papers"][0]["grant"]="2015M3A7B6027971"
        self.c["papers"][1]["grant"]="2015M3A7B6027970"
        self.assertEqual(connect(self.b,self.c)["acknowledged"],1)

    def test_bridge(self):
        link = {k:self.b[k] for k in ("agency","year","program_code","account")}
        link.update(grant=self.c["grant"],url="https://example.org/test",locator="가상 표 1")
        for k,v in [("program_code","1139-402"),("year",2017),("agency","다른 부처"),("grant","2015M3A7B6027971")]:
            self.c["bridge"]=dict(link,**{k:v})
            self.assertEqual(connect(self.b,self.c)["budget_grant"],"mismatch")
        self.c["bridge"]=link
        self.assertEqual(connect(self.b,self.c)["budget_grant"],"keys_match_review_source")

    def test_agenda(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/"a.jsonl"
            a=self.c["agenda"]
            f.write_text(json.dumps(a)+"\n")
            check_agenda(a,f)
            with self.assertRaises(ValueError):
                check_agenda(dict(a,bill_no="99"),f)

    def test_local_match(self):
        from connect_case import local_match
        r=dict(schema="kr-sti/ntis-local@1",year=2018,grant=self.c["grant"],matches=1,
               agency=self.b["agency"],program=self.b["program"]+"(R&D)",status="unique")
        self.assertEqual(local_match(self.b,self.c,r),"metadata_match_only")
        self.assertEqual(local_match(self.b,self.c,dict(r,agency="기타")),"metadata_differs")
        with self.assertRaises(ValueError):
            local_match(self.b,self.c,dict(r,year=2017))
        with self.assertRaises(ValueError):
            local_match(self.b,self.c,dict(r,grant="2017M3A7B8065394"))
