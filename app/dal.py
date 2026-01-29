from typing import List, Dict, Any
from db import get_db_connection
from functools import wraps
from mysql.connector import Error
import json

def db_handler(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            print("connected")

            result = func(cursor, *args, **kwargs)

            conn.commit()
            return result

        except Error as e:
            if conn:
                conn.rollback()
            raise e

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return wrapper

@db_handler
def get_customers_by_credit_limit_range(cursor):
    """Return customers with credit limits outside the normal range."""
    query = """
            select customerName , creditLimit from customers where creditLimit < 10000 
            or creditLimit > 100000
""" 
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows


@db_handler
def get_orders_with_null_comments(cursor):
    """Return orders that have null comments."""
    query = """
            select  orderNumber , comments from orders where comments is null
            order by orderDate        
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows

@db_handler
def get_first_5_customers(cursor):
    """Return the first 5 customers."""
    query = """
        SELECT customers.customerName , employees.lastName as e_lastname , employees.firstName as e_firstname 
FROM customers
inner join employees on employees.employeeNumber = customers.salesRepEmployeeNumber
order by e_lastname
limit 5
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows

@db_handler
def get_payments_total_and_average(cursor):
    """Return total and average payment amounts."""
    query = """
        select sum(amount) as sum_a , avg(amount) as avg_a , min(amount) as min_a
        , max(amount) as max_a from payments
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows
@db_handler
def get_employees_with_office_phone(cursor):
    """Return employees with their office phone numbers."""
    query = """
            select employees.firstName ,  employees.lastName , offices.phone from employees
            inner join offices on offices.officeCode = employees.officeCode
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows

@db_handler
def get_customers_with_shipping_dates(cursor):
    """Return customers with their order shipping dates."""
    query = """
        select customers.customerName , orders.shippedDate 
        from customers LEFT join orders
        on orders.customerNumber = customers.customerNumber;
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows

@db_handler
def get_customer_quantity_per_order(cursor):
    """Return customer name and quantity for each order."""
    query = """
            SELECT customers.customerName , sum(orderdetails.quantityOrdered) total_orderd
            FROM customers inner join orders on orders.customerNumber = customers.customerNumber
            INNER join orderdetails on orderdetails.orderNumber = orders.orderNumber
            GROUP by orders.orderNumber
            order by customers.customerName;
"""
    cursor.execute(query)

    rows = cursor.fetchall()        

    json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]

    return json_rows

@db_handler
def get_customers_payments_by_lastname_pattern( cursor,pattern: str = "son"):
    """Return customers and payments for last names matching pattern."""
    query = """
        SELECT customers.customerName , concat(employees.firstName  ,' ', employees.lastName) employee_name, sum(payments.amount) as sum_p FROM customers
join employees on employees.employeeNumber = customers.salesRepEmployeeNumber
inner join payments on payments.customerNumber = customers.customerNumber
WHERE employees.firstName like '%ly%' or  employees.firstName like '%Mu%'
GROUP by customers.customerName , employee_name
order by sum_p desc;
""" 
    cursor.execute(query)
    
    rows = cursor.fetchall()        
    if rows:
        json_rows = [dict(zip([key[0] for key in cursor.description], row)) for row in rows]
        return json_rows
    return []
