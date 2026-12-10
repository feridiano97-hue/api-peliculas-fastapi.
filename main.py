from fastapi import FastAPI, Body, Path, Query, Request,HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import Optional
from user_jwt import createToken, validateToken
from fastapi.security import HTTPBearer
from bd.database import Session, Base, engine
from models.movie import Movie as MovieModel
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title='Aprendiendo FastAPi',
    description='Una api en los primeros pasos',
    version='0.0.1'
)

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://feridiano97-hue.github.io"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        data: dict = validateToken(auth.credentials)
        if data['email'] != 'castillo07@gmail.com':
            raise HTTPException(
                status_code=403,
                detail='Credenciales invalidas'
            )
        return data

    
class User(BaseModel):
    email: str
    password: str

class Movie(BaseModel):
    id: Optional[int] = None
    title: str = Field(
        default='Titulo de la pelicula',
        min_length=5,
        max_length=60
    )
    overview: str = Field(
        default='Descripcion de la pelicula',
        min_length=15,
        max_length=60
    )
    year: int = Field(default=2023)
    rating: float = Field(ge=1, le=10)
    category: str = Field(
        min_length=3,
        max_length=15,
        default='Aqui va la categoria'
    )


movies = [
    {
        "id": 1,
        "title": "Titanic",
        "overview": "Un barco hundido en el Atlántico.",
        "year": 1997,
        "rating": 7.8,
        "category": "Drama"
    },
    {
        "id": 2,
        "title": "Spider-Man lejos de casa",
        "overview": "Peter Parker se enfrenta a nuevas amenazas mientras viaja por Europa.",
        "year": 2019,
        "rating": 8.5,
        "category": "Acción"
    },
    {
        "id": 3,
        "title": "Hostal",
        "overview": "Un grupo de amigos se encuentra con un hostal misterioso en Europa.",
        "year": 2005,
        "rating": 7.2,
        "category": "Terror"
    }
]


@app.get("/", tags=['inicio'])
def read_root():
    return HTMLResponse('<h2>Hola mundo!</h2>')


@app.get('/movies', tags=['Movies'], dependencies=[Depends(BearerJWT())])
def get_movies():
    db = Session()
    data = db.query(MovieModel).all()
    return JSONResponse(content=jsonable_encoder(data))



@app.get('/movies/{id}', tags=['Movies'], status_code=200)
def get_movie(id: int = Path(ge=1, le=100)):
    db = Session()
    data = db.query(MovieModel).filter(MovieModel.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontro la pelicula'})
    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@app.get('/movies/', tags=['Movies'])
def get_movies_by_category(
    category: str = Query(min_length=3, max_length=15)
):
    return [
        movie for movie in movies
        if movie['category'].casefold() == category.casefold()
    ]


@app.post('/movies', tags=['Movies'], status_code=201)
def create_movie(movie: Movie):
    db = Session()
    new_movie = MovieModel(**movie.dict())
    db.add(new_movie)
    db.commit()

    return JSONResponse(
        status_code=201,
        content={
            'message': 'Se ha cargado una nueva pelicula',
            'movie': movie.dict()
        }
    )

@app.post('/login', tags=['authentication'])
def login(user: User):
    if user.email == "castillo07@gmail.com" and user.password == "vegeta777":
        token: str = createToken(user.dict())
        print(token)
        return JSONResponse(content={"token": token})


@app.put('/movies/{id}', tags=['Movies'], status_code=200)
def update_movie(id: int, movie: Movie):
    db = Session()
    data = db.query(MovieModel).filter(MovieModel.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontro la pelicula'})
    
    data.title = movie.title
    data.overview = movie.overview
    data.year = movie.year
    data.rating = movie.rating
    data.category = movie.category

    db.commit()

    return JSONResponse(status_code=200, content=jsonable_encoder(data))


@app.delete('/movies/{id}', tags=['Movies'], status_code=200)
def delete_movie(id: int):
    db = Session()
    data = db.query(MovieModel).filter(MovieModel.id == id).first()
    if not data:
        return JSONResponse(status_code=404, content={'message': 'No se encontro la pelicula'})
    
    db.delete(data)
    db.commit()

    return JSONResponse(status_code=200, content={'message': 'Se ha eliminado la pelicula'})