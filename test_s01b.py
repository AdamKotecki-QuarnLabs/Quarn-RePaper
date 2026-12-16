import unittest
from check_s01b import audit, validate


class TestCalibration(unittest.TestCase):
    def test_published_counts(self):
        r=audit()
        self.assertEqual((r["main"]["correct"],r["main"]["controls_accepted"]),(324,0))
        self.assertEqual(r["holdout"]["correct"],72)
        self.assertEqual((r["uncorrected"]["refused"],r["corrected"]["refused"]),(24,0))

    def test_bad_rows(self):
        row=dict(targets=1,correct=1,wrong=0,refused=0,controls=1,
                 controls_accepted=0,max_error_correct_mm=.04)
        validate(row,(1,1))
        for bad in (dict(correct=0),dict(wrong=-1),dict(max_error_correct_mm=.3),
                    dict(max_error_correct_mm=float('nan')),dict(controls_accepted=2),
                    dict(targets=True),dict(controls=2)):
            with self.assertRaises(ValueError):
                validate({**row,**bad},(1,1))

    def test_refusal_is_distinct_from_error(self):
        row=dict(targets=2,correct=0,wrong=1,refused=1,controls=0,
                 controls_accepted=0,max_error_correct_mm=None)
        validate(row,(2,0))
        with self.assertRaises(ValueError):
            validate({**row,"max_error_correct_mm":0},(2,0))
