from fastapi import FastAPI
from fastapi.concurrency import run_in_threadpool

from product_scraper_api.runners.crawler_runner import run_amazon_spider

app = FastAPI()


@app.get("/")
def index():
    return {"Hello": "World", "Message": "This API is under construction"}


@app.get("/api/product/name/{product_name}")
async def fetch_product_details_by_name(product_name: str):
    results = await run_in_threadpool(run_amazon_spider, product_name)
    return {"product_name": product_name, "count": len(results), "results": results}