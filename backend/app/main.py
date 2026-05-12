from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
import uvicorn
from .routes import router
from .config import CORS_ORIGINS, SERVER_HOST, SERVER_PORT

app=FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")

frontend_path=Path(__file__).parent.parent.parent/"frontend"
if frontend_path.exists() and (frontend_path/"index.html").exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    @app.get("/")
    async def root():
        return FileResponse(str(frontend_path/"index.html"))
else:
    @app.get("/")
    async def root():
        return {"message":"api running","docs":"/api/docs"}

if __name__=="__main__":
    uvicorn.run(app, host=SERVER_HOST, port=SERVER_PORT)