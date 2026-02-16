"""Quotes router: CPQ simulate."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
from database import get_db
from schemas import QuoteRequest
from auth import get_current_user

router = APIRouter(prefix="/quotes", tags=["quotes"])


@router.post("/simulate")
def simulate_quote(
    quote_request: QuoteRequest,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """CPQ engine: calculate totals and apply discount rules."""
    subtotal = 0.0
    line_items = []
    product_ids_in_cart = []

    for item in quote_request.items:
        product = (
            db.query(models.Product)
            .filter(models.Product.id == item.product_id)
            .first()
        )
        if not product:
            raise HTTPException(
                status_code=404, detail=f"Product {item.product_id} not found"
            )

        line_total = product.price * item.quantity
        subtotal += line_total
        product_ids_in_cart.append(product.id)

        line_items.append({
            "product_name": product.name,
            "quantity": item.quantity,
            "unit_price": product.price,
            "line_total": line_total,
        })

    discount_amount = 0.0
    discount_reason = "No discount applied"

    if len(set(product_ids_in_cart)) >= 2:
        discount_amount = subtotal * 0.15
        discount_reason = "15% Multi-Product Suite Discount"

    total_qty = sum(item.quantity for item in quote_request.items)
    if total_qty >= 50:
        discount_amount += subtotal * 0.05
        discount_reason = (
            discount_reason + " + 5% Volume Discount"
            if discount_amount > 0
            else "5% Volume Discount"
        )

    return {
        "subtotal": subtotal,
        "discount_amount": discount_amount,
        "discount_reason": discount_reason,
        "final_total": subtotal - discount_amount,
        "line_items": line_items,
    }
