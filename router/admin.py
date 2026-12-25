
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from models import Users
from typing import Annotated
from sqlalchemy.orm import Session
from database import SessionLocal
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import JWTError, jwt
from router.auth import get_cruent_user
from models import Todo
from fastapi.responses import JSONResponse



router = APIRouter()



def get_db():
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()

depens_value = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_cruent_user)]



@router.get("/admin/todo")
def read_all(user : user_dependency, db : depens_value):
     
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 404, detail='No user login')
        
    return db.query(Todo).all()
    

@router.delete("/admin/delete/{by_id}")
def delete_by_admin(user : user_dependency, db : depens_value, by_id : int):
     
    if user is None or user.get('role') != 'admin':
        raise HTTPException(status_code = 404, detail='No user login')
    
    
    todo  = db.query(Todo).filter(Todo.id == by_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo Not Found")    
    else:
        db.query(Todo).filter(Todo.id == by_id).delete()
        
        db.commit()
        
        return JSONResponse(status_code=200, content={'message' : 'todo deleted successfuly'})