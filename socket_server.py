import socket
from datetime import datetime
from pymongo import MongoClient

HOST = '0.0.0.0'
PORT = 5001

# Локально:
client = MongoClient("mongodb://localhost:27017/")  

# Якщо через Docker Compose, заміни на:
# client = MongoClient("mongodb://mongo:27017/")

db = client["messages_db"]
collection = db["messages"]

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.bind((HOST, PORT))
    s.listen()
    print(f"Socket server running on {HOST}:{PORT}")

    while True:
        conn, addr = s.accept()
        with conn:
            data = conn.recv(1024)
            if data:
                try:
                    decoded = data.decode('utf-8')
                    username, message = decoded.split('|', 1)
                    doc = {
                        "date": str(datetime.now()),
                        "username": username,
                        "message": message
                    }
                    collection.insert_one(doc)
                    print(f"Saved message: {doc}")
                except Exception as e:
                    print("Error:", e)
