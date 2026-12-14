import csv
import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from rescue import run, repair, load, totals


class RescueTests(unittest.TestCase):
    def test_gb18030_clean_preserves_ids_and_original_with_lineage(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"input.csv"
            data="编号,姓名,金额\r\n001, 小陈 ,12.10\r\n002,小李,3.20\r\n002,小李,3.20\r\n,,\r\n".encode("gb18030")
            source.write_bytes(data)
            r=run(source,root/"out",mode="clean",trim=True,drop_empty=True,dedupe=True,sum_columns=["金额"])
            self.assertEqual(source.read_bytes(),data)
            self.assertEqual(r["source_sha256"],hashlib.sha256(data).hexdigest())
            self.assertEqual(r["after"]["rows"],2)
            self.assertEqual(r["totals_before"]["金额"]["valid_number_sum"],"18.50")
            self.assertEqual(r["totals_after"]["金额"]["valid_number_sum"],"15.30")
            with (root/"out"/"cleaned.csv").open(encoding="utf-8-sig",newline="") as f:rows=list(csv.reader(f))
            self.assertEqual(rows[1][0],"001")
            self.assertEqual(r["lineage"],[{"source_record":2,"output_record":2},{"source_record":3,"output_record":3}])
            self.assertEqual({j["action"] for j in r["journal"]},{"edit","deduplicate","drop_empty"})

    def test_formula_protection_is_explicit_and_includes_headers(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"a.csv"
            source.write_text("=header,value\n=1+1,-12.20\n@SUM(1),+SUM(1)\n",encoding="utf-8")
            r=run(source,root/"out",mode="clean",excel_safe=True)
            self.assertEqual(r["output_headers"][0],"'=header")
            with (root/"out"/"cleaned.csv").open(encoding="utf-8-sig",newline="") as f:rows=list(csv.reader(f))
            self.assertEqual(rows[1],["'=1+1","-12.20"])
            self.assertEqual(rows[2][0],"'@SUM(1)")
            self.assertEqual(r["journal"][0]["action"],"protect_header")

    def test_invalid_rows_and_ambiguous_amounts_are_not_silently_repaired(self):
        with self.assertRaises(ValueError):repair(["a","b"],[["only one"]],trim=True)
        r=totals(["金额"],[["1,200"],["12.00"],["1e6"]],["金额"])
        self.assertFalse(r["金额"]["complete"])
        self.assertEqual(r["金额"]["valid_number_sum"],"12.00")
        self.assertEqual(r["金额"]["invalid_records"],[2,4])

    def test_long_decimal_sum_is_exact(self):
        r=totals(["n"],[["123456789012345678901234567890.01"],["0.02"]],["n"])
        self.assertEqual(r["n"]["valid_number_sum"],"123456789012345678901234567890.03")

    def test_inspect_does_not_write_a_cleaned_file(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"in.csv").write_text('id;note\n001;"two;parts"\n',encoding="utf-8")
            r=run(root/"in.csv",root/"out",delimiter=";")
            self.assertEqual(r["before"]["columns"],2)
            self.assertFalse((root/"out"/"cleaned.csv").exists())
            with self.assertRaises(ValueError):run(root/"in.csv",root/"out")

if __name__=="__main__":
    unittest.main()

