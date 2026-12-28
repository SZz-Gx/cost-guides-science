"""小模型与数据检查的回归测试。所有成绩在临时目录中构造。"""
import csv
from pathlib import Path
import tempfile
import unittest
from lab import examples as ex
from lab import pilot


class BenchmarkTests(unittest.TestCase):
    def test_tea(self):
        self.assertEqual(ex.tea(), 16)
        self.assertEqual(ex.tea(unattended=False), 20)
        self.assertEqual(ex.tea(boil=3), 5)
        with self.assertRaises(ValueError):
            ex.tea(prep=-1)

    def test_earliest_start(self):
        # 对所有整数分钟分配穷举多少准备工作放在烧水之前。
        for b in range(22):
            for c in range(22):
                possible = [1+x+max(b,c-x) for x in range(c+1)]
                self.assertEqual(ex.tea(1,b,c), min(possible))

    def test_improvement(self):
        self.assertEqual(ex.gains(), (0.5,3,0))
        self.assertEqual(ex.gains(b=3), (0.5,0,1))
        self.assertEqual(ex.tea(1,15,14),ex.tea(1,14,15))
        self.assertEqual(ex.tea(1,15,15)-ex.tea(1,14,14), 1)

    def test_comparison(self):
        self.assertAlmostEqual(ex.comparison(0.5,6),24)
        self.assertAlmostEqual(ex.comparison(0.95,6),-3)
        self.assertAlmostEqual(ex.comparison(0.9,6),0)
        with self.assertRaises(ValueError):
            ex.comparison(1.1,1)

    def test_audit(self):
        for k in range(101):
            h = k/100
            x,y,z = ex.audit(h,0.2)
            self.assertAlmostEqual(x,max(12,11+2*h))
            self.assertAlmostEqual(y,12+h-0.2)
            self.assertAlmostEqual(z,min(h,1-h))

    def test_combination(self):
        self.assertEqual([ex.fixed_tests(i) for i in [(),(0,),(1,),(0,1)]],
                         [16,16.5,16.5,14.5])
        self.assertEqual(ex.fixed_tests((1,0)),14.5)

    def test_decision_tree(self):
        self.assertEqual(ex.choose(0),(16,"A"))
        self.assertEqual(ex.choose(1),(16,"A"))
        self.assertEqual(ex.choose(2),(14.5,"测 X"))
        self.assertEqual(ex.choose(2,1.25),(16,"A"))
        for k in range(201):
            fee = k/100
            self.assertAlmostEqual(ex.choose(2,fee)[0],min(16,13.5+2*fee))

    def test_learning_paths(self):
        self.assertEqual(ex.study(1)[0],3)
        self.assertEqual(ex.study(2)[0],8)
        self.assertEqual(len(ex.study(2,0.75)[1]),2)
        self.assertEqual(ex.study(2,0.5)[0],6)

    def test_portfolio(self):
        self.assertEqual(ex.portfolio()[:2],(14,["A+T"]))
        self.assertEqual(ex.portfolio(0,0)[:2],(13,["A+B"]))
        self.assertEqual(ex.portfolio(2,2)[1],["A+B","A+T"])


class PilotTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.target = Path(folder.name)/"test.csv"
        self.rows = [
            ["P01",1,"A","x","2027-03-01",0,24,5,1,1,"ok",""],
            ["P01",2,"B","y","2027-03-02",3,21,5,1,3,"ok",""],
            ["P02",1,"B","z","2027-03-03",3,21,5,1,1,"ok",""],
            ["P02",2,"A","w","2027-03-04",0,24,5,1,1,"ok",""]]

    def result(self):
        with self.target.open('w',encoding='utf-8',newline='') as f:
            w = csv.writer(f)
            w.writerow(pilot.FIELDS)
            w.writerows(self.rows)
        return pilot.summarize(self.target)

    def test_empty_scores(self):
        self.assertIn("完整配对 0/6",pilot.summarize())
        self.assertNotIn("平均 B−A",pilot.summarize())

    def test_valid(self):
        s = self.result()
        self.assertIn("平均 B−A = +1.00",s)
        self.assertIn("AB 顺序平均差 +2.00",s)
        self.assertIn("BA 顺序平均差 +0.00",s)

    def test_missing(self):
        self.rows.pop()
        self.assertIn("完整配对 1/2",self.result())

    def test_interrupted(self):
        self.rows[0][-2:]=["interrupted","设备中断"]
        self.assertIn("完整配对 1/2",self.result())
        self.assertIn("interrupted=1",self.result())

    def test_errors(self):
        for i, val in [(1,2),(2,"B"),(3,"y"),(4,"2027-03-05"),(5,1),(6,23),
                       (7,4),(8,0),(9,5),(10,"deviation"),(10,"")]:
            with self.subTest(field=i,value=val):
                old=self.rows[0][i]
                self.rows[0][i]=val
                with self.assertRaises(ValueError):
                    self.result()
                self.rows[0][i]=old

if __name__ == "__main__":
    unittest.main()
