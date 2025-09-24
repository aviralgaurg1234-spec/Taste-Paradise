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
            response = self.session.put(f"{self.base_url}/orders/{order['id']}/status?status=preparing")
            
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

    def test_menu_item_update(self, menu_items):
        """Test PUT /api/menu/items/{item_id} - Update existing menu item"""
        print("\n=== Testing Menu Item Update ===")
        
        if not menu_items:
            self.log_test("Menu Item Update", False, "No menu items available for testing")
            return False
        
        try:
            # Get first menu item to update
            test_item = menu_items[0]
            item_id = test_item['id']
            
            # Update data
            update_data = {
                "name": "Updated " + test_item['name'],
                "description": "Updated description for testing",
                "category_id": test_item['category_id'],
                "price": test_item['price'] + 50.0,  # Increase price by 50
                "is_veg": test_item['is_veg'],
                "prep_time": 25
            }
            
            response = self.session.put(f"{self.base_url}/menu/items/{item_id}", json=update_data)
            
            if response.status_code == 200:
                updated_item = response.json()
                
                # Verify updates
                if (updated_item['name'] == update_data['name'] and
                    updated_item['description'] == update_data['description'] and
                    abs(updated_item['price'] - update_data['price']) < 0.01 and
                    updated_item['prep_time'] == update_data['prep_time']):
                    
                    self.log_test("Menu Item Update", True, 
                                f"Updated item '{updated_item['name']}' - Price: ₹{updated_item['price']}, Prep time: {updated_item['prep_time']}min")
                    return updated_item
                else:
                    self.log_test("Menu Item Update", False, "Update data doesn't match response")
                    return False
            else:
                self.log_test("Menu Item Update", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Menu Item Update", False, f"Exception: {str(e)}")
            return False

    def test_menu_item_delete(self, menu_items):
        """Test DELETE /api/menu/items/{item_id} - Soft delete menu item"""
        print("\n=== Testing Menu Item Delete (Soft Delete) ===")
        
        if not menu_items or len(menu_items) < 2:
            self.log_test("Menu Item Delete", False, "Need at least 2 menu items for testing")
            return False
        
        try:
            # Get second menu item to delete
            test_item = menu_items[1]
            item_id = test_item['id']
            
            response = self.session.delete(f"{self.base_url}/menu/items/{item_id}")
            
            if response.status_code == 200:
                # Verify soft delete by checking item is not available
                get_response = self.session.get(f"{self.base_url}/menu/items/{item_id}")
                
                if get_response.status_code == 200:
                    deleted_item = get_response.json()
                    if deleted_item['is_available'] == False:
                        self.log_test("Menu Item Delete", True, 
                                    f"Item '{test_item['name']}' soft deleted (is_available=False)")
                        return deleted_item
                    else:
                        self.log_test("Menu Item Delete", False, "Item not marked as unavailable after delete")
                        return False
                else:
                    self.log_test("Menu Item Delete", False, f"Failed to verify delete: HTTP {get_response.status_code}")
                    return False
            else:
                self.log_test("Menu Item Delete", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Menu Item Delete", False, f"Exception: {str(e)}")
            return False

    def test_menu_items_with_filters(self):
        """Test GET /api/menu/items?include_unavailable=true - Get items including deleted ones"""
        print("\n=== Testing Menu Items with Filters ===")
        
        try:
            # Test without filter (should exclude unavailable)
            response_normal = self.session.get(f"{self.base_url}/menu/items")
            
            # Test with filter (should include unavailable)
            response_with_filter = self.session.get(f"{self.base_url}/menu/items?include_unavailable=true")
            
            if response_normal.status_code == 200 and response_with_filter.status_code == 200:
                normal_items = response_normal.json()
                filtered_items = response_with_filter.json()
                
                # Filtered should have more or equal items
                if len(filtered_items) >= len(normal_items):
                    # Check if filtered includes unavailable items
                    unavailable_items = [item for item in filtered_items if not item.get('is_available', True)]
                    
                    self.log_test("Menu Items with Filters", True, 
                                f"Normal: {len(normal_items)} items, With filter: {len(filtered_items)} items, Unavailable: {len(unavailable_items)}")
                    return True
                else:
                    self.log_test("Menu Items with Filters", False, 
                                f"Filter should return more items. Normal: {len(normal_items)}, Filtered: {len(filtered_items)}")
                    return False
            else:
                self.log_test("Menu Items with Filters", False, 
                            f"HTTP errors - Normal: {response_normal.status_code}, Filtered: {response_with_filter.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Menu Items with Filters", False, f"Exception: {str(e)}")
            return False

    def test_category_update(self, categories):
        """Test PUT /api/menu/categories/{category_id} - Update existing category"""
        print("\n=== Testing Category Update ===")
        
        if not categories:
            self.log_test("Category Update", False, "No categories available for testing")
            return False
        
        try:
            # Get first category to update
            test_category = categories[0]
            category_id = test_category['id']
            
            # Update data
            update_data = {
                "name": "Updated " + test_category['name'],
                "description": "Updated category description for testing"
            }
            
            response = self.session.put(f"{self.base_url}/menu/categories/{category_id}", json=update_data)
            
            if response.status_code == 200:
                updated_category = response.json()
                
                # Verify updates
                if (updated_category['name'] == update_data['name'] and
                    updated_category['description'] == update_data['description']):
                    
                    self.log_test("Category Update", True, 
                                f"Updated category '{updated_category['name']}' with new description")
                    return updated_category
                else:
                    self.log_test("Category Update", False, "Update data doesn't match response")
                    return False
            else:
                self.log_test("Category Update", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Category Update", False, f"Exception: {str(e)}")
            return False

    def test_category_delete_with_items(self, categories):
        """Test DELETE /api/menu/categories/{category_id} - Should fail if category has active items"""
        print("\n=== Testing Category Delete with Active Items ===")
        
        if not categories or len(categories) < 2:
            self.log_test("Category Delete with Items", False, "Need at least 2 categories for testing")
            return False
        
        try:
            # Try to delete a category that should have items (Main Course)
            main_course_cat = next((cat for cat in categories if 'Main Course' in cat['name']), None)
            if not main_course_cat:
                main_course_cat = categories[1]  # Fallback to second category
            
            category_id = main_course_cat['id']
            
            response = self.session.delete(f"{self.base_url}/menu/categories/{category_id}")
            
            # This should fail with 400 status
            if response.status_code == 400:
                error_data = response.json()
                if "Cannot delete category with active menu items" in error_data.get('detail', ''):
                    self.log_test("Category Delete with Items", True, 
                                f"Correctly prevented deletion of category '{main_course_cat['name']}' with active items")
                    return True
                else:
                    self.log_test("Category Delete with Items", False, f"Wrong error message: {error_data}")
                    return False
            else:
                self.log_test("Category Delete with Items", False, 
                            f"Expected HTTP 400, got {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("Category Delete with Items", False, f"Exception: {str(e)}")
            return False

    def test_categories_with_filters(self):
        """Test GET /api/menu/categories?include_inactive=true - Get categories including deleted ones"""
        print("\n=== Testing Categories with Filters ===")
        
        try:
            # Test without filter (should exclude inactive)
            response_normal = self.session.get(f"{self.base_url}/menu/categories")
            
            # Test with filter (should include inactive)
            response_with_filter = self.session.get(f"{self.base_url}/menu/categories?include_inactive=true")
            
            if response_normal.status_code == 200 and response_with_filter.status_code == 200:
                normal_categories = response_normal.json()
                filtered_categories = response_with_filter.json()
                
                # Filtered should have more or equal categories
                if len(filtered_categories) >= len(normal_categories):
                    # Check if filtered includes inactive categories
                    inactive_categories = [cat for cat in filtered_categories if not cat.get('is_active', True)]
                    
                    self.log_test("Categories with Filters", True, 
                                f"Normal: {len(normal_categories)} categories, With filter: {len(filtered_categories)} categories, Inactive: {len(inactive_categories)}")
                    return True
                else:
                    self.log_test("Categories with Filters", False, 
                                f"Filter should return more categories. Normal: {len(normal_categories)}, Filtered: {len(filtered_categories)}")
                    return False
            else:
                self.log_test("Categories with Filters", False, 
                            f"HTTP errors - Normal: {response_normal.status_code}, Filtered: {response_with_filter.status_code}")
                return False
                
        except Exception as e:
            self.log_test("Categories with Filters", False, f"Exception: {str(e)}")
            return False

    def test_create_new_menu_item(self, categories):
        """Test POST /api/menu/items - Create new menu item"""
        print("\n=== Testing New Menu Item Creation ===")
        
        if not categories:
            self.log_test("New Menu Item Creation", False, "No categories available for testing")
            return False
        
        try:
            # Create new menu item
            new_item_data = {
                "name": "Test Special Dish",
                "description": "A special dish created for testing purposes",
                "category_id": categories[0]['id'],
                "price": 299.00,
                "is_veg": True,
                "prep_time": 20
            }
            
            response = self.session.post(f"{self.base_url}/menu/items", json=new_item_data)
            
            if response.status_code == 200:
                created_item = response.json()
                
                # Verify creation
                if (created_item['name'] == new_item_data['name'] and
                    created_item['price'] == new_item_data['price'] and
                    created_item['category_id'] == new_item_data['category_id']):
                    
                    self.log_test("New Menu Item Creation", True, 
                                f"Created new item '{created_item['name']}' - Price: ₹{created_item['price']}")
                    return created_item
                else:
                    self.log_test("New Menu Item Creation", False, "Created item data doesn't match input")
                    return False
            else:
                self.log_test("New Menu Item Creation", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("New Menu Item Creation", False, f"Exception: {str(e)}")
            return False

    def test_create_new_category(self):
        """Test POST /api/menu/categories - Create new category"""
        print("\n=== Testing New Category Creation ===")
        
        try:
            # Create new category
            new_category_data = {
                "name": "Test Specials",
                "description": "Special items created for testing"
            }
            
            response = self.session.post(f"{self.base_url}/menu/categories", json=new_category_data)
            
            if response.status_code == 200:
                created_category = response.json()
                
                # Verify creation
                if (created_category['name'] == new_category_data['name'] and
                    created_category['description'] == new_category_data['description'] and
                    created_category['is_active'] == True):
                    
                    self.log_test("New Category Creation", True, 
                                f"Created new category '{created_category['name']}'")
                    return created_category
                else:
                    self.log_test("New Category Creation", False, "Created category data doesn't match input")
                    return False
            else:
                self.log_test("New Category Creation", False, f"HTTP {response.status_code}: {response.text}")
                return False
                
        except Exception as e:
            self.log_test("New Category Creation", False, f"Exception: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all backend API tests in sequence"""
        print(f"🚀 Starting Backend API Tests for Restaurant Billing System")
        print(f"Backend URL: {self.base_url}")
        print("=" * 80)
        
        # Test sequence following the critical flow
        sample_data_ok = self.test_sample_data_initialization()
        profile_ok = self.test_restaurant_profile()
        categories = self.test_menu_categories()
        menu_items = self.test_menu_items()
        
        # NEW MENU MANAGEMENT TESTS
        print("\n" + "=" * 50)
        print("🆕 TESTING NEW MENU MANAGEMENT APIs")
        print("=" * 50)
        
        # Test menu item operations
        if menu_items:
            updated_item = self.test_menu_item_update(menu_items)
            deleted_item = self.test_menu_item_delete(menu_items)
        
        # Test menu items with filters
        self.test_menu_items_with_filters()
        
        # Test category operations
        if categories:
            updated_category = self.test_category_update(categories)
            self.test_category_delete_with_items(categories)
        
        # Test categories with filters
        self.test_categories_with_filters()
        
        # Test creation of new items and categories
        new_category = self.test_create_new_category()
        if categories:
            new_item = self.test_create_new_menu_item(categories)
        
        print("\n" + "=" * 50)
        print("📊 CONTINUING WITH EXISTING TESTS")
        print("=" * 50)
        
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