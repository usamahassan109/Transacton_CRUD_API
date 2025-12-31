from fastapi import APIRouter, Depends, HTTPException
from bson import ObjectId
from app.database.configuration import transactions_collection
from app.schemas.transaction_schema import TransactionCreate, TransactionUpdate
from app.core.deps import get_current_user
from app.utils.serializer import transaction_serializer, transactions_serializer

router = APIRouter(prefix="/transactions", tags=["Transactions"])

# Add a transaction
@router.post("/add")
def add_transaction(tx: TransactionCreate, user=Depends(get_current_user)):
    try:
        result = transactions_collection.insert_one({
            "user_id": user["user_id"],
            "product_name": tx.product_name,
            "amount": tx.amount
        })
        new_tx = transactions_collection.find_one({"_id": result.inserted_id})
        return {"message": "Transaction added successfully", "transaction": transaction_serializer(new_tx)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Get all transactions for current user
@router.get("/my")
def my_transactions(user=Depends(get_current_user)):
    try:
        cursor = transactions_collection.find({"user_id": user["user_id"]})
        transactions = list(cursor)
        total_amount = sum(tx["amount"] for tx in transactions)
        return {
            "total_amount": total_amount,
            "transactions": transactions_serializer(transactions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Update a transaction
@router.put("/update/{tx_id}")
def update_transaction(tx_id: str, tx: TransactionUpdate, user=Depends(get_current_user)):
    try:
        existing_tx = transactions_collection.find_one({"_id": ObjectId(tx_id), "user_id": user["user_id"]})
        if not existing_tx:
            raise HTTPException(status_code=404, detail="Transaction not found")

        update_data = {k: v for k, v in tx.dict().items() if v is not None}
        transactions_collection.update_one({"_id": ObjectId(tx_id)}, {"$set": update_data})

        updated_tx = transactions_collection.find_one({"_id": ObjectId(tx_id)})
        return {"message": "Transaction updated successfully", "transaction": transaction_serializer(updated_tx)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Delete a transaction
@router.delete("/delete/{tx_id}")
def delete_transaction(tx_id: str, user=Depends(get_current_user)):
    try:
        existing_tx = transactions_collection.find_one({"_id": ObjectId(tx_id), "user_id": user["user_id"]})
        if not existing_tx:
            raise HTTPException(status_code=404, detail="Transaction not found")

        transactions_collection.delete_one({"_id": ObjectId(tx_id)})
        return {"message": "Transaction deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
