from fastapi import FastAPI, Depends, HTTPException
import models
from typing import Annotated
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Optional

from database import engine, Base,SessionLocal
from models import Todo, Users
from fastapi.responses import JSONResponse
from router import auth, admin
from router.auth import get_cruent_user

app = FastAPI()

class Todos(BaseModel):
    id : int
    title: str
    description : str
    priority : int
    complete : bool

class TodoUpdates(BaseModel):
    title: Optional[str] = Field(default=None)
    description : Optional[str] = Field(default=None)
    priority : Optional[int] = Field(default=None)
    complete : Optional[bool] = Field(default=None)


models.Base.metadata.create_all(bind= engine)
app.include_router(auth.router)
app.include_router(admin.router)

def get_db():
    db = SessionLocal()
    
    try:
        yield db
    finally:
        db.close()

depens_value = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_cruent_user)]

@app.get("/")
def read_todos(user : user_dependency, db : depens_value):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
        
    return db.query(Todo).filter(Todo.oner_id == user.get('id')).all()
    
@app.get("/todo/{by_id}")
def read_todos_id(user : user_dependency, db : depens_value, by_id: int):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    sepacepic_id  = db.query(Todo).filter(Todo.oner_id == user.get('id')).filter(Todo.id == by_id).first()
    if sepacepic_id is None:
        raise HTTPException(status_code=404, detail="Todo Not Found")    
    else:
        return sepacepic_id


@app.post("/create/")
def create_todos(user : user_dependency, db : depens_value, new_todo: Todos):
    
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    else:
        todo_model = Todo(**new_todo.model_dump(), oner_id = user.get('id'))
        db.add(todo_model)
        db.commit()
        db.refresh(todo_model)
        return JSONResponse(status_code=201, content={'message' : 'todo create successfuly'})


@app.put("/edit/{by_id}")
def update_todos(user : user_dependency, db : depens_value, by_id : int, update_todo: TodoUpdates):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    todo  = db.query(Todo).filter(Todo.oner_id == user.get('id')).filter(Todo.id == by_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo Not Found")    
    else:
        update_data= update_todo.model_dump(exclude_unset= True)
        
        for key, value in update_data.items():
            setattr(todo, key, value)
            
        db.commit()
        
        return JSONResponse(status_code=200, content={'message' : 'todo update successfuly'})
    
    
@app.delete("/delete/{by_id}")
def delete_todos(user : user_dependency, db : depens_value, by_id : int):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
    
    
    todo  = db.query(Todo).filter(Todo.oner_id == user.get('id')).filter(Todo.id == by_id).first()
    if todo is None:
        raise HTTPException(status_code=404, detail="Todo Not Found")    
    else:
        db.query(Todo).filter(Todo.oner_id == user.get('id')).filter(Todo.id == by_id).delete()
        
        db.commit()
        
        return JSONResponse(status_code=200, content={'message' : 'todo deleted successfuly'})
    
@app.get("/user")
def get_user(user : user_dependency, db : depens_value):
     
    if user is None:
        raise HTTPException(status_code = 404, detail='No user login')
        
    return db.query(Users).filter(Users.id == user.get('id')).first()
  