import os
import random
import string
from datetime import datetime, timedelta
from sqlalchemy import insert
from database import engine, SessionLocal
import models
from passlib.context import CryptContext

# --- CONFIGURATION ---
NUM_USERS = 1000
NUM_PRODUCTS = 100
NUM_ORDERS = 100000 
BATCH_SIZE = 10000 

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def generate_random_string(length=8):
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def seed_data():
    db = SessionLocal()
    
    # 1. CRITICAL FIX: Check if Products exist, not Users!
    if db.query(models.Product).count() > 0:
        print("Database already contains products. Skipping seeder.")
        db.close()
        return

    print("Starting NimbusCloud Enterprise Big Data Seeder...")

    # 2. GENERATE PRODUCTS
    print("Generating Products...")
    base_products = [
        "Sales Cloud", "Service Cloud", "Marketing Cloud", "Commerce Cloud", 
        "Data Cloud", "Agentforce AI", "MuleSoft Integration", "Heroku Platform", 
        "Revenue Cloud CPQ", "Financial Services Cloud", "Health Cloud"
    ]
    tiers = ["Starter", "Professional", "Enterprise", "Unlimited"]
    
    products_data = []
    product_id_counter = 1
    
    for base in base_products:
        for tier in tiers:
            price = random.choice([25.0, 75.0, 150.0, 300.0]) if tier != "Unlimited" else random.choice([500.0, 1000.0])
            products_data.append({
                "id": product_id_counter,
                "name": f"Nimbus {base} - {tier} Edition",
                "description": f"Comprehensive {base} tools for {tier.lower()} business needs.",
                "price": price,
                "is_active": True
            })
            product_id_counter += 1
            
    db.execute(insert(models.Product), products_data)
    db.commit()

    # 3. GENERATE USERS: admin1@nimbuscloud.com .. admin1000@nimbuscloud.com, password: password123
    SEED_PASSWORD = "password123"
    print("Generating Users (admin1@nimbuscloud.com ... admin1000@nimbuscloud.com, password: password123)...")
    company_prefixes = ["Global", "Tech", "Apex", "Quantum", "Stellar", "Acme", "Nexus", "Pinnacle"]
    company_suffixes = ["Corp", "Solutions", "Technologies", "Logistics", "Enterprises", "LLC", "Inc"]
    default_hashed_pw = pwd_context.hash(SEED_PASSWORD)

    users_data = []
    for i in range(1, NUM_USERS + 1):
        comp_name = f"{random.choice(company_prefixes)} {random.choice(company_suffixes)}"
        users_data.append({
            "id": i,
            "name": f"Admin User {i}",
            "email": f"admin{i}@nimbuscloud.com",
            "company_name": comp_name,
            "hashed_password": default_hashed_pw,
        })
    db.execute(insert(models.User), users_data)
    db.commit()

    # 4. GENERATE MASSIVE QTC DATA
    print("Generating Orders, Invoices, and Payments...")
    product_prices = {p["id"]: p["price"] for p in products_data}
    
    order_id_counter = 1
    invoice_id_counter = 1
    payment_id_counter = 1
    
    for batch_start in range(0, NUM_ORDERS, BATCH_SIZE):
        orders_batch = []
        invoices_batch = []
        payments_batch = []
        
        for _ in range(BATCH_SIZE):
            user_id = random.randint(1, NUM_USERS)
            product_id = random.randint(1, len(products_data))
            qty = random.randint(1, 50) 
            
            created_date = datetime.utcnow() - timedelta(days=random.randint(1, 365))
            orders_batch.append({
                "id": order_id_counter,
                "user_id": user_id,
                "product_id": product_id,
                "quantity": qty,
                "status": "active",
                "created_at": created_date
            })
            
            amount = product_prices[product_id] * qty
            inv_status = "paid" if random.random() > 0.15 else "unpaid"
            
            invoices_batch.append({
                "id": invoice_id_counter,
                "order_id": order_id_counter,
                "amount_due": amount,
                "status": inv_status,
                "created_at": created_date + timedelta(days=1)
            })
            
            if inv_status == "paid":
                payments_batch.append({
                    "id": payment_id_counter,
                    "invoice_id": invoice_id_counter,
                    "stripe_transaction_id": f"ch_NIMBUS_{generate_random_string(12)}",
                    "amount_paid": amount,
                    "status": "successful",
                    "payment_date": created_date + timedelta(days=random.randint(2, 14))
                })
                payment_id_counter += 1
                
            order_id_counter += 1
            invoice_id_counter += 1
            
        db.execute(insert(models.Order), orders_batch)
        db.execute(insert(models.Invoice), invoices_batch)
        if payments_batch:
            db.execute(insert(models.Payment), payments_batch)
        db.commit()
        print(f"--> Processed {batch_start + BATCH_SIZE} / {NUM_ORDERS} orders...")

    print("✅ Big Data Seeding Complete!")
    db.close()

if __name__ == "__main__":
    seed_data()