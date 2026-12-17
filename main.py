from fastapi import FastAPI, Depends, HTTPException,Query
from sqlalchemy.orm import Session
from typing import Annotated, Optional, Literal
from pydantic import BaseModel, Field
import models
from database import engine, SessionLocal
from models import Movie
from fastapi.responses import JSONResponse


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
        Literal["action", "comedy", "drama", "thriller"],
        Field(
            ...,
            description="One of: action, comedy, drama, thriller",
            examples=["drama"],
        ),
    ]
    duration: Annotated[
        int,
        Field(
            ...,
            gt=0,
            strict=True,
            description="Duration of the movie in minutes",
            examples=[148],
        ),
    ]
    rating: Annotated[
        float,
        Field(
            ..., ge=0, le=5, description="Rating of the movie out of 5", examples=[3.5]
        ),
    ]


class MovieUpdate(BaseModel):
    # movie_id: Annotated[
    #     Optional[int],
    #     Field(default=None, description="Movie id of the movie", examples=[1]),
    # ]
    title: Annotated[
        Optional[str],
        Field(default=None, description="Title of the movie", examples=["Inception"]),
    ]
    director: Annotated[
        Optional[str],
        Field(
            default=None,
            description="Director of the movie",
            examples=["Christopher Nolan"],
        ),
    ]
    genre: Annotated[
        Optional[Literal["action", "comedy", "drama", "thriller"]],
        Field(
            default=None,
            description="One of: action, comedy, drama, thriller",
            examples=["drama"],
        ),
    ]
    duration: Annotated[
        Optional[int],
        Field(
            default=None,
            gt=0,
            strict=True,
            description="Duration of the movie in minutes",
            examples=[148],
        ),
    ]
    rating: Annotated[
        Optional[float],
        Field(
            default=None,
            ge=0,
            le=5,
            description="Rating of the movie out of 5",
            examples=[3.5],
        ),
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
    return {"message": "Welcome to MovieAPI"}


#  all movies
@app.get("/movies", response_model=list[MovieCreate])
def get_all_movies(db: db_dependency):
    return db.query(Movie).all()


@app.post("/create_movies")
def create_movie(db: db_dependency, new_movie: MovieCreate):
    movie_model = Movie(**new_movie.model_dump())

    existing_movie = (
        db.query(Movie).filter(Movie.movie_id == movie_model.movie_id).first()
    )

    if existing_movie:
        raise HTTPException(status_code=409, detail="Movie ID already exists")

    # print(movie_model)

    db.add(movie_model)
    db.commit()

    # return {movie_model}
    return JSONResponse(
        status_code=201, content={"massage": "Movie created successfully "}
    )


@app.put("/movies/{movie_id}")
def update_movie_by_id(db: db_dependency, movie_id: int, update_movie: MovieUpdate):
    movie_by_id = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if movie_by_id is None:
        raise HTTPException(status_code=404, detail="Movie not found!!!")
    update_data = update_movie.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields provided for update")

    for key, val in update_data.items():
        setattr(movie_by_id, key, val)

    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "Movie updated successfully"}
    )


@app.delete("/movies/{movie_id}")
def delete_movie_by_id(db: db_dependency, movie_id: int):
    movie_by_id = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if movie_by_id is None:
        raise HTTPException(status_code=404, detail="Movie not found!!!")

    db.delete(movie_by_id)

    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "Movie deleted successfully"}
    )


@app.get("/movies/sort")
def view_sorted_movies(
    db: db_dependency,
    sort_by: str = Query("rating"),
    order: str = Query("desc"),
):
    valid_fields = ["duration", "rating"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field {valid_fields}")

    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order choose asc or desc")

    sort_column = getattr(Movie, sort_by)

    if order == "desc":
        movies = db.query(Movie).order_by(sort_column.desc()).all()
    else:
        movies = db.query(Movie).order_by(sort_column.asc()).all()

    return movies


# single movie by id
@app.get("/movies/{movie_id}", response_model=MovieCreate)
def get_single_movie_by_id(db: db_dependency, movie_id: int):
    single_movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if single_movie is not None:
        return single_movie
    raise HTTPException(status_code=404, detail="Movie not found")
