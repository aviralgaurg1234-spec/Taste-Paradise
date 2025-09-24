#!/usr/bin/env python3
"""
Backend API Testing Script for Restaurant Billing System
Tests all critical backend endpoints systematically
"""

import requests
import json
import sys
from datetime import datetime

# Get backend URL from environment
BACKEND_URL = "https://smartbill-hub-1.preview.emergentagent.com/api"

class RestaurantAPITester:
    def __init__(self):
        self.base_url = BACKEND_URL
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, success, message, response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response_data": response_data
        })
        
    def test_sample_data_initialization(self):
        """Test POST /api/init/sample-data"""
        print("\n=== Testing Sample Data Initialization ===")
        
        try:
            response = self.session.post(f"{self.base_url}/init/sample-data")
            
            if response.status_code == 200:
                data = response.json()
                self.log_test("Sample Data Init", True, f"Status: {response.status_code}, Message: {data.get('message', 'Success')}")
                return True
            else:
                self.log_test("Sample Data Init", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Sample Data Init", False, f"Exception: {str(e)}")
            return False
    
    def test_restaurant_profile(self):
        """Test GET /api/restaurant/profile"""
        print("\n=== Testing Restaurant Profile ===")
        
        try:
            response = self.session.get(f"{self.base_url}/restaurant/profile")
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['id', 'name', 'address', 'phone', 'email']
                
                missing_fields = [field for field in required_fields if field not in data]
                if missing_fields:
                    self.log_test("Restaurant Profile", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Verify sample data
                if data.get('name') == 'Taste Paradise':
                    self.log_test("Restaurant Profile", True, f"Profile loaded: {data['name']}")
                    return True
                else:
                    self.log_test("Restaurant Profile", False, f"Unexpected restaurant name: {data.get('name')}")
                    return False
                    
            else:
                self.log_test("Restaurant Profile", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Restaurant Profile", False, f"Exception: {str(e)}")
            return False
    
    def test_menu_categories(self):
        """Test GET /api/menu/categories"""
        print("\n=== Testing Menu Categories ===")
        
        try:
            response = self.session.get(f"{self.base_url}/menu/categories")
            
            if response.status_code == 200:
                data = response.json()
                
                if not isinstance(data, list):
                    self.log_test("Menu Categories", False, "Response is not a list")
                    return False
                
                expected_categories = ['Starters', 'Main Course', 'Beverages', 'Desserts']
                category_names = [cat.get('name') for cat in data]
                
                if len(data) == 4 and all(name in category_names for name in expected_categories):
                    self.log_test("Menu Categories", True, f"Found {len(data)} categories: {category_names}")
                    return data  # Return categories for use in other tests
                else:
                    self.log_test("Menu Categories", False, f"Expected 4 categories {expected_categories}, got {len(data)}: {category_names}")
                    return False
                    
            else:
                self.log_test("Menu Categories", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Menu Categories", False, f"Exception: {str(e)}")
            return False
    
    def test_menu_items(self):
        """Test GET /api/menu/items"""
        print("\n=== Testing Menu Items ===")
        
        try:
            response = self.session.get(f"{self.base_url}/menu/items")
            
            if response.status_code == 200:
                data = response.json()
                
                if not isinstance(data, list):
                    self.log_test("Menu Items", False, "Response is not a list")
                    return False
                
                if len(data) == 12:
                    # Verify some key items
                    item_names = [item.get('name') for item in data]
                    key_items = ['Butter Chicken', 'Paneer Tikka', 'Biryani Veg']
                    
                    found_items = [item for item in key_items if item in item_names]
                    if len(found_items) >= 2:
                        self.log_test("Menu Items", True, f"Found {len(data)} items including: {found_items}")
                        return data  # Return items for use in order tests
                    else:
                        self.log_test("Menu Items", False, f"Missing key items. Found: {item_names}")
                        return False
                else:
                    self.log_test("Menu Items", False, f"Expected 12 items, got {len(data)}")
                    return False
                    
            else:
                self.log_test("Menu Items", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Menu Items", False, f"Exception: {str(e)}")
            return False
    
    def test_order_creation(self, menu_items):
        """Test POST /api/orders"""
        print("\n=== Testing Order Creation ===")
        
        if not menu_items:
            self.log_test("Order Creation", False, "No menu items available for testing")
            return False
        
        try:
            # Create test order with 2 items
            butter_chicken = next((item for item in menu_items if item['name'] == 'Butter Chicken'), None)
            paneer_tikka = next((item for item in menu_items if item['name'] == 'Paneer Tikka'), None)
            
            if not butter_chicken or not paneer_tikka:
                self.log_test("Order Creation", False, "Required test items not found in menu")
                return False
            
            test_order = {
                "table_number": "T-05",
                "customer_name": "Rajesh Kumar",
                "customer_phone": "+91-9876543210",
                "items": [
                    {
                        "menu_item_id": butter_chicken['id'],
                        "menu_item_name": butter_chicken['name'],
                        "quantity": 2,
                        "unit_price": butter_chicken['price'],
                        "total_price": butter_chicken['price'] * 2
                    },
                    {
                        "menu_item_id": paneer_tikka['id'],
                        "menu_item_name": paneer_tikka['name'],
                        "quantity": 1,
                        "unit_price": paneer_tikka['price'],
                        "total_price": paneer_tikka['price'] * 1
                    }
                ]
            }
            
            response = self.session.post(f"{self.base_url}/orders", json=test_order)
            
            if response.status_code == 200:
                data = response.json()
                
                # Verify order structure
                required_fields = ['id', 'order_number', 'subtotal', 'tax_amount', 'total_amount', 'status']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Order Creation", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Verify calculations
                expected_subtotal = (butter_chicken['price'] * 2) + (paneer_tikka['price'] * 1)
                expected_tax = expected_subtotal * 0.18
                expected_total = expected_subtotal + expected_tax
                
                if (abs(data['subtotal'] - expected_subtotal) < 0.01 and 
                    abs(data['tax_amount'] - expected_tax) < 0.01 and
                    abs(data['total_amount'] - expected_total) < 0.01):
                    
                    self.log_test("Order Creation", True, 
                                f"Order {data['order_number']} created. Subtotal: ₹{data['subtotal']}, Tax: ₹{data['tax_amount']:.2f}, Total: ₹{data['total_amount']:.2f}")
                    return data  # Return order for further tests
                else:
                    self.log_test("Order Creation", False, 
                                f"Calculation error. Expected: ₹{expected_total:.2f}, Got: ₹{data['total_amount']:.2f}")
                    return False
                    
            else:
                self.log_test("Order Creation", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Order Creation", False, f"Exception: {str(e)}")
            return False
    
    def test_orders_list(self):
        """Test GET /api/orders"""
        print("\n=== Testing Orders List ===")
        
        try:
            response = self.session.get(f"{self.base_url}/orders")
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list) and len(data) > 0:
                    self.log_test("Orders List", True, f"Retrieved {len(data)} orders")
                    return True
                else:
                    self.log_test("Orders List", False, f"Expected list with orders, got: {type(data)} with {len(data) if isinstance(data, list) else 'N/A'} items")
                    return False
                    
            else:
                self.log_test("Orders List", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Orders List", False, f"Exception: {str(e)}")
            return False
    
    def test_kot_generation(self):
        """Test GET /api/kots"""
        print("\n=== Testing KOT Generation ===")
        
        try:
            response = self.session.get(f"{self.base_url}/kots")
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list) and len(data) > 0:
                    # Verify KOT structure
                    kot = data[0]
                    required_fields = ['id', 'order_id', 'order_number', 'items', 'status']
                    missing_fields = [field for field in required_fields if field not in kot]
                    
                    if missing_fields:
                        self.log_test("KOT Generation", False, f"Missing fields in KOT: {missing_fields}")
                        return False
                    
                    self.log_test("KOT Generation", True, f"Found {len(data)} KOTs. Latest: {kot['order_number']}")
                    return True
                else:
                    self.log_test("KOT Generation", False, f"Expected list with KOTs, got: {len(data) if isinstance(data, list) else 'N/A'} items")
                    return False
                    
            else:
                self.log_test("KOT Generation", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("KOT Generation", False, f"Exception: {str(e)}")
            return False
    
    def test_order_status_update(self, order):
        """Test PUT /api/orders/{order_id}/status"""
        print("\n=== Testing Order Status Update ===")
        
        if not order:
            self.log_test("Order Status Update", False, "No order available for testing")
            return False
        
        try:
            # Update order status to preparing
            response = self.session.put(f"{self.base_url}/orders/{order['id']}/status", 
                                      json="preparing",
                                      headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                # Verify the update by fetching the order
                get_response = self.session.get(f"{self.base_url}/orders/{order['id']}")
                
                if get_response.status_code == 200:
                    updated_order = get_response.json()
                    if updated_order.get('status') == 'preparing':
                        self.log_test("Order Status Update", True, f"Order {order['order_number']} status updated to 'preparing'")
                        return True
                    else:
                        self.log_test("Order Status Update", False, f"Status not updated. Expected: 'preparing', Got: {updated_order.get('status')}")
                        return False
                else:
                    self.log_test("Order Status Update", False, f"Failed to verify update: HTTP {get_response.status_code}")
                    return False
                    
            else:
                self.log_test("Order Status Update", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Order Status Update", False, f"Exception: {str(e)}")
            return False
    
    def test_dashboard_stats(self):
        """Test GET /api/dashboard/stats"""
        print("\n=== Testing Dashboard Stats ===")
        
        try:
            response = self.session.get(f"{self.base_url}/dashboard/stats")
            
            if response.status_code == 200:
                data = response.json()
                
                required_fields = ['todays_orders', 'todays_revenue', 'pending_orders', 'active_menu_items']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_test("Dashboard Stats", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Verify data types and reasonable values
                if (isinstance(data['todays_orders'], int) and data['todays_orders'] >= 0 and
                    isinstance(data['todays_revenue'], (int, float)) and data['todays_revenue'] >= 0 and
                    isinstance(data['pending_orders'], int) and data['pending_orders'] >= 0 and
                    isinstance(data['active_menu_items'], int) and data['active_menu_items'] >= 0):
                    
                    self.log_test("Dashboard Stats", True, 
                                f"Orders: {data['todays_orders']}, Revenue: ₹{data['todays_revenue']:.2f}, Pending: {data['pending_orders']}, Menu Items: {data['active_menu_items']}")
                    return True
                else:
                    self.log_test("Dashboard Stats", False, f"Invalid data types or values: {data}")
                    return False
                    
            else:
                self.log_test("Dashboard Stats", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Dashboard Stats", False, f"Exception: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all backend API tests in sequence"""
        print(f"🚀 Starting Backend API Tests for Restaurant Billing System")
        print(f"Backend URL: {self.base_url}")
        print("=" * 80)
        
        # Test sequence following the critical flow
        sample_data_ok = self.test_sample_data_initialization()
        profile_ok = self.test_restaurant_profile()
        categories_ok = self.test_menu_categories()
        menu_items = self.test_menu_items()
        
        # Order flow tests
        order = None
        if menu_items:
            order = self.test_order_creation(menu_items)
        
        orders_list_ok = self.test_orders_list()
        kot_ok = self.test_kot_generation()
        
        # Status update test
        if order:
            self.test_order_status_update(order)
        
        dashboard_ok = self.test_dashboard_stats()
        
        # Summary
        print("\n" + "=" * 80)
        print("🏁 TEST SUMMARY")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        
        print("\nDetailed Results:")
        for result in self.test_results:
            status = "✅" if result['success'] else "❌"
            print(f"{status} {result['test']}: {result['message']}")
        
        return passed == total

if __name__ == "__main__":
    tester = RestaurantAPITester()
    success = tester.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! Backend APIs are working correctly.")
        sys.exit(0)
    else:
        print("\n⚠️  Some tests failed. Check the details above.")
        sys.exit(1)