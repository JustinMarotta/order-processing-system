import re

"""
PROBLEM: Order Validation and Processing

You're building an order processing system for an e-commerce platform.
Each order contains multiple items with prices and quantities.

Requirements:
1. Validate orders (all prices > 0, quantities > 0, valid customer_id)
2. Calculate order totals with tax
3. Apply discount codes:
   - "SAVE10": 10% off orders over $50
   - "SAVE20": 20% off orders over $100
   - "FREESHIP": Free shipping (saves $10)
4. Flag suspicious orders (total > $10,000 or quantity of single item > 100)
5. Generate order summary statistics

Example Input:
{
    "order_id": "ORD-001",
    "customer_id": "CUST-123",
    "items": [
        {"name": "Widget", "price": 25.99, "quantity": 2},
        {"name": "Gadget", "price": 15.50, "quantity": 1}
    ],
    "discount_code": "SAVE10",
    "tax_rate": 0.13
}

Expected Output:
{
    "order_id": "ORD-001",
    "subtotal": 67.48,
    "discount": 6.75,
    "tax": 7.89,
    "shipping": 10.00,
    "total": 78.62,
    "is_suspicious": False,
    "validation_errors": []
}
"""


def validate_order(order):
    """
    Validate order data.
    Returns: (is_valid: bool, errors: list)
    """
    errors = []
    
    # Check required fields exist
    if "order_id" not in order:
        errors.append("Missing required field: order_id")
    if "customer_id" not in order or not order["customer_id"]:
        errors.append("Missing required field: customer_id")
    elif not re.match(r'^CUST-\d+$', order["customer_id"]):
        errors.append("Invalid customer_id format. Expected format: CUST-XXX")
    if "items" not in order:
        errors.append("Missing required field: items")
        return (False, errors)  # Can't continue without items
    if "tax_rate" not in order:
        errors.append("Missing required field: tax_rate")
    
    # Check items is not empty
    if len(order["items"]) == 0:
        errors.append("Order must contain at least one item")
    
    for item in order["items"]:
        # Check that all prices are postive
        if "price" not in item or item["price"] <= 0:
            errors.append("Item price must be greater than 0")
            break # Stop after first error (simple approach)
        # Check that all quantities are positive
        if "quantity" not in item or item["quantity"] <= 0:
            errors.append("Item quantity must be greater than 0")
            break

    # Return validation result
    if errors:
        return (False, errors)
    else:
        return (True, [])


def calculate_subtotal(items):
    """
    Calculate subtotal before discounts and tax.
    """
    # Sum the price of items
    # this requires for each item in items, multiplying the price by quantity, then summing across items
    
    subtotal = 0
    for item in items:
        subtotal += item["price"] * item["quantity"]
    
    return subtotal


def apply_discount(subtotal, discount_code):
    """
    Apply discount code and return discount amount.
    Returns 0 if code is invalid or conditions not met.
    """
    # Note: This function returns the DISCOUNT AMOUNT, not the new subtotal
    
    if discount_code == 'SAVE10' and subtotal > 50:
        return subtotal * 0.10  # 10% discount
    elif discount_code == 'SAVE20' and subtotal > 100:
        return subtotal * 0.20  # 20% discount
    elif discount_code == 'FREESHIP':
        return 10.0  # Flat $10 shipping discount
    else:
        return 0.0  # No discount (invalid code or conditions not met)


def calculate_tax(amount, tax_rate):
    """
    Calculate tax on the given amount.
    """
    tax = amount * tax_rate

    return tax


def is_suspicious_order(items, total):
    """
    Flag orders that might be fraudulent.
    Returns: (is_suspicious: bool, reason: str)
    """

    # Check if total exceeds. suspicious amount
    reasons = []
    if total > 10000:
        reasons.append("high total")
    # Check if any single item exceeds suspicious amount
    if any(item["quantity"] > 100 for item in items):
        reasons.append("high quantity")

    if reasons:
        return (True, ", ".join(reasons))
    return (False, "")


def process_order(order):
    """
    Main function to process an order.
    Returns order summary or error dict.
    """
    # First validate the order
    is_valid, errors = validate_order(order)

    if not is_valid:
        return {"validation_errors": errors}  # Return early

    # Calculate subtotal
    subtotal = calculate_subtotal(order["items"])

    # Calculate discount
    discount_code = order.get("discount_code")
    discount = apply_discount(subtotal, discount_code)

    new_subtotal = subtotal - discount

    if discount_code == "FREESHIP":
        shipping = 0.0
    else:
        shipping = 10.0

    # Calculate tax
    tax = calculate_tax(new_subtotal, order["tax_rate"])

    # Calculate final total

    total = new_subtotal + tax + shipping

    # Check if order suspicious
    is_suspicious, reason = is_suspicious_order(order["items"], total)

    # Generate order summary
    summary = {}

    summary["order_id"] = order["order_id"]
    summary["subtotal"] = subtotal
    summary["discount"] = discount
    summary["tax"] = tax
    summary["shipping"]= shipping
    summary["total"] = total
    summary["is_suspicious"] = is_suspicious
    summary["suspicious_reason"] = reason
    summary["validation_errors"] = errors

    return summary


# BONUS: Batch processing
def process_orders_batch(orders):
    """
    Process multiple orders and return summary statistics:
    - Total revenue
    - Average order value
    - Most common discount code
    - Number of suspicious orders
    """
    pass
