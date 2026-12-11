import unittest
from unittest.mock import patch
import verify


def match(n):
    return dict(status="done", ladder="public", id=str(n), set_size=2,
                finished_at=n * 100, a=dict(bot="ref", version="r"),
                b=dict(bot="own", version="v", rating_before=n, rating_after=n+1))


class TestVerification(unittest.TestCase):
    def test_side_and_filters(self):
        self.assertEqual(verify.extract(match(4), "own", "v"), (400, "4", 4, 5))
        self.assertIsNone(verify.extract(match(4), "own", "old"))
        for key, value in (("ladder", "cup"), ("status", "queued"), ("set_size", 1)):
            self.assertIsNone(verify.extract({**match(4), key: value}, "own", "v"))

    def test_duplicates(self):
        x = (400, "4", 4, 5)
        self.assertEqual(verify.ordered([x, None, x]), [x])
        with self.assertRaises(ValueError):
            verify.ordered([x, (400, "4", 4, 8)])

    def test_skew(self):
        self.assertEqual(verify.compare((0, "a", 1, 12), (453, "b", 1, 4)), (453, 8))
        with self.assertRaises(ValueError):
            verify.compare((0, "a", 1, 12), (1000, "b", 1, 4))

    def test_paginated_lower_bound(self):
        pages = [dict(matches=[match(i) for i in range(102, 39, -1)], next_before=40),
                 dict(matches=[match(i) for i in range(40, 0, -1)])]
        with patch("verify.read", side_effect=pages):
            n, x, y = verify.history("own", "v", "100")
            self.assertEqual((n, x[3], y[2]), (100, 101, 101))

    def test_short_history(self):
        with patch("verify.read", return_value=dict(matches=[match(5), match(6)])):
            with self.assertRaises(ValueError):
                verify.history("own", "v", "5")


if __name__ == "__main__":
    unittest.main()
