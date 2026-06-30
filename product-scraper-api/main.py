from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def index():
    return {"Hello": "World", "Message": "This API is under construction"}

@app.get("/api/product/name/{product_name}")
def fetch_product_details_by_name(product_name: str):
    return {"Hello": "World", "Product Name": product_name}
