"""Mock data for the customer support agent."""

USERS = {
    "U1001": {
        "user_id": "U1001",
        "name": "Asha Rao",
        "tier": "gold",
    },
    "U1002": {
        "user_id": "U1002",
        "name": "Ravi Kumar",
        "tier": "standard",
    },
}

ORDERS = {
    "ORD-1": {
        "order_id": "ORD-1",
        "user_id": "U1001",
        "item": "Python Mastery",
        "status": "delivered",
    },
    "ORD-2": {
        "order_id": "ORD-2",
        "user_id": "U1002",
        "item": "Data Science Basics",
        "status": "in_transit",
    },
    "ORD-3": {
        "order_id": "ORD-3",
        "user_id": "U1001",
        "item": "System Design Pro",
        "status": "processing",
    },
}

COMPETITORS = ["udemy", "coursera", "unacademy"]
