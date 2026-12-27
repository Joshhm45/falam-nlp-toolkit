"""Open the Streamlit app in a headless browser and wake it up if it is asleep."""
import re
import sys

from playwright.sync_api import sync_playwright

URL = "https://falamnlptoolkit.streamlit.app"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
    page.wait_for_timeout(10_000)

    wake = page.get_by_role("button", name=re.compile("get this app back up", re.I))
    if wake.count() > 0:
        print("App was asleep, waking it up")
        wake.first.click()
        page.wait_for_timeout(90_000)
        if wake.count() > 0:
            print("Wake-up button is still there, the app did not start")
            sys.exit(1)
    else:
        print("App is awake")

    browser.close()
