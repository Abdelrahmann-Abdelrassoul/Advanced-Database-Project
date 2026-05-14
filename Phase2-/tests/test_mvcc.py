import unittest

from mvcc import MVCCEngine, MVCCError


class MVCCTests(unittest.TestCase):
    def test_reads_latest_visible_committed_version(self) -> None:
        engine = MVCCEngine({"x": "10"})

        engine.begin()

        self.assertEqual(engine.read("T1", "x"), "10")

    def test_uncommitted_writes_are_invisible_to_other_transactions(self) -> None:
        engine = MVCCEngine({"x": "10"})

        engine.begin()
        engine.begin()
        engine.write("T2", "x", "20")

        self.assertEqual(engine.read("T1", "x"), "10")

    def test_snapshot_reads_are_repeatable_after_later_commit(self) -> None:
        engine = MVCCEngine({"x": "10"})

        engine.begin()
        self.assertEqual(engine.read("T1", "x"), "10")
        engine.begin()
        engine.write("T2", "x", "20")
        engine.commit("T2")

        self.assertEqual(engine.read("T1", "x"), "10")

    def test_concurrent_write_conflict_aborts_late_committer(self) -> None:
        engine = MVCCEngine({"x": "10"})

        engine.begin()
        engine.begin()
        engine.write("T1", "x", "20")
        engine.write("T2", "x", "30")
        engine.commit("T1")

        with self.assertRaises(MVCCError):
            engine.commit("T2")

        engine.begin()
        self.assertEqual(engine.read("T3", "x"), "20")

    def test_abort_discards_pending_writes(self) -> None:
        engine = MVCCEngine({"x": "10"})

        engine.begin()
        engine.write("T1", "x", "20")
        engine.abort("T1")
        engine.begin()

        self.assertEqual(engine.read("T2", "x"), "10")


if __name__ == "__main__":
    unittest.main()
