"""R1 login - black-box: category partition.

Spec r1_login.tsl, 9 frames in r1_login.frames.txt (TSLgenerator).
One test per frame.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_fixtures import make_store
from stock_control.reporting.auth import login


def sam_after(wrong_tries):
    """Store where the active admin sam already has some wrong tries."""
    store = make_store()
    store.users["sam"].failed_logins = wrong_tries
    return store


class TestLoginCategoryPartition(unittest.TestCase):

    # Frame 1: username not in the store -> ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            login(make_store(), "nobody", "pass123")

    # Frame 2: locked account -> ValueError, even with the right password
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            login(make_store(), "kim", "pass123")

    # Frame 3: inactive account -> ValueError
    def test_frame_3(self):
        with self.assertRaises(ValueError):
            login(make_store(), "lee", "pass123")

    # Frame 4: correct password, no wrong tries -> user, count 0
    def test_frame_4(self):
        user = login(sam_after(0), "sam", "pass123")
        self.assertEqual(("sam", 0, False),
                         (user.username, user.failed_logins, user.locked))

    # Frame 5: correct password after 1 wrong try -> count back to 0
    def test_frame_5(self):
        self.assertEqual(0, login(sam_after(1), "sam", "pass123")
                         .failed_logins)

    # Frame 6: correct password after 2 wrong tries -> count back to 0
    def test_frame_6(self):
        user = login(sam_after(2), "sam", "pass123")
        self.assertEqual((0, False), (user.failed_logins, user.locked))

    # Frame 7: wrong password, no wrong tries -> count 1, not locked
    def test_frame_7(self):
        store = sam_after(0)
        with self.assertRaises(ValueError):
            login(store, "sam", "wrong")
        sam = store.users["sam"]
        self.assertEqual((1, False), (sam.failed_logins, sam.locked))

    # Frame 8: wrong password after 1 wrong try -> count 2, not locked
    def test_frame_8(self):
        store = sam_after(1)
        with self.assertRaises(ValueError):
            login(store, "sam", "wrong")
        sam = store.users["sam"]
        self.assertEqual((2, False), (sam.failed_logins, sam.locked))

    # Frame 9: wrong password after 2 wrong tries -> 3rd try locks
    def test_frame_9(self):
        store = sam_after(2)
        with self.assertRaises(ValueError):
            login(store, "sam", "wrong")
        sam = store.users["sam"]
        self.assertEqual((3, True), (sam.failed_logins, sam.locked))


if __name__ == "__main__":
    unittest.main()
