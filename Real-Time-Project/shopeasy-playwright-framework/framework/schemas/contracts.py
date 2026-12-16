"""JSON Schemas for ShopEasy API responses: the contract the UI and other clients rely on."""
MONEY = {"type": "number", "minimum": 0}

ERROR = {
    "type": "object", "required": ["error"],
    "properties": {"error": {"type": "object", "required": ["code", "message"],
                             "properties": {"code": {"type": "string"}, "message": {"type": "string"},
                                            "field": {"type": "string"}}}},
}

PRODUCT = {
    "type": "object",
    "required": ["id", "name", "category", "price", "stock", "in_stock", "description", "final_sale"],
    "properties": {
        "id": {"type": "integer"}, "name": {"type": "string", "minLength": 2},
        "category": {"enum": ["Electronics", "Books", "Home", "Clothing"]},
        "price": {"type": "number", "exclusiveMinimum": 0}, "stock": {"type": "integer", "minimum": 0},
        "in_stock": {"type": "boolean"}, "description": {"type": "string"}, "final_sale": {"type": "boolean"},
    },
}

PRODUCT_PAGE = {
    "type": "object", "required": ["items", "total", "page", "pages", "page_size"],
    "properties": {"items": {"type": "array", "items": PRODUCT, "maxItems": 8}, "total": {"type": "integer"},
                   "page": {"type": "integer"}, "pages": {"type": "integer"}, "page_size": {"const": 8}},
}

CART = {
    "type": "object",
    "required": ["items", "item_count", "subtotal", "coupon", "discount", "delivery", "delivery_fee", "total", "cod_available"],
    "properties": {
        "items": {"type": "array", "items": {
            "type": "object", "required": ["product_id", "name", "price", "quantity", "line_total"],
            "properties": {"quantity": {"type": "integer", "minimum": 1, "maximum": 10}}}},
        "subtotal": MONEY, "discount": MONEY, "delivery_fee": MONEY, "total": MONEY,
        "coupon": {"type": ["string", "null"]}, "delivery": {"enum": ["standard", "express"]},
    },
}

ORDER = {
    "type": "object",
    "required": ["number", "status", "subtotal", "discount", "delivery_fee", "total", "items", "shipping",
                 "payment_method", "created_at", "can_cancel", "can_return"],
    "properties": {
        "number": {"type": "string", "pattern": r"^SE-\d{5,}$"},
        "status": {"enum": ["Placed", "Shipped", "Delivered", "Cancelled", "Return requested"]},
        "payment_method": {"enum": ["upi", "card", "netbanking", "cod"]},
        "subtotal": MONEY, "discount": MONEY, "delivery_fee": MONEY, "total": MONEY,
        "items": {"type": "array", "minItems": 1},
        "shipping": {"type": "object", "required": ["full_name", "phone", "address", "city", "state", "pin"]},
    },
}
