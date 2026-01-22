import time
import logging

import pandas as pd
from typing import Optional, List

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import cmc_lib

# get module logger
logger = logging.getLogger(__name__)

# constants
CMC_BASE_URL: str = "https://coinmarketcap.com/historical/"
SLEEP_PAGE_LOAD: int = 2
SCROLL_PAUSE_TIME_IN_SECS: int = 2
SCROLL_INCREMENT_IN_PX: int = 1000


def create_driver() -> webdriver.Chrome:
    """
    Create and configure a Chrome WebDriver instance.

    Returns
    -------
    webdriver.Chrome
        Configured Chrome WebDriver instance.
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # Run headless Chrome
    options.add_argument("--lang=en-US")  # Set the language to English (United States)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver


def scroll_page(driver: webdriver.Chrome) -> None:
    """
    Scroll the page to load all dynamic content.

    Parameters
    ----------
    driver : webdriver.Chrome
        Configured Chrome WebDriver instance.

    Notes
    -----
    This function scrolls the page incrementally until no new content is loaded.
    """
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        driver.execute_script(f"window.scrollBy(0, {SCROLL_INCREMENT_IN_PX});")
        time.sleep(SCROLL_PAUSE_TIME_IN_SECS)
        new_height = driver.execute_script("return document.body.scrollHeight")
        if new_height == last_height:
            break
        last_height = new_height


def parse_table(soup: BeautifulSoup) -> Optional[pd.DataFrame]:
    """
    Parse the table content from the BeautifulSoup object.

    Parameters
    ----------
    soup : BeautifulSoup
        BeautifulSoup object containing the parsed HTML.

    Returns
    -------
    Optional[pd.DataFrame]
        DataFrame containing the parsed table data, or None if no table is found.

    Notes
    -----
    This function extracts the table headers and rows from the last table in the main content div.
    """
    main_content = soup.find('div', class_='cmc-table-listing')
    tables = main_content.find_all('table')
    if not tables:
        return None

    table = tables[-1]
    headers: List[str] = [header.text.strip() for header in table.find('thead').find_all('th')]
    rows: List[List[str]] = [[cell.text.strip() for cell in row.find_all('td')] for row in table.find('tbody').find_all('tr')]

    return pd.DataFrame(rows, columns=headers)


def get_snapshot_selenium(driver: webdriver.Chrome, snap_date: str) -> Optional[pd.DataFrame]:
    """
    Fetch and parse cryptocurrency snapshot data from CoinMarketCap for a given date.

    Parameters
    ----------
    driver : webdriver.Chrome
        Configured Chrome WebDriver instance.
    snap_date : str
        Date of the snapshot in 'YYYYMMDD' format.

    Returns
    -------
    Optional[pd.DataFrame]
        DataFrame containing the scraped snapshot data, or None if an error occurred.

    Notes
    -----
    This function uses Selenium to load the page and scroll through it,
    then uses BeautifulSoup to parse the HTML content.
    It extracts cryptocurrency data from the table on the historical snapshot page.
    """
    try:
        driver.get(f"{CMC_BASE_URL}{snap_date}")
        time.sleep(SLEEP_PAGE_LOAD)  # Allow the initial page to load completely
        scroll_page(driver)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        df_snap = parse_table(soup)
    except Exception as e:
        logger.error(f"An unexpected error occurred while scraping the snapshot date '{snap_date}'. Error: {e}")
        return None
    else:
        logger.info(f"Successfully scraped the snapshot date '{snap_date}'.")
        return df_snap


def main(sdate = '20250823'):
    dvr = create_driver()
    snapshot_date = sdate
    # snapshot_date = '20200529'
    df_snapshot = get_snapshot_selenium(dvr, snapshot_date)
    # if df_snapshot is not None:
    #     print(df_snapshot.head())
    dvr.quit()
    df_cleaned = cmc_lib.process_df(df_snapshot)
    return df_cleaned


if __name__ == '__main__':
    main()
