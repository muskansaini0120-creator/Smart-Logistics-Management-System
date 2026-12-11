
from mysqlconnection import mydb, mycursor

create_table = """
CREATE TABLE IF NOT EXISTS customers (
    id VARCHAR(20) PRIMARY KEY,
    full_name VARCHAR(100),
    password VARCHAR(255),
    phone_no VARCHAR(15),
    address VARCHAR(200),
    city VARCHAR(100),
    pin_code VARCHAR(10),
    active BOOLEAN DEFAULT TRUE
)
"""

mycursor.execute(create_table)

mydb.commit()

print("Customers Table Created Successfully!")

mycursor.close()
mydb.close()
