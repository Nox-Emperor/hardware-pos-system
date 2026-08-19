import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey, CheckConstraint, JSON
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import declarative_base, relationship

# Instantiate the declarative base class
Base = declarative_base()


class Product(Base):
    """The Catalog Ledger"""
    __tablename__ = 'products'

    product_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sku = Column(String(64), unique=True, nullable=False, index=True)
    nomenclature = Column(String(255), nullable=False)
    unit_of_measure = Column(String(32), nullable=False)

    # Financial Parameters (Continuous Variables)
    retail_price = Column(Numeric(18, 4), nullable=False)
    wholesale_price = Column(Numeric(18, 4), nullable=False)
    wholesale_threshold = Column(Numeric(18, 4), nullable=False)

    # Heterogeneous Properties
    specifications = Column(JSON().with_variant(JSONB, 'postgresql'), default=dict)

    # Python-level constraints mirroring database logic
    __table_args__ = (
        CheckConstraint('retail_price >= 0', name='chk_retail_price'),
        CheckConstraint('wholesale_price >= 0', name='chk_wholesale_price'),
        CheckConstraint('wholesale_price <= retail_price', name='chk_wholesale_logic'),
        CheckConstraint('wholesale_threshold >= 0', name='chk_threshold'),
    )


class Inventory(Base):
    """The Mass Balance Ledger"""
    __tablename__ = 'inventory'

    inventory_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = Column(UUID(as_uuid=True), ForeignKey('products.product_id', ondelete='RESTRICT'), nullable=False,
                        index=True)
    location_id = Column(String(64), nullable=False, default='MAIN_WAREHOUSE')

    # System State Variable
    stock_quantity = Column(Numeric(18, 4), nullable=False, default=0.0000)
    last_audited = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Establish bidirectional relationship
    product = relationship("Product", backref="inventory_records")

    __table_args__ = (
        CheckConstraint('stock_quantity >= 0', name='chk_stock_positive'),
    )


class TransactionLog(Base):
    """The Macroscopic Transaction Event"""
    __tablename__ = 'transaction_log'

    transaction_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    terminal_id = Column(String(64), nullable=False)
    cashier_id = Column(UUID(as_uuid=True), nullable=False)

    transaction_timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    total_revenue = Column(Numeric(18, 4), nullable=False)
    total_tax = Column(Numeric(18, 4), nullable=False, default=0.0000)

    sync_status = Column(String(32), default='PENDING', index=True)

    __table_args__ = (
        CheckConstraint('total_revenue >= 0', name='chk_total_revenue'),
    )


class TransactionLine(Base):
    """The Microscopic Unit Operations (Flux)"""
    __tablename__ = 'transaction_lines'

    line_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey('transaction_log.transaction_id', ondelete='CASCADE'),
                            nullable=False)
    product_id = Column(UUID(as_uuid=True), ForeignKey('products.product_id', ondelete='RESTRICT'), nullable=False)

    quantity_sold = Column(Numeric(18, 4), nullable=False)
    applied_unit_price = Column(Numeric(18, 4), nullable=False)

    # Relationships
    transaction = relationship("TransactionLog", backref="lines")
    product = relationship("Product")

    __table_args__ = (
        CheckConstraint('quantity_sold > 0', name='chk_quantity_sold'),
        CheckConstraint('applied_unit_price >= 0', name='chk_applied_price'),
    )