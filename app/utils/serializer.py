def user_serializer(user):
    return {
        "id": str(user["_id"]),
        "email": user["email"]
    }

def transaction_serializer(tx):
    return {
        "id": str(tx["_id"]),
        "product_name": tx["product_name"],
        "amount": tx["amount"]
    }

def transactions_serializer(transactions):
    return [transaction_serializer(tx) for tx in transactions]
