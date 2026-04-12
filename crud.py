# crud.py
"""
CRUD module for SALES_db

Usage:
    from crud import (
        create_customer, get_customer_by_id, get_all_customers,
        update_customer, delete_customer,
        ... all other functions ...
    )

Author: ChatGPT
DB credentials: host="localhost", user="root", password="tishka45@SK", database="SALES_db"
"""

import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

# ---------- CONFIG ----------
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "tishka45@SK",
    "database": "SALES_db",
    "auth_plugin": "mysql_native_password",  # safe default; remove if not needed
}

# ---------- CONNECTION CONTEXT MANAGER ----------
@contextmanager
def get_connection():
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        yield conn
    except Error as e:
        raise RuntimeError(f"Database connection error: {e}")
    finally:
        if conn and conn.is_connected():
            conn.close()

def _execute(query: str, params: Optional[tuple] = None, fetch: bool = False) -> List[Dict[str, Any]]:
    """
    Execute a query and optionally fetch results.
    Returns list of dict rows when fetch=True else [].
    """
    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            if fetch:
                rows = cursor.fetchall()
                return rows
            else:
                conn.commit()
                return []
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"Database query error: {e}")
        finally:
            cursor.close()

# ---------- COMMON UTILITIES ----------
def _row_or_none(rows: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    return rows[0] if rows else None

# ---------- CUSTOMER ----------
def create_customer(customer_name: str, email: str = None, phone: str = None, city: str = None, join_date: str = None) -> int:
    """Insert a customer. Returns inserted CUSTOMER_ID."""
    query = """
    INSERT INTO CUSTOMER (CUSTOMER_NAME, EMAIL, PHONE, CITY, JOIN_DATE)
    VALUES (%s, %s, %s, %s, %s)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (customer_name, email, phone, city, join_date))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_customer error: {e}")
        finally:
            cursor.close()

def get_customer_by_id(customer_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM CUSTOMER WHERE CUSTOMER_ID = %s", (customer_id,), fetch=True)
    return _row_or_none(rows)

def get_all_customers() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM CUSTOMER ORDER BY CUSTOMER_ID", fetch=True)

def update_customer(customer_id: int, customer_name: str = None, email: str = None, phone: str = None, city: str = None, join_date: str = None) -> None:
    # Build dynamic update
    fields, params = [], []
    if customer_name is not None:
        fields.append("CUSTOMER_NAME = %s"); params.append(customer_name)
    if email is not None:
        fields.append("EMAIL = %s"); params.append(email)
    if phone is not None:
        fields.append("PHONE = %s"); params.append(phone)
    if city is not None:
        fields.append("CITY = %s"); params.append(city)
    if join_date is not None:
        fields.append("JOIN_DATE = %s"); params.append(join_date)

    if not fields:
        return

    params.append(customer_id)
    query = f"UPDATE CUSTOMER SET {', '.join(fields)} WHERE CUSTOMER_ID = %s"
    _execute(query, tuple(params))

def delete_customer(customer_id: int) -> None:
    _execute("DELETE FROM CUSTOMER WHERE CUSTOMER_ID = %s", (customer_id,))

# ---------- PRODUCT ----------
def create_product(product_name: str, category_id: int = None, unit_price: int = None, stock_quantity: int = None) -> int:
    query = """
    INSERT INTO PRODUCT (PRODUCT_NAME, CATEGORY_ID, UNIT_PRICE, STOCK_QUANTITY)
    VALUES (%s, %s, %s, %s)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (product_name, category_id, unit_price, stock_quantity))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_product error: {e}")
        finally:
            cursor.close()

def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM PRODUCT WHERE PRODUCT_ID = %s", (product_id,), fetch=True)
    return _row_or_none(rows)

def get_all_products() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM PRODUCT ORDER BY PRODUCT_ID", fetch=True)

def update_product(product_id: int, product_name: str = None, category_id: int = None, unit_price: int = None, stock_quantity: int = None) -> None:
    fields, params = [], []
    if product_name is not None:
        fields.append("PRODUCT_NAME = %s"); params.append(product_name)
    if category_id is not None:
        fields.append("CATEGORY_ID = %s"); params.append(category_id)
    if unit_price is not None:
        fields.append("UNIT_PRICE = %s"); params.append(unit_price)
    if stock_quantity is not None:
        fields.append("STOCK_QUANTITY = %s"); params.append(stock_quantity)

    if not fields:
        return
    params.append(product_id)
    query = f"UPDATE PRODUCT SET {', '.join(fields)} WHERE PRODUCT_ID = %s"
    _execute(query, tuple(params))

