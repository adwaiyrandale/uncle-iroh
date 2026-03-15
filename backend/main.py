from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api import books, query, chat, council


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("The Philosophical Council is convening...")
    yield
    print("The council has dispersed...")


app = FastAPI(
    title="Uncle Iroh - Philosophical Council",
    description="A multi-agent AI system that simulates a council of philosophers debating life's questions",
    version="0.2.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(books.router)
app.include_router(query.router)
app.include_router(chat.router)
app.include_router(council.router)


@app.get("/")
async def root():
    return {
        "name": "Uncle Iroh",
        "subtitle": "Philosophical Council AI",
        "tagline": "Wisdom from many traditions, one mentor's voice"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
