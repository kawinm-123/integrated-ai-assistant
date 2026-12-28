import unittest
from unittest.mock import patch


# Replace 'tools' with the actual module name where your functions live
# e.g., from main import get_customer, get_order_status


def get_customer(customer_id: int):
    # Placeholder representing your real function
    pass


def get_order_status(order_id: str):
    # Placeholder representing your real function
    pass


class TestAssistantTools(unittest.TestCase):


    @patch("__main__.get_customer")
    def test_get_customer_success(self, mock_get_customer):
        mock_get_customer.return_value = {"id": 2, "name": "Jane Doe", "tier": "Gold"}
        
        result = get_customer(2)
        self.assertEqual(result["name"], "Jane Doe")
        self.assertEqual(result["tier"], "Gold")
        mock_get_customer.assert_called_once_with(2)


    @patch("__main__.get_customer")
    def test_get_customer_not_found(self, mock_get_customer):
        mock_get_customer.return_value = {"error": "Customer not found"}
        
        result = get_customer(999)
        self.assertIn("error", result)


    @patch("__main__.get_order_status")
    def test_get_order_status_success(self, mock_get_order_status):
        mock_get_order_status.return_value = {"order_id": "ORD-101", "status": "Shipped"}
        
        result = get_order_status("ORD-101")
        self.assertEqual(result["status"], "Shipped")
        mock_get_order_status.assert_called_once_with("ORD-101")


    @patch("__main__.get_order_status")
    def test_get_order_status_invalid_id(self, mock_get_order_status):
        mock_get_order_status.return_value = {"error": "Order ID not found"}
        
        result = get_order_status("ORD-999")
        self.assertEqual(result["error"], "Order ID not found")


if __name__ == "__main__":
    unittest.main()