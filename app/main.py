from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from app.auth import Token, authenticate_user, create_access_token, require_access_token
from app.database import Database
from app.mediums import MediumRepository


class MediumCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class MediumCreateRequest(BaseModel):
    mediums: list[MediumCreate] = Field(min_length=1)


class Medium(BaseModel):
    id: int
    name: str


class MediumListResponse(BaseModel):
    mediums: list[Medium]


database = Database()
medium_repository = MediumRepository(database)


@asynccontextmanager
async def lifespan(app: FastAPI):
    medium_repository.create_table()
    medium_repository.seed_default_mediums()
    yield


app = FastAPI(
    title="Maker Challenge API",
    version="0.1.0",
    lifespan=lifespan,
)


@app.post("/auth/token", response_model=Token)
def issue_access_token(form_data: OAuth2PasswordRequestForm = Depends()) -> Token:
    """Issue a bearer token for local API access."""
    if not authenticate_user(form_data.username, form_data.password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return Token(access_token=create_access_token(form_data.username))


@app.get("/health", dependencies=[Depends(require_access_token)])
def health_check() -> dict[str, str]:
    """Return a simple liveness response for container health checks."""
    return {"status": "ok"}


@app.post(
    "/mediums",
    response_model=MediumListResponse,
    status_code=201,
    dependencies=[Depends(require_access_token)],
)
def create_mediums(request: MediumCreateRequest) -> MediumListResponse:
    """Add one or more mediums to the project suggestion pool."""
    names = [medium.name.strip() for medium in request.mediums]
    if not names or any(not name for name in names):
        raise HTTPException(status_code=422, detail="At least one medium name is required.")

    return MediumListResponse(mediums=medium_repository.add_mediums(names))
