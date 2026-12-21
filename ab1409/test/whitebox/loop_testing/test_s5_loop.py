import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID, SKU_A, DATE
from stock_control.purchasing.receiving import receive_against_po


class TestS5Loop(unittest.TestCase):
    """Test class for s5 loop."""
    def test_receiving_multiple_order_lines(self):
        """Test that receiving multiple order lines."""
        store = make_store(status="sent")
        po = store.purchase_orders[PO_ID]
        po.lines.append(type(po.lines[0])("SKU-B", 2, 10.0))
        result = receive_against_po(
            store, PO_ID, {SKU_A: 10, "SKU-B": 2}, "MAIN", DATE
        )
        self.assertEqual(result.status, "received")
        self.assertEqual(store.products["SKU-B"].quantity, 2)


if __name__ == "__main__":
    unittest.main()
