import unittest

from bcc.updater import _version_tuple


class UpdaterVersionTests(unittest.TestCase):
    def test_version_tuple_orders_versions(self):
        self.assertGreater(_version_tuple("0.3.0"), _version_tuple("0.2.9"))
        self.assertGreater(_version_tuple("1.0.0"), _version_tuple("0.99.99"))

    def test_version_tuple_accepts_two_part_version(self):
        self.assertEqual(_version_tuple("0.2"), (0, 2))

    def test_invalid_version_is_rejected(self):
        with self.assertRaises(ValueError):
            _version_tuple("v0.2.0")


if __name__ == "__main__":
    unittest.main()
