import json
import os
import tempfile
from multiprocessing import Process

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from product_scraper_api.spiders.amazon import AmazonCrawlSpider
# ajuste o import acima pro caminho real do seu projeto Scrapy


def _run_spider_process(spider_cls, output_path: str, spider_kwargs: dict):
    settings = get_project_settings()
    settings.set("FEEDS", {output_path: {"format": "json", "encoding": "utf8"}})
    process = CrawlerProcess(settings)
    process.crawl(spider_cls, **spider_kwargs)
    process.start()  # bloqueia até o crawl terminar; reactor próprio deste processo


def run_spider(spider_cls, **spider_kwargs) -> list[dict]:
    fd, output_path = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    os.remove(output_path)  # o Scrapy cria o arquivo ao exportar o feed

    p = Process(target=_run_spider_process, args=(spider_cls, output_path, spider_kwargs))
    p.start()
    p.join()

    if not os.path.exists(output_path):
        return []

    with open(output_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    os.remove(output_path)

    return data


def run_amazon_spider(product_name: str) -> list[dict]:
    return run_spider(AmazonCrawlSpider, product_name=product_name)