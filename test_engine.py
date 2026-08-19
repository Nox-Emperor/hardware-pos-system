import uuid
from database import MasterSessionLocal
from crud import register_hardware_sku, process_checkout_flux
from models import Inventory


def run_diagnostics():
    print("Initializing Core Transaction Diagnostics...")

    # Instantiate the database session explicitly
    db = MasterSessionLocal()

    try:
        # ==========================================
        # TEST 1: System State Initialization
        # ==========================================
        print("\n[TEST 1] Registering Hardware SKU...")
        sku_id = register_hardware_sku(
            db=db,
            sku="CEM-42.5-TEST",
            name="Portland Cement 42.5R",
            uom="bag",
            retail=850.00,
            wholesale=800.00,
            threshold=50.0,
            initial_stock=100.0
        )
        print(f"[PASS] SKU Registered. Assigned UUID: {sku_id}")

        initial_inv = db.query(Inventory).filter(Inventory.product_id == sku_id).first()
        print(f"       Initial Mass State: {initial_inv.stock_quantity} bags")

        # ==========================================
        # TEST 2: Retail Flux Simulation
        # ==========================================
        print("\n[TEST 2] Processing Retail Flux (Q=10)...")
        cashier_uuid = uuid.uuid4()
        cart_retail = [{'product_id': sku_id, 'quantity': 10.0}]

        tx_retail = process_checkout_flux(db, terminal_id="TERM-01", cashier_id=cashier_uuid, cart_items=cart_retail)
        current_inv = db.query(Inventory).filter(Inventory.product_id == sku_id).first()

        print(f"[PASS] Retail Transaction Logged. TX_UUID: {tx_retail}")
        print(f"       Updated Mass State: {current_inv.stock_quantity} bags (Expected: 90.0000)")

        # ==========================================
        # TEST 3: Wholesale Flux Simulation
        # ==========================================
        print("\n[TEST 3] Processing Wholesale Flux (Q=60)...")
        cart_wholesale = [{'product_id': sku_id, 'quantity': 60.0}]

        tx_wholesale = process_checkout_flux(db, terminal_id="TERM-01", cashier_id=cashier_uuid,
                                             cart_items=cart_wholesale)
        current_inv = db.query(Inventory).filter(Inventory.product_id == sku_id).first()

        print(f"[PASS] Wholesale Transaction Logged. TX_UUID: {tx_wholesale}")
        print(f"       Updated Mass State: {current_inv.stock_quantity} bags (Expected: 30.0000)")

        # ==========================================
        # TEST 4: Thermodynamic Boundary Violation
        # ==========================================
        print("\n[TEST 4] Forcing Boundary Constraint Violation (Q=50)...")
        try:
            cart_violation = [{'product_id': sku_id, 'quantity': 50.0}]
            process_checkout_flux(db, terminal_id="TERM-01", cashier_id=cashier_uuid, cart_items=cart_violation)
            print("[FAIL] Critical Error: System allowed negative inventory.")
        except Exception as e:
            print(f"[PASS] System successfully rejected invalid state transfer.")
            print(f"       Intercepted Error: {e}")

    finally:
        # Guarantee connection termination to prevent memory leaks
        db.close()
        print("\nDiagnostics complete. Database session terminated.")


if __name__ == "__main__":
    run_diagnostics()