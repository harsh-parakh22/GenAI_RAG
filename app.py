from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from api.v1.router import router as v1_router

app = FastAPI(
    title="PDF RAG Conversational Agent",
    description="RAG API that answers questions grounded in an uploaded PDF document.",
    version="1.0.0",
)

app.include_router(v1_router)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", include_in_schema=False)
def serve_ui():
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
