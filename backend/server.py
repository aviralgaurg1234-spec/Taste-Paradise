from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from enum import Enum

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    READY = "ready"
    SERVED = "served"
    CANCELLED = "cancelled"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    PARTIAL = "partial"

# Models
class RestaurantProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    address: str
    phone: str
    email: str
    gst_number: Optional[str] = None
    logo_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class RestaurantProfileCreate(BaseModel):
    name: str
    address: str
    phone: str
    email: str
    gst_number: Optional[str] = None
    logo_url: Optional[str] = None

class MenuCategory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MenuCategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class MenuItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    category_id: str
    price: float
    is_available: bool = True
    is_veg: bool = True
    prep_time: Optional[int] = None  # in minutes
    image_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class MenuItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category_id: str
    price: float
    is_veg: bool = True
    prep_time: Optional[int] = None
    image_url: Optional[str] = None

class OrderItem(BaseModel):
    menu_item_id: str
    menu_item_name: str
    quantity: int
    unit_price: float
    total_price: float
    special_instructions: Optional[str] = None

class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_number: str
    table_number: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    items: List[OrderItem]
    subtotal: float
    tax_amount: float
    total_amount: float
    status: OrderStatus = OrderStatus.PENDING
    payment_status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class OrderCreate(BaseModel):
    table_number: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    items: List[OrderItem]

