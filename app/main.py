from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
from app.models import mongodb
from app.models.book import BookModel
from app.book_scraper import NaverBookScraper

BASE_DIR = Path(__file__).resolve().parent


app = FastAPI()
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    book = BookModel(keyword="파이썬", publisher="BJPublic", price=1200, image="me.png")
    #await mongodb.engine.save(book)
    return templates.TemplateResponse(
        "./index.html",
        {"request": request, "title": "콜렉터 북북이"},
    )


@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, q: str):
    keyword = q
    
    if not keyword:
        context = {"request": request, "title": "콜렉터 북북이"}
        return templates.TemplateResponse(
            "./index.html",
            {"request": request, "title": "콜렉터 북북이"},
        )

    #if await mongodb.engine.find_one(BookModel, BookModel.keyword == keyword):
        #books = await mongodb.engine.find(BookModel, BookModel.keyword == keyword)
        #return templates.TemplateResponse(
        #    "./index.html",
        #    {"request": request, "title": "콜렉터 북북이", "books": books},
        #)

    naver_book_scraper = NaverBookScraper()
    books = await naver_book_scraper.search(keyword, 100)
    print(books)
    # book_scraper 결과를 BookModel로 변환 후 한번에 저장
    book_models = []
    for book in books:
        # 일부 필드가 없을 수 있으므로 get으로 안전하게 가져오고, 가격은 int로 변환 시도
        price_value = book.get("price") or book.get("discount") or 0
        try:
            price_value = int(price_value)
        except (TypeError, ValueError):
            price_value = 0
        book_model = BookModel(
            keyword=keyword,
            publisher=book.get("publisher", ""),
            price=price_value,
            image=book.get("image", ""),
        )
        book_models.append(book_model)

    if book_models:
        #await mongodb.engine.save_all(book_models)
        pass

    return templates.TemplateResponse(
        "./index.html",
        {"request": request, "title": "콜렉터 북북이", "books": books},
    )


@app.on_event("startup")
def on_app_start():
    """before app starts"""
    mongodb.connect()


@app.on_event("shutdown")
def on_app_shutdown():
    """after app shutdown"""
    mongodb.close()
