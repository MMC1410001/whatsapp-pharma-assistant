from fastapi import FastAPI
from whatsapp import router as whatsapp_router
from cities_endpoint import router as cities_router
from flowing import router as flow_router
from dotenv import load_dotenv
import uvicorn
import os

# Load environment variables
load_dotenv()

app = FastAPI()

# Include routers
app.include_router(whatsapp_router)
app.include_router(cities_router)
app.include_router(flow_router) 

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8005))
    uvicorn.run("main:app", host="0.0.0.0", port=port)



