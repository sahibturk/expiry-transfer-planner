import unittest
from datetime import date
from planner import plan, read


def run(**policy):
    return plan(read('lots.csv', 'lot', ['units', 'cost'], 'expiry'),
                read('orders.csv', 'order', ['units'], 'due'),
                date(2026, 7, 1), **policy)


class Allocation(unittest.TestCase):
    def test_conservation(self):
        rows = run()
        self.assertEqual(sum(r[-2] for r in rows if r[1]), 247)
        self.assertEqual(sum(r[-2] for r in rows if r[2]), 185)

    def test_local_priority_then_earliest_expiry(self):
        self.assertEqual([(r[1], r[-2]) for r in run() if r[0] == 'Move'],
                         [('L01', 50), ('L02', 20)])

    def test_no_late_arrivals(self):
        self.assertFalse(any(r[0] == 'Move' for r in run(transit=3)))

    def test_unprofitable(self):
        self.assertFalse(any(r[0] == 'Move' for r in run(freight=2500)))

    def test_remaining_life(self):
        self.assertIn(('Short', '', 'A4', '', 'Noida', 'MILK', 30, 0), run())

    def test_negative_cost(self):
        with self.assertRaises(ValueError):
            run(freight=-1)
