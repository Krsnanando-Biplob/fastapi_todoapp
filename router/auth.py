
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from models import Users
from typing import Annotated
from typing import Optional
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from datetime import timedelta, datetime, timezone
from fastapi.responses import JSONResponse


router = APIRouter()
OAuth2_bearer = OAuth2PasswordBearer(tokenUrl='login')
bcrypt_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

SECRET_KEY = 'b7e92c4f8a1d6e305b9c72f4a6e1d83c5f0a9b2e7d4c61f8a3e5b0d9c2f74681'
ALGORITHOM = 'HS256'

class CreateUsers(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    has_password: str = Field(min_length=8)
    role: str
    phone_number: str
    

class Updatesuser(BaseModel):
    email: Optional[str] = Field(default=None)
    username : Optional[str] = Field(default=None)
    firstname : Optional[str] = Field(default=None)
    lastname : Optional[str] = Field(default=None)
    phone_number: Optional[str] = Field(default=None)

class UpdatePassword(BaseModel):
    current_password: str
    new_password: str


def athuntication_user(username, password, db):
    user  = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    if bcrypt_context.verify(password, user.has_password):
        return user
    else:
        return False
    
def create_access_token(username : str, user_id : int, role: str, expires_delta : timedelta):
    encode = {'sub' : username, 'id' : user_id, 'role': role}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp' : expires})
    
    return jwt.encode(encode, SECRET_KEY, algorithm= ALGORITHOM)

def get_cruent_user(
    token: Annotated[str, Depends(OAuth2_bearer)]
):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHOM]
        )

        username = payload.get('sub')
        user_id = payload.get('id')
        role = payload.get('role')

        if username is None or user_id is None or role is None:
            raise HTTPException(
                status_code=401,
                detail='Invalid token payload'
            )

        return {
            'username': username,
            'id': user_id,
            'role': role
        }

    except JWTError as e:
        print("JWT verification error:", str(e))
        raise HTTPException(
            status_code=401,
            detail='Invalid token'
        ) 

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


depends_value = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_cruent_user)]



@router.post("/createuser/", status_code=201)
def create_user(
    db: depends_value,
    new_user: CreateUsers
):

    # Check existing email
    existing_user = db.query(Users).filter(
        Users.email == new_user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    user_model = Users(
        email=new_user.email,
        username=new_user.username,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        has_password=bcrypt_context.hash(
            new_user.has_password
        ),
        is_active=True,
        role=new_user.role,
        phone_number = new_user.phone_number
    )

    db.add(user_model)
    db.commit()
    db.refresh(user_model)

    return {
        "message": "User created successfully",
        "user_id": user_model.id
    }


@router.post('/login')
def login(db: depends_value, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = athuntication_user(form_data.username, form_data.password, db)

    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")

    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=44))
    return {'access_token': token, 'token_type': 'bearer'}


@router.put("/edituser")
def update_user(user : user_dependency, db : depends_value, update_user: Updatesuser):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    user  = db.query(Users).filter(Users.id == user.get('id')).first()
    
    update_data= update_user.model_dump(exclude_unset= True)
        
    for key, value in update_data.items():
        setattr(user, key, value)
            
        db.commit()
        
        return JSONResponse(status_code=200, content={'message' : 'user update successfuly'})
    
    
@router.put("/updatepassword")
def update_password(user : user_dependency, db : depends_value, update_password: UpdatePassword):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    user  = db.query(Users).filter(Users.id == user.get('id')).first()
    
    if not bcrypt_context.verify(update_password.current_password, user.has_password):
        raise HTTPException(status_code = 404, detail='Wrong password')
    
    user.has_password = bcrypt_context.hash(update_password.new_password)
    db.add(user)
    db.commit() 
    return JSONResponse(status_code=200, content={'message' : 'password update successfuly'})
    