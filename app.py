import streamlit as st
import json
from pathlib import Path

inventory_file = Path("inventory.json")
orders_file = Path("orders.json")

def load_inventory():
    if inventory_file.exists():
        with open(inventory_file, "r") as f:
            return json.load(f)
    return []

def save_inventory(data):
    with open(inventory_file, "w") as f:
        json.dump(data, f, indent=4)

def load_orders():
    if orders_file.exists():
        with open(orders_file, "r") as f:
            return json.load(f)
    return []

def save_orders(data):
    with open(orders_file, "w") as f:
        json.dump(data, f, indent=4)

inventory = load_inventory()
orders = load_orders()

st.title("Smart Coffee Kiosk")

tab1, tab2, tab3, tab4 = st.tabs([
    "Place Order",
    "View Inventory",
    "Restock",
    "Manage Orders"
])


with tab1:
    st.header("Place Order")

    item_names = [item["name"] for item in inventory]
    selected_item_name = st.selectbox("Select Item", item_names)

    quantity = st.number_input("Quantity", min_value=1, step=1)

    customer_name = st.text_input("Customer Name")

    if st.button("Submit Order"):

        selected_item = None
        for item in inventory:
            if item["name"] == selected_item_name:
                selected_item = item
                break

        if customer_name.strip() == "":
            st.error("Please enter a customer name.")

        elif selected_item["stock"] < quantity:
            st.error("Out of Stock")

        else:
            selected_item["stock"] -= quantity

            order = {
                "order_id": len(orders) + 1,
                "customer": customer_name,
                "item": selected_item_name,
                "quantity": quantity,
                "total": round(selected_item["price"] * quantity, 2),
                "status": "Placed"
            }

            orders.append(order)

            save_inventory(inventory)
            save_orders(orders)

            st.success("Order Placed Successfully!")
            
with tab2:
    st.header("View Inventory")

    search = st.text_input("Search Item")

    total_stock = 0
    for item in inventory:
        total_stock += item["stock"]

    st.metric("Total Items in Stock", total_stock)

    for item in inventory:
        if search.lower() in item["name"].lower():
            if item["stock"] < 10:
                st.warning(f'{item["name"]} | Price: ${item["price"]} | Stock: {item["stock"]}')
            else:
                st.write(f'{item["name"]} | Price: ${item["price"]} | Stock: {item["stock"]}')
                
with tab3:
    st.header("Restock")

    restock_item = st.selectbox(
        "Choose item to restock",
        [item["name"] for item in inventory],
        key="restock_item"
    )

    restock_amount = st.number_input("Amount to Add", min_value=1, step=1)

    if st.button("Update Stock"):
        for item in inventory:
            if item["name"] == restock_item:
                item["stock"] += restock_amount
                save_inventory(inventory)
                st.success("Stock updated successfully!")
                break


with tab4:
    st.header("Manage Orders")

    active_orders = []
    for order in orders:
        if order["status"] == "Placed":
            active_orders.append(order)

    if len(active_orders) > 0:
        order_labels = []
        for order in active_orders:
            label = f'Order #{order["order_id"]} - {order["customer"]} - {order["item"]}'
            order_labels.append(label)

        selected_label = st.selectbox("Select an order to cancel", order_labels)

        selected_order = active_orders[order_labels.index(selected_label)]

        if st.button("Cancel Order"):
            for order in orders:
                if order["order_id"] == selected_order["order_id"]:
                    order["status"] = "Cancelled"

            for item in inventory:
                if item["name"] == selected_order["item"]:
                    item["stock"] += selected_order["quantity"]

            save_orders(orders)
            save_inventory(inventory)

            st.success("Order Cancelled and Stock Refunded")
    else:
        st.write("No active orders.")

    st.subheader("All Orders")
    for order in orders:
        st.write(
            f'Order #{order["order_id"]} | {order["customer"]} | {order["item"]} | '
            f'Qty: {order["quantity"]} | Total: ${order["total"]} | Status: {order["status"]}'
        )