"""
Shared product catalog and store roster.
~50 SKUs across 6 categories with realistic pricing.
"""

PRODUCT_CATALOG = [
    # Dairy
    {"sku": "SKU-10001", "name": "Organic Whole Milk 1L", "category": "Dairy", "subcategory": "Milk", "price": 4.99},
    {"sku": "SKU-10002", "name": "Greek Yogurt 500g", "category": "Dairy", "subcategory": "Yogurt", "price": 5.49},
    {"sku": "SKU-10003", "name": "Cheddar Cheese Block", "category": "Dairy", "subcategory": "Cheese", "price": 7.99},
    {"sku": "SKU-10004", "name": "Butter Unsalted 250g", "category": "Dairy", "subcategory": "Butter", "price": 4.29},
    {"sku": "SKU-10005", "name": "Cream Cheese 200g", "category": "Dairy", "subcategory": "Cheese", "price": 3.99},
    {"sku": "SKU-10006", "name": "Almond Milk 1L", "category": "Dairy", "subcategory": "Milk", "price": 5.49},
    {"sku": "SKU-10007", "name": "Mozzarella Shredded 300g", "category": "Dairy", "subcategory": "Cheese", "price": 6.29},
    {"sku": "SKU-10008", "name": "Org Milk 1L", "category": "Dairy", "subcategory": "Milk", "price": 4.99},  # intentional duplicate name variant

    # Beverages
    {"sku": "SKU-20001", "name": "Orange Juice 2L", "category": "Beverages", "subcategory": "Juice", "price": 6.99},
    {"sku": "SKU-20002", "name": "Sparkling Water 12pk", "category": "Beverages", "subcategory": "Water", "price": 8.99},
    {"sku": "SKU-20003", "name": "Cold Brew Coffee 1L", "category": "Beverages", "subcategory": "Coffee", "price": 9.99},
    {"sku": "SKU-20004", "name": "Green Tea Box 20ct", "category": "Beverages", "subcategory": "Tea", "price": 4.49},
    {"sku": "SKU-20005", "name": "Energy Drink 4pk", "category": "Beverages", "subcategory": "Energy", "price": 11.99},
    {"sku": "SKU-20006", "name": "Apple Juice 1L", "category": "Beverages", "subcategory": "Juice", "price": 5.49},
    {"sku": "SKU-20007", "name": "Coconut Water 500ml", "category": "Beverages", "subcategory": "Water", "price": 3.99},
    {"sku": "SKU-20008", "name": "Lemonade 2L", "category": "Beverages", "subcategory": "Juice", "price": 4.99},

    # Snacks
    {"sku": "SKU-30001", "name": "Trail Mix 400g", "category": "Snacks", "subcategory": "Nuts", "price": 8.99},
    {"sku": "SKU-30002", "name": "Potato Chips Sea Salt", "category": "Snacks", "subcategory": "Chips", "price": 4.49},
    {"sku": "SKU-30003", "name": "Granola Bars 6pk", "category": "Snacks", "subcategory": "Bars", "price": 5.99},
    {"sku": "SKU-30004", "name": "Dark Chocolate 200g", "category": "Snacks", "subcategory": "Chocolate", "price": 6.49},
    {"sku": "SKU-30005", "name": "Popcorn Butter 300g", "category": "Snacks", "subcategory": "Popcorn", "price": 3.99},
    {"sku": "SKU-30006", "name": "Pretzels 500g", "category": "Snacks", "subcategory": "Crackers", "price": 4.29},
    {"sku": "SKU-30007", "name": "Mixed Nuts 350g", "category": "Snacks", "subcategory": "Nuts", "price": 9.99},
    {"sku": "SKU-30008", "name": "Rice Crackers 200g", "category": "Snacks", "subcategory": "Crackers", "price": 3.49},

    # Footwear
    {"sku": "SKU-40001", "name": "Running Shoes - Blue", "category": "Footwear", "subcategory": "Athletic", "price": 89.99},
    {"sku": "SKU-40002", "name": "Casual Sneakers White", "category": "Footwear", "subcategory": "Casual", "price": 64.99},
    {"sku": "SKU-40003", "name": "Hiking Boots Brown", "category": "Footwear", "subcategory": "Outdoor", "price": 129.99},
    {"sku": "SKU-40004", "name": "Sandals Black", "category": "Footwear", "subcategory": "Casual", "price": 34.99},
    {"sku": "SKU-40005", "name": "Winter Boots Insulated", "category": "Footwear", "subcategory": "Outdoor", "price": 149.99},
    {"sku": "SKU-40006", "name": "Running Shoes - Red", "category": "Footwear", "subcategory": "Athletic", "price": 94.99},
    {"sku": "SKU-40007", "name": "Slip-on Loafers", "category": "Footwear", "subcategory": "Casual", "price": 54.99},
    {"sku": "SKU-40008", "name": "Basketball Shoes", "category": "Footwear", "subcategory": "Athletic", "price": 119.99},

    # Electronics
    {"sku": "SKU-50001", "name": "Wireless Earbuds", "category": "Electronics", "subcategory": "Audio", "price": 49.99},
    {"sku": "SKU-50002", "name": "Phone Charger USB-C", "category": "Electronics", "subcategory": "Accessories", "price": 19.99},
    {"sku": "SKU-50003", "name": "Bluetooth Speaker", "category": "Electronics", "subcategory": "Audio", "price": 79.99},
    {"sku": "SKU-50004", "name": "Laptop Stand Aluminum", "category": "Electronics", "subcategory": "Accessories", "price": 44.99},
    {"sku": "SKU-50005", "name": "Wireless Mouse", "category": "Electronics", "subcategory": "Peripherals", "price": 29.99},
    {"sku": "SKU-50006", "name": "USB Hub 7-Port", "category": "Electronics", "subcategory": "Accessories", "price": 24.99},
    {"sku": "SKU-50007", "name": "Webcam HD 1080p", "category": "Electronics", "subcategory": "Peripherals", "price": 59.99},
    {"sku": "SKU-50008", "name": "Power Bank 10000mAh", "category": "Electronics", "subcategory": "Accessories", "price": 34.99},

    # Clothing
    {"sku": "SKU-60001", "name": "Cotton T-Shirt Black", "category": "Clothing", "subcategory": "Tops", "price": 24.99},
    {"sku": "SKU-60002", "name": "Denim Jeans Slim", "category": "Clothing", "subcategory": "Bottoms", "price": 59.99},
    {"sku": "SKU-60003", "name": "Hoodie Grey", "category": "Clothing", "subcategory": "Outerwear", "price": 44.99},
    {"sku": "SKU-60004", "name": "Winter Jacket Navy", "category": "Clothing", "subcategory": "Outerwear", "price": 129.99},
    {"sku": "SKU-60005", "name": "Polo Shirt White", "category": "Clothing", "subcategory": "Tops", "price": 34.99},
    {"sku": "SKU-60006", "name": "Jogger Pants", "category": "Clothing", "subcategory": "Bottoms", "price": 39.99},
    {"sku": "SKU-60007", "name": "Wool Scarf", "category": "Clothing", "subcategory": "Accessories", "price": 29.99},
    {"sku": "SKU-60008", "name": "Baseball Cap", "category": "Clothing", "subcategory": "Accessories", "price": 19.99},
]

