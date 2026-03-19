from datetime import datetime
import sqlalchemy as sa
from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    Table,
    Text,
    JSON,
    Boolean,
)
from sqlalchemy.orm import relationship
from .database import Base

employee_services = Table(
    "employee_services",
    Base.metadata,
    Column("employee_id", Integer, ForeignKey("employees.id", ondelete="CASCADE")),
    Column("service_id", Integer, ForeignKey("services.id", ondelete="CASCADE")),
)


class EmployeeModel(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    photo_file_id = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    telegram_id = Column(BigInteger, nullable=True, unique=True)
    metadata_ = Column("metadata", JSON, nullable=True, default=dict)

    services = relationship(
        "ServiceModel",
        secondary=employee_services,
        back_populates="employees",
    )


class ServiceModel(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    price = Column(Integer, nullable=True)

    employees = relationship(
        "EmployeeModel",
        secondary=employee_services,
        back_populates="services",
    )


class BookingModel(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    employee_id = Column(Integer, ForeignKey("employees.id", ondelete="CASCADE"))
    service_id = Column(Integer, ForeignKey("services.id", ondelete="CASCADE"))
    client_name = Column(String(255), nullable=False)
    client_phone = Column(String(50), nullable=False)
    client_telegram_id = Column(BigInteger, nullable=True)
    datetime = Column(DateTime, nullable=False)
    reminder_morning_sent_at = Column(DateTime, nullable=True)
    reminder_2h_sent_at = Column(DateTime, nullable=True)
    reminder_30m_sent_at = Column(DateTime, nullable=True)


class ShopSettingsModel(Base):
    __tablename__ = "shop_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    work_start = Column(String(5), nullable=False, default="09:00")
    work_end = Column(String(5), nullable=False, default="21:00")
    slot_step_minutes = Column(Integer, nullable=False, default=15)


class ManagerModel(Base):
    __tablename__ = "managers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(BigInteger, nullable=False, unique=True)
    created_at = Column(DateTime, server_default=sa.func.now())

    __table_args__ = ()


class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Integer, nullable=False)
    characteristics = Column(JSON, nullable=True, default=dict)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, server_default=sa.func.now())
    updated_at = Column(DateTime, server_default=sa.func.now(), onupdate=sa.func.now())

    photos = relationship("ProductPhotoModel", back_populates="product", order_by="ProductPhotoModel.sort_order")


class ProductPhotoModel(Base):
    __tablename__ = "product_photos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    file_id = Column(String(255), nullable=False)
    sort_order = Column(Integer, nullable=False, default=0)

    product = relationship("ProductModel", back_populates="photos")
