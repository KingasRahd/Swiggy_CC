from fastapi import FastAPI
import json
import uuid
from classes import OrderCreate,Order,Sign_up

app=FastAPI()

@app.get("/kitchen")
def get_kitchens():
    with open('Data/kitchens.json','r') as file:
        data=json.load(file)
    return data

@app.get('/kitchen/{id}')
def get_kitchen_by_id(kitchen_id):
    with open('Data/kitchens.json','r') as file:
            data=json.load(file)
    for i in data:
        if i['id']==kitchen_id:
            return i

@app.get('/kitchen/{id}/menu')
def get_kitchen_menu(kitchen_id):
    with open('Data/menu.json','r') as file:
                data=json.load(file)
    for i in data:
        if i['kitchen_id']==kitchen_id:
            return i

@app.post('/order')
def order(order:OrderCreate):
    # order id genrated here
    order_id=uuid.uuid4().hex[:8]
    new_order=Order(
         **order.model_dump(),
         order_id=order_id,
         order_status='CONFIRMED'
    )

    with open("Data/orders.json", "r") as f:
        orders=json.load(f)

    orders.append(new_order.model_dump(mode='json'))

    with open("Data/orders.json", "w") as f:
        json.dumps(orders,f,indent=4)

    return order_id

@app.post('/payment')
def payment_processing():
    # payment id generated here
    payment_id=uuid.uuid4().hex[:8]
    return payment_id

@app.post('/sign-up')
def sign_up(credentials:Sign_up):
    user_id=uuid.uuid4().hex[:8]
    new_user=Order(
            **credentials.model_dump(),
            user_id=user_id
    )

    with open("Data/users.json", "r") as f:
        users=json.load(f)

    users.append(new_user.model_dump(mode='json'))

    with open("Data/users.json", "w") as f:
        json.dumps(users,f,indent=4)

@app.get('/login')
def login(credentials:Sign_up):
    with open("Data/users.json", "r") as f:
            users=json.load(f)

    user_id=next((user['user_id'] for user in users if user['email']==credentials.email and user['password']==credentials.password),
                 None)

    if user_id:
         return user_id
    return 'User not registered'