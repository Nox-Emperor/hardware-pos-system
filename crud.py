from sqlalchemy.orm import Session
from models import Product, Inventory, TransactionLog, TransactionLine
import uuid


def register_hardware_sku(db: Session, sku: str, name: str, uom: str, retail: float, wholesale: float, threshold: float,
                          initial_stock: float):
    """
    Injects a new physical asset into the master catalog and establishes its initial inventory state.
    """
    try:
        # 1. Define the physical parameters
        new_product = Product(
            sku=sku,
            nomenclature=name,
            unit_of_measure=uom,
            retail_price=retail,
            wholesale_price=wholesale,
            wholesale_threshold=threshold
        )
        db.add(new_product)
        db.flush()  # Commits to the session ledger to generate the UUID without locking the database

        # 2. Establish the initial mass balance
        new_inventory = Inventory(
            product_id=new_product.product_id,
            stock_quantity=initial_stock
        )
        db.add(new_inventory)

        db.commit()
        return new_product.product_id

    except Exception as e:
        db.rollback()
        raise RuntimeError(f"System constraint violation during SKU registration: {e}")


def process_checkout_flux(db: Session, terminal_id: str, cashier_id: uuid.UUID, cart_items: list):
    """
    Executes the transaction state change. Evaluates dynamic pricing and triggers the database inventory deduction.
    cart_items format: [{'product_id': UUID, 'quantity': float}]
    """
    try:
        # 1. Initialize the macroscopic event header
        transaction = TransactionLog(
            terminal_id=terminal_id,
            cashier_id=cashier_id,
            total_revenue=0.0000
        )
        db.add(transaction)
        db.flush()

        calculated_revenue = 0.0

        # 2. Process microscopic unit operations
        for item in cart_items:
            # Query the product state parameters
            product = db.query(Product).filter(Product.product_id == item['product_id']).first()
            if not product:
                raise ValueError(f"Constraint Failure: Product ID {item['product_id']} does not exist in the catalog.")

            q_sold = item['quantity']

            # Evaluate Step-Function Pricing Logic
            if q_sold >= product.wholesale_threshold:
                applied_price = product.wholesale_price
            else:
                applied_price = product.retail_price

            # Calculate flux revenue
            line_cost = float(applied_price) * float(q_sold)
            calculated_revenue += line_cost

            # Log the flux vector
            line = TransactionLine(
                transaction_id=transaction.transaction_id,
                product_id=product.product_id,
                quantity_sold=q_sold,
                applied_unit_price=applied_price
            )
            db.add(line)

        # 3. Finalize the state change
        transaction.total_revenue = calculated_revenue
        db.commit()
        # NOTE: This db.commit() instantaneously triggers the PostgreSQL PL/pgSQL trg_deduct_inventory() function.

        return transaction.transaction_id

    except Exception as e:
        db.rollback()
        raise RuntimeError(f"Transaction aborted. State rolled back. Reason: {e}")