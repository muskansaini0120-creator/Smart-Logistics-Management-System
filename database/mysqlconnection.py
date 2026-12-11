
import mysql.connector

mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="smart_logistics_db"
)

mycursor = mydb.cursor()

print("MySQL Connected Successfully!")
