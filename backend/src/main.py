from fastapi import FastAPI
from src.api.routes import router

app = FastAPI()

app.include_router(router)

'''
To run api, go to backend/ and run 
uvicorn src.main:app --reload <- This starts FastAPI webserver and exposes app to being called by curl or browser 
'''