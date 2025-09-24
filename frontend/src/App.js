import React, { useState, useEffect } from "react";
import "./App.css";
import { BrowserRouter, Routes, Route, Link, useLocation, Navigate } from "react-router-dom";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Dashboard Component
const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const response = await axios.get(`${API}/dashboard/stats`);
        setStats(response.data);
      } catch (error) {
        console.error('Error fetching dashboard stats:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
  }, []);

  if (loading) return <div className="p-8 text-center">Loading dashboard...</div>;

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto p-6">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Restaurant Dashboard</h1>
          <p className="text-gray-600">Welcome to Taste Paradise billing system</p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Today's Orders</p>
                <p className="text-3xl font-bold text-gray-900">{stats?.todays_orders || 0}</p>
                {stats?.todays_cancelled > 0 && (
                  <p className="text-sm text-red-600">{stats.todays_cancelled} cancelled</p>
                )}
              </div>
              <div className="bg-blue-100 p-3 rounded-full">
                <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"></path>
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Today's Revenue</p>
                <p className="text-3xl font-bold text-gray-900">₹{stats?.todays_revenue?.toFixed(2) || 0}</p>
                <p className="text-sm text-gray-500">{stats?.todays_invoices || 0} bills generated</p>
              </div>
              <div className="bg-green-100 p-3 rounded-full">
                <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1"></path>
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-orange-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Kitchen Status</p>
                <p className="text-lg font-bold text-gray-900">
                  {stats?.pending_orders || 0} Pending
                </p>
                <p className="text-sm text-gray-500">
                  {stats?.preparing_orders || 0} Preparing, {stats?.ready_orders || 0} Ready
                </p>
              </div>
              <div className="bg-orange-100 p-3 rounded-full">
                <svg className="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-500">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-600">Payments</p>
                <p className="text-3xl font-bold text-gray-900">{stats?.pending_payments || 0}</p>
                <p className="text-sm text-gray-500">pending payments</p>
              </div>
              <div className="bg-purple-100 p-3 rounded-full">
                <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17 9V7a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2m2 4h10a2 2 0 002-2v-6a2 2 0 00-2-2H9a2 2 0 00-2 2v6a2 2 0 002 2zm7-5a2 2 0 11-4 0 2 2 0 014 0z"></path>
                </svg>
              </div>
            </div>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Quick Actions</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Link to="/new-order" className="flex items-center p-4 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors">
              <div className="bg-blue-500 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4v16m8-8H4"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">New Order</h3>
                <p className="text-sm text-gray-600">Create a new order</p>
              </div>
            </Link>

            <Link to="/orders" className="flex items-center p-4 bg-green-50 rounded-lg hover:bg-green-100 transition-colors">
              <div className="bg-green-500 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">View Orders</h3>
                <p className="text-sm text-gray-600">Manage all orders</p>
              </div>
            </Link>

            <Link to="/invoices" className="flex items-center p-4 bg-teal-50 rounded-lg hover:bg-teal-100 transition-colors">
              <div className="bg-teal-500 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Generate Bills</h3>
                <p className="text-sm text-gray-600">Create invoices</p>
              </div>
            </Link>

            <Link to="/menu-management" className="flex items-center p-4 bg-purple-50 rounded-lg hover:bg-purple-100 transition-colors">
              <div className="bg-purple-500 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-semibold text-gray-900">Manage Menu</h3>
                <p className="text-sm text-gray-600">Add & edit menu items</p>
              </div>
            </Link>
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-white rounded-lg shadow-md p-6 mt-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">Restaurant Management</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Link to="/new-order" className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
              <div className="bg-blue-100 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 4v16m8-8H4"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-medium text-gray-900">Take New Order</h3>
                <p className="text-sm text-gray-600">Start billing process</p>
              </div>
            </Link>

            <Link to="/menu-management" className="flex items-center p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
              <div className="bg-purple-100 p-3 rounded-full mr-4">
                <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z"></path>
                </svg>
              </div>
              <div>
                <h3 className="font-medium text-gray-900">Update Menu</h3>
                <p className="text-sm text-gray-600">Add new items & categories</p>
              </div>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

