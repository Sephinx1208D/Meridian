from fastapi import FastAPI
from app.routers import recommend
from app.routers import universities

app = FastAPI(
    title="Meridian Engine API",
    version="1.0.0",
    description="ML-powered Univerisity Recommendation Platform for International Studies"
)

app.include_router(recommend.router) # We connected the endpoint recommend to the main sever app, without the following mounting the server would not know that the following route exists
app.include_router(universities.router)

@app.get("/", tags=["Root"])
def read_root():
    return {"message" : "Welcome to the Meridian Engine API. Operational"}