# Top 20% SKUs that drive 80% of volume (Pareto)
HIGH_VOLUME_SKUS = [
    "SKU-10001", "SKU-10002", "SKU-20001", "SKU-20002",
    "SKU-30001", "SKU-30002", "SKU-50001", "SKU-50002",
    "SKU-60001", "SKU-60002",
]

STORES = [
    {"store_id": "STR-001", "name": "Downtown Toronto", "region": "GTA"},
    {"store_id": "STR-002", "name": "Scarborough East", "region": "GTA"},
    {"store_id": "STR-003", "name": "Mississauga West", "region": "GTA"},
    {"store_id": "STR-004", "name": "North York Central", "region": "GTA"},
    {"store_id": "STR-005", "name": "Brampton South", "region": "GTA"},
]

WAREHOUSES = [
    {"warehouse_id": "WH-EAST-01", "name": "Eastern Distribution Center"},
    {"warehouse_id": "WH-WEST-01", "name": "Western Distribution Center"},
    {"warehouse_id": "WH-CENTRAL-01", "name": "Central Fulfillment Hub"},
]

PAYMENT_METHODS = ["credit_card", "debit_card", "cash", "mobile_pay"]

ORDER_STATUSES = ["pending", "shipped", "delivered", "cancelled"]

RETURN_REASON_TEXTS = [
    # sizing_issue
    "Too small, the size chart was completely wrong",
    "Way too large, I ordered my usual size but it's huge",
    "Doesn't fit at all, sizing runs very small",
    "The medium fits like an extra large",
    "Shoes are too narrow, can't even get my foot in",
    "Length is fine but way too tight around the waist",
    "Ordered based on size guide but it's completely off",
    "Kids size runs big, need to exchange for smaller",

    # damaged_in_shipping
    "Arrived with a big dent on the side of the box",
    "Package was completely crushed when it arrived",
    "Screen was cracked when I opened the box",
    "The item was broken inside, packaging was terrible",
    "Box was wet and the product inside was damaged",
    "One of the items was shattered, looks like it was dropped",
    "Received with scratches all over, clearly mishandled",
    "Corner of the product was chipped during shipping",

    # misleading_listing
    "Color looked completely different on the website, much darker in person",
    "The product is way smaller than the pictures suggest",
    "Material feels nothing like what was described, very cheap",
    "Photos showed a different shade of blue, this is almost grey",
    "Description said stainless steel but this feels like plastic",
    "Expected a matte finish but received glossy, not as shown",
    "The texture is nothing like the product images",
    "Advertised as premium quality but it's clearly low grade",

    # defective_product
    "Stopped working after two days of normal use",
    "Button broke off the first time I pressed it",
    "Zipper got stuck and now won't move at all",
    "The bluetooth keeps disconnecting every few minutes",
    "Battery doesn't hold charge for more than an hour",
    "Speaker makes a buzzing noise at any volume",
    "Touch screen is unresponsive in the bottom half",
    "Motor makes a grinding noise, clearly defective",

    # changed_mind
    "Just don't need it anymore, found something better",
    "Impulse purchase, didn't really think it through",
    "Changed my mind about the color, want a different one",
    "Found the same thing cheaper at another store",
    "Bought it for a gift but the person already has one",
    "No longer needed, my plans changed",
    "Decided to go with a different brand instead",
    "Was on sale so I bought it but realized I don't need it",
]

# Cities for shipping addresses
CITIES = [
    {"city": "Toronto", "state": "ON", "zip": "M5V 2T6"},
    {"city": "Mississauga", "state": "ON", "zip": "L5B 1E4"},
    {"city": "Brampton", "state": "ON", "zip": "L6T 3R5"},
    {"city": "Markham", "state": "ON", "zip": "L3R 4M9"},
    {"city": "Vaughan", "state": "ON", "zip": "L4K 5W4"},
    {"city": "Ottawa", "state": "ON", "zip": "K1A 0A6"},
    {"city": "Hamilton", "state": "ON", "zip": "L8P 1A1"},
    {"city": "London", "state": "ON", "zip": "N6A 3K7"},
    {"city": "Montreal", "state": "QC", "zip": "H2X 1Y4"},
    {"city": "Vancouver", "state": "BC", "zip": "V6B 1A1"},
]
