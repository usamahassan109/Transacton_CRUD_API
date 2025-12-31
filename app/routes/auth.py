from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.database.configuration import users_collection
from app.schemas.user_schema import UserCreate
from app.core.security import hash_password, verify_password, create_access_token
from app.utils.serializer import user_serializer

router = APIRouter(prefix="/auth", tags=["Auth"])

# Signup stays same
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(user: UserCreate):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="User already exists")

    result = users_collection.insert_one({
        "email": user.email,
        "password": hash_password(user.password[:72])
    })

    created_user = users_collection.find_one({"_id": result.inserted_id})
    return {"message": "User registered successfully", "user": user_serializer(created_user)}


# Login modified to support Swagger OAuth2 UI
@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Swagger OAuth2 expects 'username' and 'password' form-data.
    This keeps Postman JSON body login unaffected if you still use original login function elsewhere.
    """
    user = users_collection.find_one({"email": form_data.username})

    if not user or not verify_password(form_data.password, user["password"]):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token({"user_id": str(user["_id"])})
    return {"access_token": token, "token_type": "bearer", "user": user_serializer(user)}
