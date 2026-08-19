from sqlalchemy import text
from database import master_engine


def deploy_mass_balance_trigger():
    """Injects the PL/pgSQL mass balance controller into the master ledger."""

    trigger_sql = """
    -- 1. The Control Function
    CREATE OR REPLACE FUNCTION trg_deduct_inventory()
    RETURNS TRIGGER AS $$
    BEGIN
        UPDATE inventory
        SET 
            stock_quantity = stock_quantity - NEW.quantity_sold,
            last_audited = CURRENT_TIMESTAMP
        WHERE 
            product_id = NEW.product_id 
            AND location_id = 'MAIN_WAREHOUSE';

        IF NOT FOUND THEN
            RAISE EXCEPTION 'Critical Failure: Product ID % not found in MAIN_WAREHOUSE inventory.', NEW.product_id;
        END IF;

        RETURN NEW;
    END;
    $$ LANGUAGE plpgsql;

    -- 2. The Event Listener (Drop if exists to prevent duplication)
    DROP TRIGGER IF EXISTS after_transaction_line_insert ON transaction_lines;

    CREATE TRIGGER after_transaction_line_insert
    AFTER INSERT ON transaction_lines
    FOR EACH ROW
    EXECUTE FUNCTION trg_deduct_inventory();
    """

    print("Injecting thermodynamic constraints into the control volume...")
    try:
        with master_engine.begin() as connection:
            connection.execute(text(trigger_sql))
        print("[SUCCESS] Mass balance feedback loop activated.")
    except Exception as e:
        print(f"[CRITICAL FAILURE] Trigger injection aborted: {e}")


if __name__ == "__main__":
    deploy_mass_balance_trigger()