import unittest
from order_processor import (
    validate_order,
    calculate_subtotal,
    apply_discount,
    calculate_tax,
    is_suspicious_order,
    process_order
)


class TestOrderProcessor(unittest.TestCase):
    
    def test_validate_order_success(self):
        """Test valid order passes validation"""
        order = {
            "order_id": "ORD-001",
            "customer_id": "CUST-123",
            "items": [{"name": "Widget", "price": 10.0, "quantity": 1}],
            "tax_rate": 0.13
        }
        is_valid, errors = validate_order(order)
        self.assertTrue(is_valid)
        self.assertEqual(len(errors), 0)
    
    def test_validate_order_negative_price(self):
        """Test order with negative price fails"""
        order = {
            "order_id": "ORD-001",
            "customer_id": "CUST-123",
            "items": [{"name": "Widget", "price": -10.0, "quantity": 1}],
            "tax_rate": 0.13
        }
        is_valid, errors = validate_order(order)
        self.assertFalse(is_valid)
        self.assertIn("price", errors[0].lower())
    
    def test_calculate_subtotal(self):
        """Test subtotal calculation"""
        items = [
            {"name": "Widget", "price": 25.99, "quantity": 2},
            {"name": "Gadget", "price": 15.50, "quantity": 1}
        ]
        subtotal = calculate_subtotal(items)
        self.assertAlmostEqual(subtotal, 67.48, places=2)
    
    def test_apply_discount_save10(self):
        """Test 10% discount on orders over $50"""
        discount = apply_discount(60.0, "SAVE10")
        self.assertAlmostEqual(discount, 6.0, places=2)
    
    def test_apply_discount_below_threshold(self):
        """Test no discount when below threshold"""
        discount = apply_discount(40.0, "SAVE10")
        self.assertEqual(discount, 0.0)
    
    def test_suspicious_order_high_total(self):
        """Test flagging orders over $10,000"""
        items = [{"name": "Expensive", "price": 5000, "quantity": 3}]
        is_suspicious, reason = is_suspicious_order(items, 15000)
        self.assertTrue(is_suspicious)
        self.assertIn("total", reason.lower())
    
    def test_suspicious_order_high_quantity(self):
        """Test flagging single item with quantity > 100"""
        items = [{"name": "Widget", "price": 10, "quantity": 150}]
        is_suspicious, reason = is_suspicious_order(items, 1500)
        self.assertTrue(is_suspicious)
        self.assertIn("quantity", reason.lower())
    
    def test_process_order_complete(self):
        """Test complete order processing"""
        order = {
            "order_id": "ORD-001",
            "customer_id": "CUST-123",
            "items": [
                {"name": "Widget", "price": 25.99, "quantity": 2},
                {"name": "Gadget", "price": 15.50, "quantity": 1}
            ],
            "discount_code": "SAVE10",
            "tax_rate": 0.13
        }
        result = process_order(order)
        
        self.assertEqual(result["order_id"], "ORD-001")
        self.assertAlmostEqual(result["subtotal"], 67.48, places=2)
        self.assertGreater(result["discount"], 0)
        self.assertFalse(result["is_suspicious"])
    
    def test_validate_order_empty_items(self):
        """Test order with empty items list fails validation"""
        order = {
            "order_id": "ORD-002",
            "customer_id": "CUST-456",
            "items": [],  # Empty list
            "tax_rate": 0.13
        }
        is_valid, errors = validate_order(order)
        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)
        self.assertIn("item", errors[0].lower())
    
    def test_process_order_no_discount_code(self):
        """Test order processing without discount code"""
        order = {
            "order_id": "ORD-003",
            "customer_id": "CUST-789",
            "items": [
                {"name": "Widget", "price": 100.0, "quantity": 1}
            ],
            # No discount_code field
            "tax_rate": 0.10
        }
        result = process_order(order)
        
        self.assertEqual(result["order_id"], "ORD-003")
        self.assertEqual(result["subtotal"], 100.0)
        self.assertEqual(result["discount"], 0.0)  # No discount applied
        self.assertEqual(result["tax"], 10.0)  # 10% of 100
        self.assertEqual(result["shipping"], 10.0)
        self.assertEqual(result["total"], 120.0)  # 100 + 10 tax + 10 shipping
        self.assertFalse(result["is_suspicious"])


if __name__ == '__main__':
    unittest.main()
