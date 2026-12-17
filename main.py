from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel, Field
import models
from database import engine, SessionLocal
from models import Movie
from fastapi.responses import JSONResponse
from typing import Optional

app = FastAPI()


class MovieCreate(BaseModel):
    movie_id: Annotated[
        int, Field(..., description="Movie id of the movie", examples=[1])
    ]
    title: Annotated[
        str, Field(..., description="Title of the movie", examples=["Inception"])
    ]
    director: Annotated[
        str,
        Field(..., description="Director of the movie", examples=["Christopher Nolan"]),
    ]
    genre: Annotated[
        str, Field(..., description="Genre of the movie", examples=["Sci-Fi"])
    ]
    duration: Annotated[
        int, Field(..., description="Duration of the movie in minutes", examples=[148])
    ]
    rating: Annotated[
        float, Field(..., gt=0,lt=6,description="Rating of the movie out of 5", examples=[3.5])
    ]


models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
#  home
@app.get("/")
def hello():
    return {"Welcom to MovieAPI"}

#  all movies
@app.get("/movies", response_model=list[MovieCreate])
def get_all_movies(db: db_dependency):
    return db.query(Movie).all()
# single movie by id
