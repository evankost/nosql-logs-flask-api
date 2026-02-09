import os
import pymongo
from dotenv import load_dotenv

# Load variables from .env
load_dotenv()

mongo = pymongo.MongoClient(
    host = os.getenv("MONGO_HOST"),
    port = int(os.getenv("MONGO_PORT")),
    username = os.getenv("MONGO_USER"),
    password = os.getenv("MONGO_PASS"),
    authSource = 'admin',
    authMechanism = 'SCRAM-SHA-256',
    serverSelectionTimeoutMS = 1000
)
db = mongo['NoSQL-LOGS']