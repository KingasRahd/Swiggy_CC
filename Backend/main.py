import base64
import hashlib
import hmac
import json
import secrets
import uuid
import os
from urllib.parse import quote
from urllib.request import Request, urlopen
from datetime import date, timedelta
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from classes import Order, OrderCreate, Sign_up, User, UserReference

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "Data"
ITERATIONS = 600_000
app = FastAPI(title="Campus Kitchen API")
frontend_origin = os.getenv("FRONTEND_ORIGIN", "")
allowed_origins = ["http://localhost:5713", "http://127.0.0.1:5713", "http://localhost:5173", "http://127.0.0.1:5173"]
if frontend_origin:
    allowed_origins.append(frontend_origin)
app.add_middleware(CORSMiddleware, allow_origins=allowed_origins, allow_origin_regex=r"https://.*\.vercel\.app", allow_methods=["*"], allow_headers=["*"])

KV_URL = os.getenv("KV_REST_API_URL") or os.getenv("UPSTASH_REDIS_REST_URL")
KV_TOKEN = os.getenv("KV_REST_API_TOKEN") or os.getenv("UPSTASH_REDIS_REST_TOKEN")
PERSISTED_FILES = {"users.json", "orders.json"}

def kv_key(name: str) -> str:
    return f"campus-kitchen:{name}"

def kv_request(path: str):
    if not KV_URL or not KV_TOKEN:
        raise RuntimeError("Vercel KV is required for deployed user and order storage")
    request = Request(f"{KV_URL.rstrip('/')}/{path}", headers={"Authorization": f"Bearer {KV_TOKEN}"})
    with urlopen(request, timeout=10) as response:
        return json.load(response).get("result")

def read_data(name: str):
    if name in PERSISTED_FILES:
        # Use Upstash Redis for persistent data
        if KV_URL and KV_TOKEN:
            value = kv_request(
                f"get/{quote(kv_key(name), safe='')}"
            )
            return json.loads(value) if value else []

        # Never fall back to local files in production
        if os.getenv("VERCEL"):
            raise HTTPException(
                status_code=503,
                detail=(
                    "Persistent storage is not configured. "
                    "Please connect Upstash Redis and configure "
                    "KV_REST_API_URL and KV_REST_API_TOKEN."
                ),
            )

    # Local JSON storage for development
    with (DATA_DIR / name).open("r", encoding="utf-8") as file:
        return json.load(file)

def write_data(name: str, data):
    if name in PERSISTED_FILES:
        if KV_URL and KV_TOKEN:
            kv_request(
                f"set/{quote(kv_key(name), safe='')}/"
                f"{quote(json.dumps(data), safe='')}"
            )
            return

        if os.getenv("VERCEL"):
            raise HTTPException(
                status_code=503,
                detail="Persistent storage is not configured."
            )

    # Local storage for development
    with (DATA_DIR / name).open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return "pbkdf2_sha256${}${}${}".format(ITERATIONS, base64.b64encode(salt).decode(), base64.b64encode(digest).decode())

def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt, expected = encoded.split("$")
        if algorithm != "pbkdf2_sha256": return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), base64.b64decode(salt), int(iterations))
        return hmac.compare_digest(actual, base64.b64decode(expected))
    except (ValueError, TypeError):
        return False

@app.get("/kitchen")
@app.get("/api/kitchen")
def get_kitchens(): return read_data("kitchens.json")

@app.get("/kitchen/{kitchen_id}")
@app.get("/api/kitchen/{kitchen_id}")
def get_kitchen_by_id(kitchen_id: str):
    kitchen = next((x for x in read_data("kitchens.json") if x["id"] == kitchen_id), None)
    if not kitchen: raise HTTPException(404, "Kitchen not found")
    return kitchen

@app.get("/kitchen/{kitchen_id}/menu")
@app.get("/api/kitchen/{kitchen_id}/menu")
def get_kitchen_menu(kitchen_id: str):
    menu = next((x for x in read_data("menu.json") if x["kitchen_id"] == kitchen_id), None)
    if not menu: raise HTTPException(404, "Menu not found")
    return menu

@app.post("/order")
@app.post("/api/order")
def order(order: OrderCreate):
    if order.delivery_date != date.today() + timedelta(days=1):
        raise HTTPException(422, "Campus Kitchen orders can only be placed for tomorrow")
    new_order = Order(**order.model_dump(), order_id=uuid.uuid4().hex[:8])
    orders = read_data("orders.json")
    orders.append(new_order.model_dump(mode="json"))
    write_data("orders.json", orders)
    return new_order.order_id

@app.post("/payment")
@app.post("/api/payment")
def payment_processing(): return uuid.uuid4().hex[:8]

@app.post("/sign-up", status_code=201)
@app.post("/api/sign-up", status_code=201)
def sign_up(credentials: Sign_up):
    users = read_data("users.json")
    if any(x["email"].lower() == credentials.email.lower() for x in users):
        raise HTTPException(409, "An account already exists for this email")
    if not credentials.name or not credentials.name.strip():
        raise HTTPException(422, "Name is required")
    user = User(name=credentials.name.strip(), email=credentials.email, password_hash=hash_password(credentials.password), user_id=uuid.uuid4().hex[:8])
    users.append(user.model_dump(mode="json"))
    write_data("users.json", users)
    return {"user_id": user.user_id, "name": user.name, "email": str(user.email)}

@app.post("/login")
@app.post("/api/login")
def login(credentials: Sign_up):
    user = next((x for x in read_data("users.json") if x["email"].lower() == credentials.email.lower()), None)
    if user and verify_password(credentials.password, user.get("password_hash", "")):
        return {"user_id": user["user_id"], "name": user.get("name") or user["email"].split("@")[0], "email": user["email"]}
    raise HTTPException(401, "Incorrect email or password")


@app.post('/past_orders')
@app.post('/api/past_orders')
def past_orders(request: UserReference):
    # Returns this user's orders, where each order already nests kitchens and food items.
    # The client can therefore present them date-wise, kitchen-wise, then item-wise.
    orders = [order for order in read_data("orders.json") if order["user_id"] == request.user_id]
    return sorted(orders, key=lambda order: order["created_at"], reverse=True)
