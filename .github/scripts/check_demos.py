"""Opens every live demo like a visitor would. Wakes it if it is asleep, and fails if it does not show its page."""
import sys

from playwright.sync_api import sync_playwright

DEMOS = {
    "https://vieraugen-a8cbeddk3ovbhqurz7t9aq.streamlit.app/": "VierAugen",
    "https://gourav-retention-planner.streamlit.app/": "Retention planner",
    "https://gourav-power-ledger.streamlit.app/": "Power",
    "https://gcp-predictive-maintenance-platform-8njlzcvaaohugblz6jsgfp.streamlit.app/": "maintenance",
    "https://gouravss-bmw-strategic-intelligence.hf.space/": "BMW",
}


def visible(page, word):
    """Streamlit shows the app inside a frame, so look in all frames."""
    for frame in page.frames:
        try:
            if word.lower() in frame.locator("body").inner_text(timeout=2000).lower():
                return True
        except Exception:
            pass
    return False


def check(browser, url, word):
    page = browser.new_page()
    try:
        page.goto(url, timeout=60_000)
        wake = page.get_by_role("button", name="get this app back up")
        asleep = False
        for _ in range(40):
            if not asleep and wake.count():
                wake.first.click()
                asleep = True
            elif visible(page, word):
                page.wait_for_timeout(3000)
                return "was asleep, awake now" if asleep else "awake"
            page.wait_for_timeout(5000)
        return None
    finally:
        page.close()


with sync_playwright() as p:
    browser = p.chromium.launch()
    broken = 0
    for url, word in DEMOS.items():
        try:
            result = check(browser, url, word)
        except Exception as error:
            result = None
            print(type(error).__name__)
        print(f"{url}  {result or 'DOES NOT OPEN'}")
        broken += result is None
    browser.close()
sys.exit(1 if broken else 0)