class Invoice(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    bill_number: str
    order_id: str
    order_number: str
    restaurant_name: str
    restaurant_address: str
    restaurant_gst: Optional[str] = None
    customer_name: Optional[str] = None
    customer_phone: Optional[str] = None
    table_number: Optional[str] = None
    items: List[OrderItem]
    subtotal: float
    tax_amount: float
    total_amount: float
    payment_status: PaymentStatus = PaymentStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class InvoiceCreate(BaseModel):
    order_id: str

class KOTUpdate(BaseModel):
    status: str

class KOT(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str
    order_number: str
    table_number: Optional[str] = None
    items: List[OrderItem]
    status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
            elif isinstance(value, list):
                data[key] = [prepare_for_mongo(item) if isinstance(item, dict) else item for item in value]
            elif isinstance(value, dict):
                data[key] = prepare_for_mongo(value)
    return data

def parse_from_mongo(item):
    """Parse datetime strings back to datetime objects from MongoDB"""
    if isinstance(item, dict):
        for key, value in item.items():
            if isinstance(value, str) and key.endswith('_at'):
                try:
                    item[key] = datetime.fromisoformat(value)
                except:
                    pass
            elif isinstance(value, list):
                item[key] = [parse_from_mongo(sub_item) if isinstance(sub_item, dict) else sub_item for sub_item in value]
            elif isinstance(value, dict):
                item[key] = parse_from_mongo(value)
    return item

# Restaurant Profile endpoints
@api_router.post("/restaurant/profile", response_model=RestaurantProfile)
async def create_restaurant_profile(profile: RestaurantProfileCreate):
    profile_dict = profile.dict()
    profile_obj = RestaurantProfile(**profile_dict)
    profile_data = prepare_for_mongo(profile_obj.dict())
    await db.restaurant_profiles.insert_one(profile_data)
    return profile_obj

@api_router.get("/restaurant/profile", response_model=RestaurantProfile)
async def get_restaurant_profile():
    profile = await db.restaurant_profiles.find_one()
    if not profile:
        raise HTTPException(status_code=404, detail="Restaurant profile not found")
    profile = parse_from_mongo(profile)
    return RestaurantProfile(**profile)

@api_router.put("/restaurant/profile", response_model=RestaurantProfile)
async def update_restaurant_profile(profile: RestaurantProfileCreate):
    existing_profile = await db.restaurant_profiles.find_one()
    if not existing_profile:
        raise HTTPException(status_code=404, detail="Restaurant profile not found")
    
    profile_data = prepare_for_mongo(profile.dict())
    profile_data['updated_at'] = datetime.now(timezone.utc).isoformat()
    
    await db.restaurant_profiles.update_one(
        {"id": existing_profile["id"]},
        {"$set": profile_data}
    )
    
    updated_profile = await db.restaurant_profiles.find_one({"id": existing_profile["id"]})
    updated_profile = parse_from_mongo(updated_profile)
    return RestaurantProfile(**updated_profile)

# Menu Category endpoints
@api_router.post("/menu/categories", response_model=MenuCategory)
async def create_menu_category(category: MenuCategoryCreate):
    category_dict = category.dict()
    category_obj = MenuCategory(**category_dict)
    category_data = prepare_for_mongo(category_obj.dict())
    await db.menu_categories.insert_one(category_data)
    return category_obj

@api_router.get("/menu/categories", response_model=List[MenuCategory])
async def get_menu_categories(include_inactive: bool = False):
    query = {}
    if not include_inactive:
        query["is_active"] = True
    
    categories = await db.menu_categories.find(query).to_list(1000)
    return [MenuCategory(**parse_from_mongo(category)) for category in categories]

@api_router.get("/menu/categories/{category_id}", response_model=MenuCategory)
async def get_menu_category(category_id: str):
    category = await db.menu_categories.find_one({"id": category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    category = parse_from_mongo(category)
    return MenuCategory(**category)

@api_router.put("/menu/categories/{category_id}", response_model=MenuCategory)
async def update_menu_category(category_id: str, category: MenuCategoryCreate):
    # Verify category exists
    existing_category = await db.menu_categories.find_one({"id": category_id})
    if not existing_category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    category_data = prepare_for_mongo(category.dict())
    category_data['updated_at'] = datetime.now(timezone.utc).isoformat()
    
    await db.menu_categories.update_one(
        {"id": category_id},
        {"$set": category_data}
    )
    
    updated_category = await db.menu_categories.find_one({"id": category_id})
    updated_category = parse_from_mongo(updated_category)
    return MenuCategory(**updated_category)

@api_router.delete("/menu/categories/{category_id}")
async def delete_menu_category(category_id: str):
    # Verify category exists
    existing_category = await db.menu_categories.find_one({"id": category_id})
    if not existing_category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    # Check if category has menu items
    items_count = await db.menu_items.count_documents({"category_id": category_id, "is_available": True})
    if items_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete category with active menu items")
    
    # Soft delete by setting is_active to False
    await db.menu_categories.update_one(
        {"id": category_id},
        {"$set": {"is_active": False, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "Category deleted successfully"}

# Menu Item endpoints
@api_router.post("/menu/items", response_model=MenuItem)
async def create_menu_item(item: MenuItemCreate):
    # Verify category exists
    category = await db.menu_categories.find_one({"id": item.category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    item_dict = item.dict()
    item_obj = MenuItem(**item_dict)
    item_data = prepare_for_mongo(item_obj.dict())
    await db.menu_items.insert_one(item_data)
    return item_obj

@api_router.get("/menu/items", response_model=List[MenuItem])
async def get_menu_items(category_id: Optional[str] = None, include_unavailable: bool = False):
    query = {}
    if not include_unavailable:
        query["is_available"] = True
    if category_id:
        query["category_id"] = category_id
    
    items = await db.menu_items.find(query).to_list(1000)
    return [MenuItem(**parse_from_mongo(item)) for item in items]

@api_router.get("/menu/items/{item_id}", response_model=MenuItem)
async def get_menu_item(item_id: str):
    item = await db.menu_items.find_one({"id": item_id})
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    item = parse_from_mongo(item)
    return MenuItem(**item)

@api_router.put("/menu/items/{item_id}", response_model=MenuItem)
async def update_menu_item(item_id: str, item: MenuItemCreate):
    # Verify item exists
    existing_item = await db.menu_items.find_one({"id": item_id})
    if not existing_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    # Verify category exists
    category = await db.menu_categories.find_one({"id": item.category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    item_data = prepare_for_mongo(item.dict())
    item_data['updated_at'] = datetime.now(timezone.utc).isoformat()
    
    await db.menu_items.update_one(
        {"id": item_id},
        {"$set": item_data}
    )
    
    updated_item = await db.menu_items.find_one({"id": item_id})
    updated_item = parse_from_mongo(updated_item)
    return MenuItem(**updated_item)

@api_router.delete("/menu/items/{item_id}")
async def delete_menu_item(item_id: str):
    # Verify item exists
    existing_item = await db.menu_items.find_one({"id": item_id})
    if not existing_item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    # Soft delete by setting is_available to False
    await db.menu_items.update_one(
        {"id": item_id},
        {"$set": {"is_available": False, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "Menu item deleted successfully"}

# Order endpoints
@api_router.post("/orders", response_model=Order)
async def create_order(order: OrderCreate):
    # Generate order number
    order_count = await db.orders.count_documents({})
    order_number = f"ORD{str(order_count + 1).zfill(4)}"
    
    # Calculate totals
    subtotal = sum(item.total_price for item in order.items)
    tax_rate = 0.18  # 18% GST
    tax_amount = subtotal * tax_rate
    total_amount = subtotal + tax_amount
    
    order_dict = order.dict()
    order_obj = Order(
        **order_dict,
        order_number=order_number,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount
    )
    
    order_data = prepare_for_mongo(order_obj.dict())
    await db.orders.insert_one(order_data)
    
    # Create KOT
    kot_obj = KOT(
        order_id=order_obj.id,
        order_number=order_number,
        table_number=order.table_number,
        items=order.items
    )
    kot_data = prepare_for_mongo(kot_obj.dict())
    await db.kots.insert_one(kot_data)
    
    return order_obj

@api_router.get("/orders", response_model=List[Order])
async def get_orders(status: Optional[str] = None, limit: int = 50):
    query = {}
    if status:
        query["status"] = status
    
    orders = await db.orders.find(query).sort("created_at", -1).limit(limit).to_list(limit)
    return [Order(**parse_from_mongo(order)) for order in orders]

@api_router.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: str):
    order = await db.orders.find_one({"id": order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    order = parse_from_mongo(order)
    return Order(**order)

@api_router.put("/orders/{order_id}/status")
async def update_order_status(order_id: str, status: OrderStatus):
    order = await db.orders.find_one({"id": order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    update_data = {
        "status": status,
        "updated_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.orders.update_one(
        {"id": order_id},
        {"$set": update_data}
    )
    
    # Update corresponding KOT status
    kot_status_map = {
        OrderStatus.PENDING: "pending",
        OrderStatus.PREPARING: "preparing", 
        OrderStatus.READY: "ready",
        OrderStatus.SERVED: "completed",
        OrderStatus.CANCELLED: "cancelled"
    }
    
    await db.kots.update_one(
        {"order_id": order_id},
        {"$set": {"status": kot_status_map[status], "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "Order status updated successfully"}

# KOT endpoints
@api_router.get("/kots", response_model=List[KOT])
async def get_kots(status: Optional[str] = None):
    query = {}
    if status:
        query["status"] = status
    
    kots = await db.kots.find(query).sort("created_at", -1).to_list(1000)
    return [KOT(**parse_from_mongo(kot)) for kot in kots]

@api_router.get("/kots/{kot_id}", response_model=KOT)
async def get_kot(kot_id: str):
    kot = await db.kots.find_one({"id": kot_id})
    if not kot:
        raise HTTPException(status_code=404, detail="KOT not found")
    kot = parse_from_mongo(kot)
    return KOT(**kot)

@api_router.put("/kots/{kot_id}/status")
async def update_kot_status(kot_id: str, kot_update: KOTUpdate):
    kot = await db.kots.find_one({"id": kot_id})
    if not kot:
        raise HTTPException(status_code=404, detail="KOT not found")
    
    await db.kots.update_one(
        {"id": kot_id},
        {"$set": {"status": kot_update.status, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "KOT status updated successfully"}

# Invoice/Bill endpoints
@api_router.post("/invoices", response_model=Invoice)
async def generate_invoice(invoice_create: InvoiceCreate):
    # Get order details
    order = await db.orders.find_one({"id": invoice_create.order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Get restaurant profile
    restaurant = await db.restaurant_profiles.find_one()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant profile not found")
    
    # Check if invoice already exists
    existing_invoice = await db.invoices.find_one({"order_id": invoice_create.order_id})
    if existing_invoice:
        raise HTTPException(status_code=400, detail="Invoice already exists for this order")
    
    # Generate bill number
    invoice_count = await db.invoices.count_documents({})
    bill_number = f"BILL{str(invoice_count + 1).zfill(4)}"
    
    order_obj = parse_from_mongo(order)
    restaurant_obj = parse_from_mongo(restaurant)
    
    # Create invoice
    invoice_obj = Invoice(
        bill_number=bill_number,
        order_id=order_obj["id"],
        order_number=order_obj["order_number"],
        restaurant_name=restaurant_obj["name"],
        restaurant_address=restaurant_obj["address"],
        restaurant_gst=restaurant_obj.get("gst_number"),
        customer_name=order_obj.get("customer_name"),
        customer_phone=order_obj.get("customer_phone"),
        table_number=order_obj.get("table_number"),
        items=order_obj["items"],
        subtotal=order_obj["subtotal"],
        tax_amount=order_obj["tax_amount"],
        total_amount=order_obj["total_amount"],
        payment_status=order_obj["payment_status"]
    )
    
    invoice_data = prepare_for_mongo(invoice_obj.dict())
    await db.invoices.insert_one(invoice_data)
    
    return invoice_obj

@api_router.get("/invoices", response_model=List[Invoice])
async def get_invoices(limit: int = 50):
    invoices = await db.invoices.find().sort("created_at", -1).limit(limit).to_list(limit)
    return [Invoice(**parse_from_mongo(invoice)) for invoice in invoices]

@api_router.get("/invoices/{invoice_id}", response_model=Invoice)
async def get_invoice(invoice_id: str):
    invoice = await db.invoices.find_one({"id": invoice_id})
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice = parse_from_mongo(invoice)
    return Invoice(**invoice)

@api_router.get("/orders/{order_id}/invoice", response_model=Invoice)
async def get_order_invoice(order_id: str):
    invoice = await db.invoices.find_one({"order_id": order_id})
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found for this order")
    invoice = parse_from_mongo(invoice)
    return Invoice(**invoice)

@api_router.put("/invoices/{invoice_id}/payment-status")
async def update_invoice_payment_status(invoice_id: str, payment_status: PaymentStatus):
    invoice = await db.invoices.find_one({"id": invoice_id})
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    await db.invoices.update_one(
        {"id": invoice_id},
        {"$set": {"payment_status": payment_status, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    # Also update order payment status
    await db.orders.update_one(
        {"id": invoice["order_id"]},
        {"$set": {"payment_status": payment_status, "updated_at": datetime.now(timezone.utc).isoformat()}}
    )
    
    return {"message": "Payment status updated successfully"}

# Dashboard/Analytics endpoints
@api_router.get("/dashboard/stats")
async def get_dashboard_stats():
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Today's orders
    todays_orders = await db.orders.count_documents({
        "created_at": {"$gte": today.isoformat()}
    })
    
    # Today's cancelled orders
    todays_cancelled = await db.orders.count_documents({
        "created_at": {"$gte": today.isoformat()},
        "status": "cancelled"
    })
    
    # Today's revenue (excluding cancelled orders)
    pipeline = [
        {
            "$match": {
                "created_at": {"$gte": today.isoformat()},
                "status": {"$ne": "cancelled"}
            }
        },
        {"$group": {"_id": None, "total": {"$sum": "$total_amount"}}}
    ]
    revenue_result = await db.orders.aggregate(pipeline).to_list(1)
    todays_revenue = revenue_result[0]["total"] if revenue_result else 0
    
    # Pending orders
    pending_orders = await db.orders.count_documents({"status": "pending"})
    
    # Preparing orders
    preparing_orders = await db.orders.count_documents({"status": "preparing"})
    
    # Ready orders
    ready_orders = await db.orders.count_documents({"status": "ready"})
    
    # Active menu items
    active_menu_items = await db.menu_items.count_documents({"is_available": True})
    
    # Total invoices generated today
    todays_invoices = await db.invoices.count_documents({
        "created_at": {"$gte": today.isoformat()}
    })
    
    # Pending payments
    pending_payments = await db.invoices.count_documents({
        "payment_status": "pending"
    })
    
    return {
        "todays_orders": todays_orders,
        "todays_cancelled": todays_cancelled,
        "todays_revenue": todays_revenue,
        "pending_orders": pending_orders,
        "preparing_orders": preparing_orders,
        "ready_orders": ready_orders,
        "active_menu_items": active_menu_items,
        "todays_invoices": todays_invoices,
        "pending_payments": pending_payments
    }

# Initialize sample data
@api_router.post("/init/sample-data")
async def initialize_sample_data():
    # Check if data already exists
    existing_profile = await db.restaurant_profiles.find_one()
    if existing_profile:
        return {"message": "Sample data already exists"}
    
    # Create restaurant profile
    sample_profile = RestaurantProfile(
        name="Taste Paradise",
        address="123 Food Street, Gourmet City, GC 12345",
        phone="+91-9876543210",
        email="info@tasteparadise.com",
        gst_number="29ABCDE1234F1Z5"
    )
    await db.restaurant_profiles.insert_one(prepare_for_mongo(sample_profile.dict()))
    
    # Create menu categories
    categories = [
        MenuCategory(name="Starters", description="Appetizers and small plates"),
        MenuCategory(name="Main Course", description="Primary dishes and entrees"),
        MenuCategory(name="Beverages", description="Drinks and refreshments"),
        MenuCategory(name="Desserts", description="Sweet treats and desserts")
    ]
    
    category_data = [prepare_for_mongo(cat.dict()) for cat in categories]
    await db.menu_categories.insert_many(category_data)
    
    # Create menu items
    menu_items = [
        # Starters
        MenuItem(name="Paneer Tikka", description="Grilled cottage cheese cubes", category_id=categories[0].id, price=180.00, is_veg=True, prep_time=15),
        MenuItem(name="Chicken Wings", description="Spicy buffalo wings", category_id=categories[0].id, price=220.00, is_veg=False, prep_time=20),
        MenuItem(name="Veg Spring Rolls", description="Crispy vegetable rolls", category_id=categories[0].id, price=150.00, is_veg=True, prep_time=12),
        
        # Main Course
        MenuItem(name="Butter Chicken", description="Creamy tomato chicken curry", category_id=categories[1].id, price=320.00, is_veg=False, prep_time=25),
        MenuItem(name="Dal Tadka", description="Yellow lentils with spices", category_id=categories[1].id, price=180.00, is_veg=True, prep_time=20),
        MenuItem(name="Biryani Veg", description="Fragrant basmati rice with vegetables", category_id=categories[1].id, price=280.00, is_veg=True, prep_time=30),
        MenuItem(name="Biryani Chicken", description="Fragrant basmati rice with chicken", category_id=categories[1].id, price=350.00, is_veg=False, prep_time=35),
        
        # Beverages
        MenuItem(name="Fresh Lime Water", description="Refreshing lime drink", category_id=categories[2].id, price=60.00, is_veg=True, prep_time=5),
        MenuItem(name="Masala Chai", description="Spiced Indian tea", category_id=categories[2].id, price=40.00, is_veg=True, prep_time=8),
        MenuItem(name="Mango Lassi", description="Creamy mango yogurt drink", category_id=categories[2].id, price=80.00, is_veg=True, prep_time=5),
        
        # Desserts
        MenuItem(name="Gulab Jamun", description="Sweet milk dumplings in syrup", category_id=categories[3].id, price=120.00, is_veg=True, prep_time=10),
        MenuItem(name="Ice Cream", description="Vanilla ice cream scoop", category_id=categories[3].id, price=80.00, is_veg=True, prep_time=2)
    ]
    
    item_data = [prepare_for_mongo(item.dict()) for item in menu_items]
    await db.menu_items.insert_many(item_data)
    
    return {"message": "Sample data initialized successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()