// New Order Component
const NewOrder = () => {
  const [categories, setCategories] = useState([]);
  const [menuItems, setMenuItems] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('');
  const [cart, setCart] = useState([]);
  const [orderDetails, setOrderDetails] = useState({
    table_number: '',
    customer_name: '',
    customer_phone: ''
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    fetchCategories();
    fetchMenuItems();
  }, []);

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${API}/menu/categories`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchMenuItems = async () => {
    try {
      const response = await axios.get(`${API}/menu/items`);
      setMenuItems(response.data);
    } catch (error) {
      console.error('Error fetching menu items:', error);
    }
  };

  const addToCart = (item) => {
    const existingItem = cart.find(cartItem => cartItem.menu_item_id === item.id);
    if (existingItem) {
      setCart(cart.map(cartItem =>
        cartItem.menu_item_id === item.id
          ? { ...cartItem, quantity: cartItem.quantity + 1, total_price: (cartItem.quantity + 1) * cartItem.unit_price }
          : cartItem
      ));
    } else {
      const newCartItem = {
        menu_item_id: item.id,
        menu_item_name: item.name,
        quantity: 1,
        unit_price: item.price,
        total_price: item.price,
        special_instructions: ''
      };
      setCart([...cart, newCartItem]);
    }
  };

  const updateQuantity = (itemId, quantity) => {
    if (quantity === 0) {
      setCart(cart.filter(item => item.menu_item_id !== itemId));
    } else {
      setCart(cart.map(item =>
        item.menu_item_id === itemId
          ? { ...item, quantity, total_price: quantity * item.unit_price }
          : item
      ));
    }
  };

  const subtotal = cart.reduce((sum, item) => sum + item.total_price, 0);
  const tax = subtotal * 0.18;
  const total = subtotal + tax;

  const submitOrder = async () => {
    if (cart.length === 0) {
      alert('Please add items to cart');
      return;
    }

    setLoading(true);
    try {
      const orderData = {
        ...orderDetails,
        items: cart
      };

      await axios.post(`${API}/orders`, orderData);
      alert('Order created successfully!');
      
      // Reset form
      setCart([]);
      setOrderDetails({ table_number: '', customer_name: '', customer_phone: '' });
    } catch (error) {
      console.error('Error creating order:', error);
      alert('Error creating order. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const filteredItems = selectedCategory 
    ? menuItems.filter(item => item.category_id === selectedCategory)
    : menuItems;

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">New Order</h1>
          <Link to="/" className="text-blue-600 hover:text-blue-800">← Back to Dashboard</Link>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Menu Items */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="mb-4">
                <h2 className="text-xl font-semibold mb-4">Menu Items</h2>
                <select 
                  value={selectedCategory} 
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="w-full p-2 border border-gray-300 rounded-lg"
                >
                  <option value="">All Categories</option>
                  {categories.map(category => (
                    <option key={category.id} value={category.id}>{category.name}</option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {filteredItems.map(item => (
                  <div key={item.id} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-semibold text-gray-900">{item.name}</h3>
                      <span className={`px-2 py-1 text-xs rounded ${item.is_veg ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {item.is_veg ? 'VEG' : 'NON-VEG'}
                      </span>
                    </div>
                    {item.description && <p className="text-sm text-gray-600 mb-2">{item.description}</p>}
                    <div className="flex justify-between items-center">
                      <span className="text-lg font-bold text-green-600">₹{item.price}</span>
                      <button 
                        onClick={() => addToCart(item)}
                        className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors"
                      >
                        Add to Cart
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-lg shadow-md p-6 sticky top-6">
              <h2 className="text-xl font-semibold mb-4">Order Details</h2>
              
              {/* Customer Details */}
              <div className="mb-4 space-y-3">
                <input
                  type="text"
                  placeholder="Table Number"
                  value={orderDetails.table_number}
                  onChange={(e) => setOrderDetails({...orderDetails, table_number: e.target.value})}
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
                <input
                  type="text"
                  placeholder="Customer Name (optional)"
                  value={orderDetails.customer_name}
                  onChange={(e) => setOrderDetails({...orderDetails, customer_name: e.target.value})}
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
                <input
                  type="tel"
                  placeholder="Phone Number (optional)"
                  value={orderDetails.customer_phone}
                  onChange={(e) => setOrderDetails({...orderDetails, customer_phone: e.target.value})}
                  className="w-full p-2 border border-gray-300 rounded-lg"
                />
              </div>

              {/* Cart Items */}
              <div className="mb-4">
                <h3 className="font-semibold mb-2">Cart Items</h3>
                {cart.length === 0 ? (
                  <p className="text-gray-600 text-sm">No items in cart</p>
                ) : (
                  <div className="space-y-2">
                    {cart.map(item => (
                      <div key={item.menu_item_id} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                        <div className="flex-1">
                          <p className="font-medium text-sm">{item.menu_item_name}</p>
                          <p className="text-xs text-gray-600">₹{item.unit_price} each</p>
                        </div>
                        <div className="flex items-center space-x-2">
                          <button 
                            onClick={() => updateQuantity(item.menu_item_id, item.quantity - 1)}
                            className="bg-red-100 text-red-600 w-6 h-6 rounded-full text-xs"
                          >
                            -
                          </button>
                          <span className="text-sm font-medium">{item.quantity}</span>
                          <button 
                            onClick={() => updateQuantity(item.menu_item_id, item.quantity + 1)}
                            className="bg-green-100 text-green-600 w-6 h-6 rounded-full text-xs"
                          >
                            +
                          </button>
                        </div>
                        <p className="text-sm font-semibold ml-2">₹{item.total_price.toFixed(2)}</p>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Order Summary */}
              {cart.length > 0 && (
                <div className="border-t pt-4 mb-4">
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span>Subtotal:</span>
                      <span>₹{subtotal.toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Tax (18%):</span>
                      <span>₹{tax.toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between font-bold text-lg border-t pt-2">
                      <span>Total:</span>
                      <span>₹{total.toFixed(2)}</span>
                    </div>
                  </div>
                </div>
              )}

              <button 
                onClick={submitOrder}
                disabled={loading || cart.length === 0}
                className="w-full bg-green-500 text-white py-3 rounded-lg font-semibold hover:bg-green-600 transition-colors disabled:bg-gray-300"
              >
                {loading ? 'Creating Order...' : 'Create Order'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

// Orders List Component
const OrdersList = () => {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchOrders();
  }, []);

  const fetchOrders = async () => {
    try {
      const response = await axios.get(`${API}/orders`);
      setOrders(response.data);
    } catch (error) {
      console.error('Error fetching orders:', error);
    } finally {
      setLoading(false);
    }
  };

  const updateOrderStatus = async (orderId, status) => {
    try {
      await axios.put(`${API}/orders/${orderId}/status?status=${status}`);
      fetchOrders(); // Refresh orders
    } catch (error) {
      console.error('Error updating order status:', error);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      pending: 'bg-yellow-100 text-yellow-800',
      preparing: 'bg-blue-100 text-blue-800',
      ready: 'bg-green-100 text-green-800',
      served: 'bg-gray-100 text-gray-800',
      cancelled: 'bg-red-100 text-red-800'
    };
    return colors[status] || 'bg-gray-100 text-gray-800';
  };

  if (loading) return <div className="p-8 text-center">Loading orders...</div>;

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Orders</h1>
          <Link to="/" className="text-blue-600 hover:text-blue-800">← Back to Dashboard</Link>
        </div>

        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6 border-b">
            <h2 className="text-xl font-semibold">All Orders</h2>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Order #</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Table</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Customer</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Items</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Total</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {orders.map(order => (
                  <tr key={order.id}>
                    <td className="px-6 py-4 whitespace-nowrap font-medium">{order.order_number}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{order.table_number || '-'}</td>
                    <td className="px-6 py-4 whitespace-nowrap">{order.customer_name || 'Walk-in'}</td>
                    <td className="px-6 py-4">
                      <div className="text-sm">
                        {order.items.slice(0, 2).map(item => (
                          <div key={item.menu_item_id}>{item.menu_item_name} x{item.quantity}</div>
                        ))}
                        {order.items.length > 2 && <div className="text-gray-500">+{order.items.length - 2} more</div>}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-semibold">₹{order.total_amount.toFixed(2)}</td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className={`px-2 py-1 text-xs rounded-full ${getStatusColor(order.status)}`}>
                        {order.status.toUpperCase()}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm">
                      {new Date(order.created_at).toLocaleString()}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <select
                        value={order.status}
                        onChange={(e) => updateOrderStatus(order.id, e.target.value)}
                        className="text-sm border border-gray-300 rounded px-2 py-1"
                      >
                        <option value="pending">Pending</option>
                        <option value="preparing">Preparing</option>
                        <option value="ready">Ready</option>
                        <option value="served">Served</option>
                        <option value="cancelled">Cancelled</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>

            {orders.length === 0 && (
              <div className="p-8 text-center text-gray-500">
                No orders found. <Link to="/new-order" className="text-blue-600 hover:text-blue-800">Create your first order</Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

// Menu Management Component
const MenuManagement = () => {
  const [categories, setCategories] = useState([]);
  const [menuItems, setMenuItems] = useState([]);
  const [showAddCategory, setShowAddCategory] = useState(false);
  const [showAddItem, setShowAddItem] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [editingItem, setEditingItem] = useState(null);
  const [loading, setLoading] = useState(false);

  const [categoryForm, setCategoryForm] = useState({ name: '', description: '' });
  const [itemForm, setItemForm] = useState({
    name: '', description: '', category_id: '', price: '', 
    is_veg: true, prep_time: '', image_url: ''
  });

  useEffect(() => {
    fetchCategories();
    fetchMenuItems();
  }, []);

  const fetchCategories = async () => {
    try {
      const response = await axios.get(`${API}/menu/categories?include_inactive=true`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchMenuItems = async () => {
    try {
      const response = await axios.get(`${API}/menu/items?include_unavailable=true`);
      setMenuItems(response.data);
    } catch (error) {
      console.error('Error fetching menu items:', error);
    }
  };

  const handleCategorySubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (editingCategory) {
        await axios.put(`${API}/menu/categories/${editingCategory.id}`, categoryForm);
        alert('Category updated successfully!');
      } else {
        await axios.post(`${API}/menu/categories`, categoryForm);
        alert('Category added successfully!');
      }
      setCategoryForm({ name: '', description: '' });
      setShowAddCategory(false);
      setEditingCategory(null);
      fetchCategories();
    } catch (error) {
      console.error('Error saving category:', error);
      alert('Error saving category. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleItemSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const itemData = {
        ...itemForm,
        price: parseFloat(itemForm.price),
        prep_time: itemForm.prep_time ? parseInt(itemForm.prep_time) : null
      };

      if (editingItem) {
        await axios.put(`${API}/menu/items/${editingItem.id}`, itemData);
        alert('Menu item updated successfully!');
      } else {
        await axios.post(`${API}/menu/items`, itemData);
        alert('Menu item added successfully!');
      }
      
      setItemForm({
        name: '', description: '', category_id: '', price: '', 
        is_veg: true, prep_time: '', image_url: ''
      });
      setShowAddItem(false);
      setEditingItem(null);
      fetchMenuItems();
    } catch (error) {
      console.error('Error saving menu item:', error);
      alert('Error saving menu item. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const deleteCategory = async (categoryId) => {
    if (window.confirm('Are you sure you want to delete this category?')) {
      try {
        await axios.delete(`${API}/menu/categories/${categoryId}`);
        alert('Category deleted successfully!');
        fetchCategories();
      } catch (error) {
        console.error('Error deleting category:', error);
        alert('Error deleting category. Make sure no menu items are using this category.');
      }
    }
  };

  const deleteItem = async (itemId) => {
    if (window.confirm('Are you sure you want to delete this menu item?')) {
      try {
        await axios.delete(`${API}/menu/items/${itemId}`);
        alert('Menu item deleted successfully!');
        fetchMenuItems();
      } catch (error) {
        console.error('Error deleting menu item:', error);
        alert('Error deleting menu item. Please try again.');
      }
    }
  };

  const startEditCategory = (category) => {
    setCategoryForm({ name: category.name, description: category.description || '' });
    setEditingCategory(category);
    setShowAddCategory(true);
  };

  const startEditItem = (item) => {
    setItemForm({
      name: item.name,
      description: item.description || '',
      category_id: item.category_id,
      price: item.price.toString(),
      is_veg: item.is_veg,
      prep_time: item.prep_time ? item.prep_time.toString() : '',
      image_url: item.image_url || ''
    });
    setEditingItem(item);
    setShowAddItem(true);
  };

  const cancelEdit = () => {
    setCategoryForm({ name: '', description: '' });
    setItemForm({
      name: '', description: '', category_id: '', price: '', 
      is_veg: true, prep_time: '', image_url: ''
    });
    setShowAddCategory(false);
    setShowAddItem(false);
    setEditingCategory(null);
    setEditingItem(null);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Menu Management</h1>
          <Link to="/" className="text-blue-600 hover:text-blue-800">← Back to Dashboard</Link>
        </div>

        {/* Categories Section */}
        <div className="bg-white rounded-lg shadow-md mb-8">
          <div className="p-6 border-b">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold">Categories</h2>
              <button
                onClick={() => setShowAddCategory(true)}
                className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors"
              >
                Add Category
              </button>
            </div>
          </div>

          {showAddCategory && (
            <div className="p-6 border-b bg-gray-50">
              <h3 className="text-lg font-medium mb-4">
                {editingCategory ? 'Edit Category' : 'Add New Category'}
              </h3>
              <form onSubmit={handleCategorySubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Category Name</label>
                  <input
                    type="text"
                    required
                    value={categoryForm.name}
                    onChange={(e) => setCategoryForm({...categoryForm, name: e.target.value})}
                    className="w-full p-2 border border-gray-300 rounded-lg"
                    placeholder="e.g., Appetizers, Main Course"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                  <textarea
                    value={categoryForm.description}
                    onChange={(e) => setCategoryForm({...categoryForm, description: e.target.value})}
                    className="w-full p-2 border border-gray-300 rounded-lg"
                    placeholder="Optional description"
                    rows="2"
                  />
                </div>
                <div className="flex space-x-3">
                  <button
                    type="submit"
                    disabled={loading}
                    className="bg-green-500 text-white px-4 py-2 rounded-lg hover:bg-green-600 transition-colors disabled:bg-gray-300"
                  >
                    {loading ? 'Saving...' : (editingCategory ? 'Update Category' : 'Add Category')}
                  </button>
                  <button
                    type="button"
                    onClick={cancelEdit}
                    className="bg-gray-300 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-400 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          )}

          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {categories.map(category => (
                <div key={category.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <h3 className="font-semibold text-gray-900">{category.name}</h3>
                    <span className={`px-2 py-1 text-xs rounded ${category.is_active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                      {category.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  {category.description && <p className="text-sm text-gray-600 mb-3">{category.description}</p>}
                  <div className="flex space-x-2">
                    <button 
                      onClick={() => startEditCategory(category)}
                      className="bg-blue-100 text-blue-700 px-3 py-1 rounded text-sm hover:bg-blue-200"
                    >
                      Edit
                    </button>
                    {category.is_active && (
                      <button 
                        onClick={() => deleteCategory(category.id)}
                        className="bg-red-100 text-red-700 px-3 py-1 rounded text-sm hover:bg-red-200"
                      >
                        Delete
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Menu Items Section */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="p-6 border-b">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold">Menu Items</h2>
              <button
                onClick={() => setShowAddItem(true)}
                className="bg-blue-500 text-white px-4 py-2 rounded-lg hover:bg-blue-600 transition-colors"
              >
                Add Menu Item
              </button>
            </div>
          </div>

          {showAddItem && (
            <div className="p-6 border-b bg-gray-50">
              <h3 className="text-lg font-medium mb-4">
                {editingItem ? 'Edit Menu Item' : 'Add New Menu Item'}
              </h3>
              <form onSubmit={handleItemSubmit} className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Item Name</label>
                    <input
                      type="text"
                      required
                      value={itemForm.name}
                      onChange={(e) => setItemForm({...itemForm, name: e.target.value})}
                      className="w-full p-2 border border-gray-300 rounded-lg"
                      placeholder="e.g., Butter Chicken"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
                    <select
                      required
                      value={itemForm.category_id}
                      onChange={(e) => setItemForm({...itemForm, category_id: e.target.value})}
                      className="w-full p-2 border border-gray-300 rounded-lg"
                    >
                      <option value="">Select Category</option>
                      {categories.filter(cat => cat.is_active).map(category => (
                        <option key={category.id} value={category.id}>{category.name}</option>
                      ))}
                    </select>
                  </div>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                  <textarea
                    value={itemForm.description}
                    onChange={(e) => setItemForm({...itemForm, description: e.target.value})}
                    className="w-full p-2 border border-gray-300 rounded-lg"
                    placeholder="Description of the dish"
                    rows="2"
                  />
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Price (₹)</label>
                    <input
                      type="number"
                      step="0.01"
                      required
                      value={itemForm.price}
                      onChange={(e) => setItemForm({...itemForm, price: e.target.value})}
                      className="w-full p-2 border border-gray-300 rounded-lg"
                      placeholder="0.00"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Prep Time (minutes)</label>
                    <input
                      type="number"
                      value={itemForm.prep_time}
                      onChange={(e) => setItemForm({...itemForm, prep_time: e.target.value})}
                      className="w-full p-2 border border-gray-300 rounded-lg"
                      placeholder="15"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Type</label>
                    <select
                      value={itemForm.is_veg}
                      onChange={(e) => setItemForm({...itemForm, is_veg: e.target.value === 'true'})}
                      className="w-full p-2 border border-gray-300 rounded-lg"
                    >
                      <option value={true}>Vegetarian</option>
                      <option value={false}>Non-Vegetarian</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Image URL (Optional)</label>
                  <input
                    type="url"
                    value={itemForm.image_url}
                    onChange={(e) => setItemForm({...itemForm, image_url: e.target.value})}
                    className="w-full p-2 border border-gray-300 rounded-lg"
                    placeholder="https://example.com/image.jpg"
                  />
                </div>

                <div className="flex space-x-3">
                  <button
                    type="submit"
                    disabled={loading}
                    className="bg-green-500 text-white px-4 py-2 rounded-lg hover:bg-green-600 transition-colors disabled:bg-gray-300"
                  >
                    {loading ? 'Saving...' : (editingItem ? 'Update Item' : 'Add Item')}
                  </button>
                  <button
                    type="button"
                    onClick={cancelEdit}
                    className="bg-gray-300 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-400 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </form>
            </div>
          )}

          <div className="p-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {menuItems.map(item => {
                const category = categories.find(cat => cat.id === item.category_id);
                return (
                  <div key={item.id} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <h3 className="font-semibold text-gray-900">{item.name}</h3>
                      <div className="flex space-x-2">
                        <span className={`px-2 py-1 text-xs rounded ${item.is_veg ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                          {item.is_veg ? 'VEG' : 'NON-VEG'}
                        </span>
                        <span className={`px-2 py-1 text-xs rounded ${item.is_available ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}`}>
                          {item.is_available ? 'Available' : 'Unavailable'}
                        </span>
                      </div>
                    </div>
                    
                    <p className="text-sm text-gray-600 mb-1">Category: {category?.name || 'Unknown'}</p>
                    {item.description && <p className="text-sm text-gray-600 mb-2">{item.description}</p>}
                    
                    <div className="flex justify-between items-center mb-3">
                      <span className="text-lg font-bold text-green-600">₹{item.price}</span>
                      {item.prep_time && <span className="text-sm text-gray-500">{item.prep_time} min</span>}
                    </div>
                    
                    <div className="flex space-x-2">
                      <button 
                        onClick={() => startEditItem(item)}
                        className="bg-blue-100 text-blue-700 px-3 py-1 rounded text-sm hover:bg-blue-200"
                      >
                        Edit
                      </button>
                      {item.is_available && (
                        <button 
                          onClick={() => deleteItem(item.id)}
                          className="bg-red-100 text-red-700 px-3 py-1 rounded text-sm hover:bg-red-200"
                        >
                          Delete
                        </button>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>

            {menuItems.length === 0 && (
              <div className="text-center py-8">
                <p className="text-gray-500">No menu items found. Add your first menu item above.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
const KOTsList = () => {
  const [kots, setKots] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchKots();
  }, []);

  const fetchKots = async () => {
    try {
      const response = await axios.get(`${API}/kots`);
      setKots(response.data);
    } catch (error) {
      console.error('Error fetching KOTs:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="p-8 text-center">Loading KOTs...</div>;

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Kitchen Order Tickets (KOTs)</h1>
          <Link to="/" className="text-blue-600 hover:text-blue-800">← Back to Dashboard</Link>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {kots.map(kot => (
            <div key={kot.id} className="bg-white rounded-lg shadow-md p-6 border-l-4 border-orange-500">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-lg font-semibold">Order #{kot.order_number}</h3>
                  <p className="text-sm text-gray-600">Table: {kot.table_number || 'Takeaway'}</p>
                  <p className="text-xs text-gray-500">{new Date(kot.created_at).toLocaleString()}</p>
                </div>
                <span className={`px-2 py-1 text-xs rounded-full ${kot.status === 'pending' ? 'bg-yellow-100 text-yellow-800' : 'bg-green-100 text-green-800'}`}>
                  {kot.status.toUpperCase()}
                </span>
              </div>

              <div className="space-y-2">
                <h4 className="font-medium text-gray-900">Items:</h4>
                {kot.items.map(item => (
                  <div key={item.menu_item_id} className="flex justify-between items-center p-2 bg-gray-50 rounded">
                    <div>
                      <p className="font-medium text-sm">{item.menu_item_name}</p>
                      {item.special_instructions && (
                        <p className="text-xs text-red-600">Note: {item.special_instructions}</p>
                      )}
                    </div>
                    <span className="text-sm font-semibold">x{item.quantity}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>

        {kots.length === 0 && (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <p className="text-gray-500">No KOTs found. <Link to="/new-order" className="text-blue-600 hover:text-blue-800">Create an order</Link> to see KOTs here.</p>
          </div>
        )}
      </div>
    </div>
  );
};

// Navigation Component
const Navigation = () => {
  const location = useLocation();
  
  const navItems = [
    { path: '/', label: 'Dashboard', icon: '🏠' },
    { path: '/new-order', label: 'New Order', icon: '➕' },
    { path: '/orders', label: 'Orders', icon: '📋' },
    { path: '/kots', label: 'Kitchen', icon: '🍳' },
    { path: '/menu-management', label: 'Menu', icon: '📝' },
  ];

  return (
    <nav className="bg-white shadow-sm border-b">
      <div className="max-w-7xl mx-auto px-6">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center">
            <h1 className="text-xl font-bold text-gray-900">Taste Paradise</h1>
          </div>
          <div className="flex space-x-1">
            {navItems.map(item => (
              <Link
                key={item.path}
                to={item.path}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  location.pathname === item.path
                    ? 'bg-blue-100 text-blue-700'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
                }`}
              >
                <span className="mr-2">{item.icon}</span>
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  );
};

// Initialize Sample Data Component
const InitializeSampleData = () => {
  const [isInitialized, setIsInitialized] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    checkIfInitialized();
  }, []);

  const checkIfInitialized = async () => {
    try {
      const response = await axios.get(`${API}/dashboard/stats`);
      // If we get stats successfully, assume data is initialized
      setIsInitialized(true);
    } catch (error) {
      console.log('Sample data might not be initialized');
    }
  };

  const initializeData = async () => {
    setLoading(true);
    try {
      await axios.post(`${API}/init/sample-data`);
      setIsInitialized(true);
      alert('Sample data initialized successfully!');
    } catch (error) {
      console.error('Error initializing sample data:', error);
      alert('Error initializing sample data. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (isInitialized) {
    return null; // Don't show anything if already initialized
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-8 max-w-md w-full mx-4">
        <h2 className="text-xl font-bold mb-4">Welcome to Taste Paradise!</h2>
        <p className="text-gray-600 mb-6">
          It looks like this is your first time here. Would you like to initialize sample restaurant data including menu items and categories?
        </p>
        <div className="flex space-x-4">
          <button
            onClick={initializeData}
            disabled={loading}
            className="flex-1 bg-blue-500 text-white py-2 px-4 rounded-lg hover:bg-blue-600 transition-colors disabled:bg-gray-300"
          >
            {loading ? 'Initializing...' : 'Initialize Sample Data'}
          </button>
          <button
            onClick={() => setIsInitialized(true)}
            className="flex-1 bg-gray-300 text-gray-700 py-2 px-4 rounded-lg hover:bg-gray-400 transition-colors"
          >
            Skip
          </button>
        </div>
      </div>
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Navigation />
        <InitializeSampleData />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/new-order" element={<NewOrder />} />
          <Route path="/orders" element={<OrdersList />} />
          <Route path="/kots" element={<KOTsList />} />
          <Route path="/menu-management" element={<MenuManagement />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;