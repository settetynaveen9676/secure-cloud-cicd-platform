import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(
    os.environ["MONGO_URI"],
    serverSelectionTimeoutMS=5000
)

db = client[os.environ["MONGO_DB"]]
incidents = db["incidents"]

def check_connection():
    return client.admin.command("ping")
