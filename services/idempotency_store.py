import json
import os

FILE_PATH = "processed_orders.json"

def load_processed_orders():
    if not os.path.exists(FILE_PATH):
        return set()

    with open(FILE_PATH, "r") as f:
        return set(json.load(f))

def save_processed_orders(order_set):
    with open(FILE_PATH, "w") as f:
        json.dump(list(order_set), f)