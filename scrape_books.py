"""
Project 1: Book Price Scraper
-----------------------------
Site   : https://books.toscrape.com  (practice site made for scraping - legal & safe)
Output : books_data.csv and books_data.xlsx  (use these in Power BI)

Run:
    pip install requests beautifulsoup4 pandas openpyxl
    python scrape_books.py
"""

import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"
TOTAL_PAGES = 50          # site has 50 pages (20 books each = 1000 books)
DELAY_SECONDS = 1         # be polite: wait between requests
HEADERS = {"User-Agent": "Mozilla/5.0 (learning project; contact: your-email@example.com)"}

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def parse_page(html):
    """Extract all books from one page of HTML and return a list of dicts."""
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for item in soup.select("article.product_pod"):
        title = item.h3.a["title"]
        price_text = item.select_one("p.price_color").get_text(strip=True)
        price = float("".join(ch for ch in price_text if ch.isdigit() or ch == "."))
        rating_word = item.select_one("p.star-rating")["class"][1]
        in_stock = "in stock" in item.select_one("p.availability").get_text().lower()
        link = item.h3.a["href"]

        books.append(
            {
                "title": title.strip(),
                "price_gbp": price,
                "rating": RATING_MAP.get(rating_word),
                "in_stock": in_stock,
                "link": "https://books.toscrape.com/catalogue/" + link.replace("../", ""),
            }
        )
    return books


def scrape_all():
    all_books = []
    for page in range(1, TOTAL_PAGES + 1):
        url = BASE_URL.format(page)
        try:
            response = requests.get(url, headers=HEADERS, timeout=15)
            response.raise_for_status()
            response.encoding = "utf-8"          # avoids the 'Â£' symbol problem
        except requests.RequestException as err:
            print(f"Page {page} failed: {err}")
            continue

        books = parse_page(response.text)
        all_books.extend(books)
        print(f"Page {page}/{TOTAL_PAGES} done - {len(books)} books")
        time.sleep(DELAY_SECONDS)
    return all_books


def clean_and_save(books):
    df = pd.DataFrame(books)
    df = df.drop_duplicates(subset="title").reset_index(drop=True)
    df["price_inr_approx"] = (df["price_gbp"] * 110).round(2)   # change rate as needed
    df["price_band"] = pd.cut(
        df["price_gbp"],
        bins=[0, 20, 40, 60],
        labels=["Low (<20)", "Mid (20-40)", "High (40+)"],
    )
    df.to_csv("books_data.csv", index=False)
    df.to_excel("books_data.xlsx", index=False)
    print(f"\nSaved {len(df)} books to books_data.csv and books_data.xlsx")
    print(df.head())


if __name__ == "__main__":
    data = scrape_all()
    clean_and_save(data)
