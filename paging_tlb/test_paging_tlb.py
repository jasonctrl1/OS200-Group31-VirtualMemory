
import unittest
from paging_tlb import PageTable, TLB



class TestPagingTLB(unittest.TestCase):

    def setUp(self):
        self.page_table = PageTable()
        self.page_table.add_mapping(0, 4)
        self.page_table.add_mapping(1, 2)
        self.page_table.add_mapping(2, 7)
        self.tlb = TLB(capacity=2)

    def test_page_table_lookup(self):
        self.assertEqual(self.page_table.get_frame(0), 4)

    def test_address_translation(self):
        self.assertEqual(
            self.page_table.translate(1124, 1024), 2148
        )

    def test_missing_page(self):
        self.assertIsNone(
            self.page_table.translate(5120, 1024)
        )

    def test_tlb_hit_and_miss(self):
        self.page_table.translate_with_tlb(1124, 1024, self.tlb)
        self.page_table.translate_with_tlb(1150, 1024, self.tlb)

        self.assertEqual(self.tlb.hits, 1)
        self.assertEqual(self.tlb.misses, 1)

    def test_invalid_page_size(self):
        with self.assertRaises(ValueError):
            self.page_table.translate(100, 0)


if __name__ == "__main__":
    unittest.main()
