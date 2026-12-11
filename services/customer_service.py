
from models.customer import Customer
from database.mysqlconnection import mydb
from utils.exceptions import CustomerNotFoundError


class CustomerService:

    def __init__(self):
        self.db = mydb

    # Generate Customer ID
    def generate_customer_id(self):

        cursor = self.db.cursor()

        try:
            cursor.execute("""
                SELECT id FROM customers
                WHERE id LIKE 'C%'
            """)

            customers = cursor.fetchall()

            numbers = [
                int(customer[0][1:])
                for customer in customers
                if customer[0][1:].isdigit()
            ]

            next_number = max(numbers, default=0) + 1

            return f"C{next_number:03d}"

        finally:
            cursor.close()

    # Register Customer
    def register_customer(
        self, full_name, password, phone_no, address, city, pin_code
    ):

        full_name = full_name.strip()
        phone_no = str(phone_no)
        pin_code = str(pin_code)

        if not full_name:
            raise ValueError("Customer name cannot be empty")

        if not password:
            raise ValueError("Password cannot be empty")

        if not phone_no.isdigit() or len(phone_no) != 10:
            raise ValueError("Phone number must contain 10 digits")

        if not address.strip() or not city.strip():
            raise ValueError("Address and city cannot be empty")

        if not pin_code.isdigit() or len(pin_code) != 6:
            raise ValueError("PIN code must contain 6 digits")

        cursor = self.db.cursor()

        try:
            cursor.execute(
                "SELECT id FROM customers WHERE phone_no = %s",
                (phone_no,)
            )

            if cursor.fetchone():
                raise ValueError("Phone number already exists")

        finally:
            cursor.close()

        customer_id = self.generate_customer_id()

        customer = Customer(
            customer_id,
            full_name,
            password,
            phone_no,
            address,
            city,
            pin_code
        )

        cursor = self.db.cursor()

        try:
            sql = """
                INSERT INTO customers
                (id, full_name, password, phone_no, address,
                 city, pin_code, active)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                customer.id,
                customer.full_name,
                customer.password,
                customer.phone_no,
                customer.address,
                customer.city,
                customer.pin_code,
                customer.active
            )

            cursor.execute(sql, values)
            self.db.commit()

            return customer

        except Exception:
            self.db.rollback()
            raise

        finally:
            cursor.close()

    # Customer Login
    def login_customer(self, phone_no, password):

        cursor = self.db.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM customers WHERE phone_no = %s",
                (str(phone_no),)
            )

            customer = cursor.fetchone()

        finally:
            cursor.close()

        if customer is None:
            raise CustomerNotFoundError("Customer not found")

        if not customer["active"]:
            raise ValueError("Customer account is inactive")

        if customer["password"] != password:
            raise ValueError("Incorrect password")

        return customer

    # Get Single Customer
    def get_customer(self, customer_id):

        cursor = self.db.cursor(dictionary=True)

        try:
            cursor.execute(
                "SELECT * FROM customers WHERE id = %s",
                (customer_id,)
            )

            customer = cursor.fetchone()

        finally:
            cursor.close()

        if customer is None:
            raise CustomerNotFoundError("Customer not found")

        return customer

    # Get All Customers
    def get_all_customers(self):

        cursor = self.db.cursor(dictionary=True)

        try:
            cursor.execute("SELECT * FROM customers")
            return cursor.fetchall()

        finally:
            cursor.close()

    # Update Customer
    def update_customer(
        self, customer_id, phone_no=None,
        address=None, city=None, pin_code=None
    ):

        cursor = self.db.cursor()

        updates = []
        values = []

        if phone_no is not None:

            phone_no = str(phone_no)

            if not phone_no.isdigit() or len(phone_no) != 10:
                raise ValueError("Phone number must contain 10 digits")

            updates.append("phone_no = %s")
            values.append(phone_no)

        if address is not None:
            updates.append("address = %s")
            values.append(address)

        if city is not None:
            updates.append("city = %s")
            values.append(city)

        if pin_code is not None:

            pin_code = str(pin_code)

            if not pin_code.isdigit() or len(pin_code) != 6:
                raise ValueError("PIN code must contain 6 digits")

            updates.append("pin_code = %s")
            values.append(pin_code)

        if not updates:
            cursor.close()
            return self.get_customer(customer_id)

        values.append(customer_id)

        sql = f"""
            UPDATE customers
            SET {', '.join(updates)}
            WHERE id = %s
        """

        try:
            cursor.execute(sql, tuple(values))
            self.db.commit()

            if cursor.rowcount == 0:

                cursor.execute(
                    "SELECT id FROM customers WHERE id = %s",
                    (customer_id,)
                )

                if cursor.fetchone() is None:
                    raise CustomerNotFoundError("Customer not found")

        except Exception:
            self.db.rollback()
            raise

        finally:
            cursor.close()

        return self.get_customer(customer_id)
