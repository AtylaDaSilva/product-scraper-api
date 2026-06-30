"""
Spider Scrapy para buscar um produto na Amazon Brasil e extrair
nome, preço e imagem dos resultados da primeira página.

Como rodar:
    pip install scrapy
    scrapy runspider amazon_ps5_spider.py -o resultados_ps5.json

O arquivo resultados_ps5.json será gerado com a lista de produtos em JSON.
"""

import scrapy
from urllib.parse import quote


class AmazonPS5Spider(scrapy.Spider):
    name = "amazon_ps5"
    allowed_domains = ["amazon.com.br"]

    # Produto hardcoded, conforme pedido
    PRODUCT = "Playstation 5"

    custom_settings = {
        # A Amazon bloqueia parte dos bots via robots.txt; desativamos
        # a verificação para conseguir acessar a busca.
        "ROBOTSTXT_OBEY": False,
        "DOWNLOAD_DELAY": 2,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "RETRY_TIMES": 3,
        "USER_AGENT": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "DEFAULT_REQUEST_HEADERS": {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
        },
    }

    async def start(self):
        query = quote(self.PRODUCT)
        url = f"https://www.amazon.com.br/s?k={query}"
        yield scrapy.Request(
            url,
            callback=self.parse,
            headers={"Referer": "https://www.amazon.com.br/"},
        )

    def start_requests(self):
        # Mantido por compatibilidade com versões do Scrapy anteriores
        # à 2.13 (que não possuem o método start() assíncrono).
        query = quote(self.PRODUCT)
        url = f"https://www.amazon.com.br/s?k={query}"
        yield scrapy.Request(
            url,
            callback=self.parse,
            headers={"Referer": "https://www.amazon.com.br/"},
        )

    def parse(self, response):
        self.logger.info(f"Status: {response.status} | URL final: {response.url}")

        # Cada card de produto na página de busca
        results = response.css(
            'div.s-result-item[data-component-type="s-search-result"]'
        )

        if not results:
            self.logger.warning(
                "Nenhum resultado encontrado — a Amazon pode ter "
                "retornado uma página de captcha/bloqueio."
            )
            # Salva o HTML bruto para diagnóstico manual
            debug_path = "debug_response.html"
            with open(debug_path, "wb") as f:
                f.write(response.body)
            self.logger.warning(f"HTML salvo em {debug_path} para inspeção.")

            # Indícios comuns de bloqueio
            if "captcha" in response.text.lower():
                self.logger.error("Detectado CAPTCHA na resposta.")
            if "api-services-support@amazon.com" in response.text:
                self.logger.error(
                    "Página de erro de automação da Amazon detectada "
                    "(Robot Check / Sorry page)."
                )

        for product in results:
            # Nome do produto
            name = product.css("h2 span::text").get()
            if not name:
                name = product.css("h2 a span::text").get()

            # Preço: a Amazon costuma ter um span.a-offscreen com o
            # valor completo já formatado ("R$ 3.999,00")
            price = product.css("span.a-price span.a-offscreen::text").get()
            if not price:
                whole = product.css("span.a-price-whole::text").get()
                fraction = product.css("span.a-price-fraction::text").get()
                if whole:
                    price = f"R$ {whole.strip()},{(fraction or '00').strip()}"

            # Imagem principal do card
            image = product.css("img.s-image::attr(src)").get()

            if name:
                yield {
                    "nome": name.strip(),
                    "preco": price.strip() if price else None,
                    "imagem": image,
                }

    def closed(self, reason):
        self.logger.info(f"Spider finalizado: {reason}")