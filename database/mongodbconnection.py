

from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["smart_logistics_db"]

shipments_collection = db["shipments"]
events_collection = db["events"]
attempts_collection = db["attempts"]
agents_collection = db["agents"]

client.admin.command("ping")

print("MongoDB Connected Successfully!")
