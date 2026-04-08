from fastapi import FastAPI
from fastapi.responses import HTMLResponse # Add this
from app.api.routes import network
from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME)
app.include_router(network.router, prefix="/api/v1")

# --- ADD THIS FRONTEND ROUTE ---
@app.get("/", response_class=HTMLResponse)
async def index():
    with open("app/index.html", "r") as f:
        return f.read()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=7000, reload=True)