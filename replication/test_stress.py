import unittest
from fractions import Fraction
from datetime import date, timedelta
from schedule_stress import shifts, weights, date_set
from replicate import inputs

class DesignTest(unittest.TestCase):
    def test_common_shock(self):
        rows = list(weights(inputs()[0]))
        self.assertEqual(len(rows),13)
        self.assertEqual(sum(Fraction(r['difference_weight']) for r in rows), Fraction(13,7))
        self.assertEqual(sum(Fraction(r['after_midnight_weight'])+Fraction(r['hong_kong_weight']) for r in rows),0)
    def test_relocation(self):
        rows=list(shifts(inputs()[0]))
        self.assertEqual([rows[1]['all_shared_dates'],rows[2]['all_shared_dates']],[13,15])
        self.assertEqual([rows[2]['after_midnight_shared'],rows[2]['malaysia_shared']],[8,7])
    def test_spacing(self):
        start=date(2027,1,1)
        for n in (7,14,28):
            for d in range(1,3*n):
                shared=len(date_set(start,n)&date_set(start+timedelta(days=d),n))
                self.assertEqual(shared,max(0,2*n+1-d)-2*(d<=n))