def delete_product(product_id: int) -> None:
    _execute("DELETE FROM PRODUCT WHERE PRODUCT_ID = %s", (product_id,))

# ---------- CATEGORY ----------
def create_category(category_name: str) -> int:
    query = "INSERT INTO CATEGORY (CATEGORY_NAME) VALUES (%s)"
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (category_name,))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_category error: {e}")
        finally:
            cursor.close()

def get_category_by_id(category_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM CATEGORY WHERE CATEGORY_ID = %s", (category_id,), fetch=True)
    return _row_or_none(rows)

def get_all_categories() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM CATEGORY ORDER BY CATEGORY_ID", fetch=True)

def update_category(category_id: int, category_name: str = None) -> None:
    if category_name is None:
        return
    _execute("UPDATE CATEGORY SET CATEGORY_NAME = %s WHERE CATEGORY_ID = %s", (category_name, category_id))

def delete_category(category_id: int) -> None:
    _execute("DELETE FROM CATEGORY WHERE CATEGORY_ID = %s", (category_id,))

# ---------- EMPLOYEE ----------
def create_employee(employee_name: str, position: str = None, email: str = None, phone: str = None, hire_date: str = None) -> int:
    query = """
    INSERT INTO EMPLOYEE (EMPLOYEE_NAME, POSITION, EMAIL, PHONE, HIRE_DATE)
    VALUES (%s, %s, %s, %s, %s)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (employee_name, position, email, phone, hire_date))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_employee error: {e}")
        finally:
            cursor.close()

def get_employee_by_id(employee_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM EMPLOYEE WHERE EMPLOYEE_ID = %s", (employee_id,), fetch=True)
    return _row_or_none(rows)

def get_all_employees() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM EMPLOYEE ORDER BY EMPLOYEE_ID", fetch=True)

def update_employee(employee_id: int, employee_name: str = None, position: str = None, email: str = None, phone: str = None, hire_date: str = None) -> None:
    fields, params = [], []
    if employee_name is not None:
        fields.append("EMPLOYEE_NAME = %s"); params.append(employee_name)
    if position is not None:
        fields.append("POSITION = %s"); params.append(position)
    if email is not None:
        fields.append("EMAIL = %s"); params.append(email)
    if phone is not None:
        fields.append("PHONE = %s"); params.append(phone)
    if hire_date is not None:
        fields.append("HIRE_DATE = %s"); params.append(hire_date)

    if not fields:
        return
    params.append(employee_id)
    query = f"UPDATE EMPLOYEE SET {', '.join(fields)} WHERE EMPLOYEE_ID = %s"
    _execute(query, tuple(params))

def delete_employee(employee_id: int) -> None:
    _execute("DELETE FROM EMPLOYEE WHERE EMPLOYEE_ID = %s", (employee_id,))

# ---------- ORDERS ----------
def create_order(customer_id: int = None, employee_id: int = None, order_date: str = None, total_amount: int = None) -> int:
    query = """
    INSERT INTO ORDERS (CUSTOMER_ID, EMPLOYEE_ID, ORDER_DATE, TOTAL_AMOUNT)
    VALUES (%s, %s, %s, %s)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (customer_id, employee_id, order_date, total_amount))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_order error: {e}")
        finally:
            cursor.close()

