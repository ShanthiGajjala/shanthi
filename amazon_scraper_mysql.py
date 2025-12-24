# ==============================
# AMAZON SMART WATCH SCRAPER
# Selenium → Pandas → MySQL
# ==============================

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import mysql.connector
import time

# ------------------------------
# SELENIUM SETUP
# ------------------------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
options.add_argument("--disable-blink-features=AutomationControlled")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

# ------------------------------
# SCRAPING CONFIG
# ------------------------------
BASE_URL = "https://www.amazon.in/s?k=smart+watches"
PAGES = 3

data = []

# ------------------------------
# SCRAPE AMAZON
# ------------------------------
for page in range(1, PAGES + 1):
    print(f"\nScraping Page {page}")
    driver.get(f"{BASE_URL}&page={page}")
    time.sleep(5)

    products = driver.find_elements(By.XPATH, "//div[@data-component-type='s-search-result']")
    print("Products found:", len(products))

    for product in products:
        try:
            name = product.find_element(By.XPATH, ".//h2").text
        except:
            name = None

        try:
            price = product.find_element(By.CLASS_NAME, "a-price-whole").text
        except:
            price = None

        try:
            rating = product.find_element(By.CLASS_NAME, "a-icon-alt").get_attribute("innerHTML")
        except:
            rating = None

        try:
            image_url = product.find_element(By.XPATH, ".//img").get_attribute("src")
        except:
            image_url = None

        brand = name.split()[0] if name else None

        data.append({
            "Name": name,
            "Brand": brand,
            "Price": price,
            "Rating": rating,
            "Image URL": image_url,
            "Page": page
        })

driver.quit()

# ------------------------------
# CREATE DATAFRAME
# ------------------------------
df = pd.DataFrame(data)
print("\nDataFrame Preview:")
print(df.head())

# ------------------------------
# CLEAN DATA
# ------------------------------
df["Price"] = df["Price"].astype(str).str.replace(",", "", regex=True)
df["Price"] = pd.to_numeric(df["Price"], errors="coerce")

# ------------------------------
# MYSQL CONNECTION
# ------------------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Shanthi@2002",
    database="amazon_scraper"
)
cursor = conn.cursor()

# ------------------------------
# INSERT INTO MYSQL
# ------------------------------
insert_query = """
INSERT INTO smart_watches
(name, brand, price, rating, image_url, page)
VALUES (%s, %s, %s, %s, %s, %s)
"""

for _, row in df.iterrows():
    cursor.execute(insert_query, (
        row["Name"],
        row["Brand"],
        row["Price"],
        row["Rating"],
        row["Image URL"],
        row["Page"]
    ))

conn.commit()
print("Data inserted into MySQL successfully!")

# ------------------------------
# CLOSE CONNECTION
# ------------------------------
cursor.close()
conn.close()
