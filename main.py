from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from seo import router as seo_router

app = FastAPI()

# Pages: /, /music, /african-king, /creator, plus /robots.txt and /sitemap.xml
app.include_router(seo_router)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/images", StaticFiles(directory="static/images"), name="images")