def get_order_by_id(order_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM ORDERS WHERE ORDER_ID = %s", (order_id,), fetch=True)
    return _row_or_none(rows)

def get_all_orders() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM ORDERS ORDER BY ORDER_DATE DESC", fetch=True)

def update_order(order_id: int, customer_id: int = None, employee_id: int = None, order_date: str = None, total_amount: int = None) -> None:
    fields, params = [], []
    if customer_id is not None:
        fields.append("CUSTOMER_ID = %s"); params.append(customer_id)
    if employee_id is not None:
        fields.append("EMPLOYEE_ID = %s"); params.append(employee_id)
    if order_date is not None:
        fields.append("ORDER_DATE = %s"); params.append(order_date)
    if total_amount is not None:
        fields.append("TOTAL_AMOUNT = %s"); params.append(total_amount)

    if not fields:
        return
    params.append(order_id)
    query = f"UPDATE ORDERS SET {', '.join(fields)} WHERE ORDER_ID = %s"
    _execute(query, tuple(params))

def delete_order(order_id: int) -> None:
    _execute("DELETE FROM ORDERS WHERE ORDER_ID = %s", (order_id,))

# ---------- PAYMENT ----------
def create_payment(payment_id: int, order_id: int, payment_date: str = None, shipment_method: str = None) -> None:
    """
    NOTE: PAYMENT table has PAYMENT_ID as NOT NULL primary key in provided schema;
    so here payment_id is required. If your DB uses AUTO_INCREMENT, pass None and
    modify accordingly.
    """
    query = "INSERT INTO PAYMENT (PAYMENT_ID, ORDER_ID, PAYMENT_DATE, SHIPMENT_METHOD) VALUES (%s, %s, %s, %s)"
    _execute(query, (payment_id, order_id, payment_date, shipment_method))

def get_payment_by_id(payment_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM PAYMENT WHERE PAYMENT_ID = %s", (payment_id,), fetch=True)
    return _row_or_none(rows)

def get_all_payments() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM PAYMENT ORDER BY PAYMENT_DATE DESC", fetch=True)

def update_payment(payment_id: int, order_id: int = None, payment_date: str = None, shipment_method: str = None) -> None:
    fields, params = [], []
    if order_id is not None:
        fields.append("ORDER_ID = %s"); params.append(order_id)
    if payment_date is not None:
        fields.append("PAYMENT_DATE = %s"); params.append(payment_date)
    if shipment_method is not None:
        fields.append("SHIPMENT_METHOD = %s"); params.append(shipment_method)

    if not fields:
        return
    params.append(payment_id)
    query = f"UPDATE PAYMENT SET {', '.join(fields)} WHERE PAYMENT_ID = %s"
    _execute(query, tuple(params))

def delete_payment(payment_id: int) -> None:
    _execute("DELETE FROM PAYMENT WHERE PAYMENT_ID = %s", (payment_id,))

# ---------- PROFIT ----------
def create_profit(profit_id: int, sale_id: int, revenue: int = None, cost: int = None, profit_amount: int = None) -> None:
    """
    PROFIT table in your schema uses PROFIT_ID as PRIMARY KEY NOT AUTO_INCREMENT,
    so profit_id is required here.
    """
    query = "INSERT INTO PROFIT (PROFIT_ID, SALE_ID, REVENUE, COST, PROFIT_AMOUNT) VALUES (%s, %s, %s, %s, %s)"
    _execute(query, (profit_id, sale_id, revenue, cost, profit_amount))

def get_profit_by_id(profit_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM PROFIT WHERE PROFIT_ID = %s", (profit_id,), fetch=True)
    return _row_or_none(rows)

def get_all_profits() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM PROFIT ORDER BY PROFIT_ID", fetch=True)

def update_profit(profit_id: int, sale_id: int = None, revenue: int = None, cost: int = None, profit_amount: int = None) -> None:
    fields, params = [], []
    if sale_id is not None:
        fields.append("SALE_ID = %s"); params.append(sale_id)
    if revenue is not None:
        fields.append("REVENUE = %s"); params.append(revenue)
    if cost is not None:
        fields.append("COST = %s"); params.append(cost)
    if profit_amount is not None:
        fields.append("PROFIT_AMOUNT = %s"); params.append(profit_amount)

    if not fields:
        return
    params.append(profit_id)
    query = f"UPDATE PROFIT SET {', '.join(fields)} WHERE PROFIT_ID = %s"
    _execute(query, tuple(params))

def delete_profit(profit_id: int) -> None:
    _execute("DELETE FROM PROFIT WHERE PROFIT_ID = %s", (profit_id,))

# ---------- SUPPLIER ----------
def create_supplier(supplier_name: str, contact_name: str = None, phone: str = None, region_id: int = None) -> int:
    query = """
    INSERT INTO SUPPLIER (SUPPLIER_NAME, CONTACT_NAME, PHONE, REGION_ID)
    VALUES (%s, %s, %s, %s)
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (supplier_name, contact_name, phone, region_id))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_supplier error: {e}")
        finally:
            cursor.close()

def get_supplier_by_id(supplier_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM SUPPLIER WHERE SUPPLIER_ID = %s", (supplier_id,), fetch=True)
    return _row_or_none(rows)

def get_all_suppliers() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM SUPPLIER ORDER BY SUPPLIER_ID", fetch=True)

def update_supplier(supplier_id: int, supplier_name: str = None, contact_name: str = None, phone: str = None, region_id: int = None) -> None:
    fields, params = [], []
    if supplier_name is not None:
        fields.append("SUPPLIER_NAME = %s"); params.append(supplier_name)
    if contact_name is not None:
        fields.append("CONTACT_NAME = %s"); params.append(contact_name)
    if phone is not None:
        fields.append("PHONE = %s"); params.append(phone)
    if region_id is not None:
        fields.append("REGION_ID = %s"); params.append(region_id)

    if not fields:
        return
    params.append(supplier_id)
    query = f"UPDATE SUPPLIER SET {', '.join(fields)} WHERE SUPPLIER_ID = %s"
    _execute(query, tuple(params))

def delete_supplier(supplier_id: int) -> None:
    _execute("DELETE FROM SUPPLIER WHERE SUPPLIER_ID = %s", (supplier_id,))

# ---------- REGION ----------
def create_region(region_name: str) -> int:
    query = "INSERT INTO REGION (REGION_NAME) VALUES (%s)"
    with get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(query, (region_name,))
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            raise RuntimeError(f"create_region error: {e}")
        finally:
            cursor.close()

def get_region_by_id(region_id: int) -> Optional[Dict[str, Any]]:
    rows = _execute("SELECT * FROM REGION WHERE REGION_ID = %s", (region_id,), fetch=True)
    return _row_or_none(rows)

def get_all_regions() -> List[Dict[str, Any]]:
    return _execute("SELECT * FROM REGION ORDER BY REGION_ID", fetch=True)

def update_region(region_id: int, region_name: str = None) -> None:
    if region_name is None:
        return
    _execute("UPDATE REGION SET REGION_NAME = %s WHERE REGION_ID = %s", (region_name, region_id))

def delete_region(region_id: int) -> None:
    _execute("DELETE FROM REGION WHERE REGION_ID = %s", (region_id,))

# ---------- END OF CRUD FUNCTIONS ----------

# ---------- HELPER QUERIES / REPORTS ----------
def get_orders_with_customer_and_employee(limit: int = 100) -> List[Dict[str, Any]]:
    """
    Useful join for dashboard: orders joined with customer & employee names.
    """
    query = """
    SELECT o.ORDER_ID, o.ORDER_DATE, o.TOTAL_AMOUNT,
           c.CUSTOMER_NAME, e.EMPLOYEE_NAME
    FROM ORDERS o
    LEFT JOIN CUSTOMER c ON o.CUSTOMER_ID = c.CUSTOMER_ID
    LEFT JOIN EMPLOYEE e ON o.EMPLOYEE_ID = e.EMPLOYEE_ID
    ORDER BY o.ORDER_DATE DESC
    LIMIT %s
    """
    return _execute(query, (limit,), fetch=True)

def get_sales_summary_by_month(limit_months: int = 12) -> List[Dict[str, Any]]:
    """
    Returns month-year, total_orders, total_revenue (based on ORDERS.TOTAL_AMOUNT).
    """
    query = """
    SELECT DATE_FORMAT(ORDER_DATE, '%%Y-%%m') AS month, COUNT(*) AS total_orders, COALESCE(SUM(TOTAL_AMOUNT),0) AS total_revenue
    FROM ORDERS
    GROUP BY DATE_FORMAT(ORDER_DATE, '%%Y-%%m')
    ORDER BY month DESC
    LIMIT %s
    """
    return _execute(query, (limit_months,), fetch=True)

# ---------- QUICK TEST / DEMO ----------
if __name__ == "__main__":
    # Quick smoke tests (adjust / comment out as needed)
    print("=== TEST: Fetch first 5 customers ===")
    try:
        customers = get_all_customers()
        for c in customers[:5]:
            print(c)
    except Exception as e:
        print("Error fetching customers:", e)

    print("\n=== TEST: Create and delete a temp category ===")
    try:
        new_cat_id = create_category("TEMP_CATEGORY_CRUD")
        print("Created category id:", new_cat_id)
        cat = get_category_by_id(new_cat_id)
        print("Read back:", cat)
        update_category(new_cat_id, "TEMP_CATEGORY_UPDATED")
        print("Updated:", get_category_by_id(new_cat_id))
        delete_category(new_cat_id)
        print("Deleted. Exists now:", get_category_by_id(new_cat_id))
    except Exception as e:
        print("Category CRUD error:", e)

    print("\n=== TEST: Sales summary (last months) ===")
    try:
        print(get_sales_summary_by_month(6))
    except Exception as e:
        print("Summary error:", e)

    print("\n=== All tests done ===")
