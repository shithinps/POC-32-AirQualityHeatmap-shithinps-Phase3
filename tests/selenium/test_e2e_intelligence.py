import os
import time
import unittest
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_URL = os.environ.get("APP_BASE_URL", "http://localhost:3000").rstrip("/")
SHOTS = Path("docs/screenshots")


class TestIntelligenceE2E(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SHOTS.mkdir(parents=True, exist_ok=True)
        opts = Options()
        opts.add_argument("--headless=new")
        opts.add_argument("--window-size=1440,900")
        opts.add_argument("--no-sandbox")
        opts.add_argument("--disable-dev-shm-usage")
        opts.set_capability("goog:loggingPrefs", {"browser": "SEVERE"})
        cls.driver = webdriver.Chrome(options=opts)
        cls.wait = WebDriverWait(cls.driver, 25)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "driver"):
            cls.driver.quit()

    def test_full_operational_to_intelligence_journey(self):
        d, w = self.driver, self.wait

        # 1. Open existing operational view
        d.set_window_size(1440, 900)
        d.get(f"{BASE_URL}/")
        w.until(EC.presence_of_element_located((By.LINK_TEXT, "Data Intelligence")))
        select_el = w.until(EC.presence_of_element_located((By.TAG_NAME, "select")))
        Select(select_el).select_by_value("India")
        time.sleep(2.0)
        d.save_screenshot(str(SHOTS / "operational_desktop.png"))
        self.assertIn("ACTIVE STATIONS", d.page_source)

        # 2. Navigate to Data Intelligence
        d.find_element(By.LINK_TEXT, "Data Intelligence").click()
        w.until(EC.url_contains("/data-intelligence"))
        badge = w.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="freshness-badge"]')))
        self.assertIn("v1.0.0", badge.text)
        self.assertIn("Track A", d.page_source)
        cards = d.find_elements(By.CSS_SELECTOR, '[data-testid="summary-card"]')
        self.assertEqual(len(cards), 6)
        time.sleep(0.5)
        d.save_screenshot(str(SHOTS / "data_intelligence_desktop.png"))

        # 3. Check Track A breakdown tabs (including absent hazardous tier)
        d.find_element(By.CSS_SELECTOR, '[data-testid="tab-cities"]').click()
        w.until(lambda drv: "New Delhi" in drv.page_source)
        d.find_element(By.CSS_SELECTOR, '[data-testid="tab-aqi"]').click()
        w.until(lambda drv: "ABSENT" in drv.page_source and "Hazardous" in drv.page_source)
        d.find_element(By.CSS_SELECTOR, '[data-testid="tab-stations"]').click()
        w.until(lambda drv: "AQ-00801" in drv.page_source)
        d.find_element(By.CSS_SELECTOR, '[data-testid="tab-countries"]').click()

        # 4. Filter results and inspect evidence drawer
        search = w.until(EC.presence_of_element_located((By.ID, "di-search")))
        search.clear()
        search.send_keys("egypt")
        inspect_btn = w.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '[data-testid="inspect-RES-0001"]')))
        inspect_btn.click()
        def _wait_evidence_loaded(drv):
            try:
                el = drv.find_element(By.CSS_SELECTOR, '[data-testid="evidence-panel"]')
                return el if "154.55" in el.text else False
            except (NoSuchElementException, StaleElementReferenceException):
                return False

        panel = w.until(_wait_evidence_loaded)
        self.assertIn("154.55", panel.text)
        self.assertIn("limitation", panel.text.lower())
        time.sleep(0.3)
        d.save_screenshot(str(SHOTS / "evidence_panel_desktop.png"))
        d.find_element(By.CSS_SELECTOR, '[aria-label="Close evidence panel"]').click()

        # 5. Verify empty state and clear filters recovery
        search.clear()
        search.send_keys("zzz_no_match_xyz")
        empty = w.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="results-empty"]')))
        self.assertIn("No matching intelligence results", empty.text)
        empty.find_element(By.TAG_NAME, "button").click()
        w.until(EC.presence_of_element_located((By.CSS_SELECTOR, '[data-testid="results-table"]')))

        # 6. Verify methodology & limitations panels
        self.assertTrue(d.find_element(By.CSS_SELECTOR, '[data-testid="methodology-panel"]').is_displayed())
        self.assertTrue(d.find_element(By.CSS_SELECTOR, '[data-testid="limitations-panel"]').is_displayed())

        # 7. Mobile viewport snapshot (390x844)
        d.set_window_size(390, 844)
        d.execute_script("window.scrollTo(0, 0);")
        time.sleep(0.4)
        d.save_screenshot(str(SHOTS / "data_intelligence_mobile.png"))
        scroll_w = d.execute_script("return document.documentElement.scrollWidth;")
        print(f"MOBILE_SCROLL_WIDTH={scroll_w}")

        # 8. Return to Operational View and confirm no regression
        d.set_window_size(1440, 900)
        d.find_element(By.LINK_TEXT, "Operational View").click()
        w.until(lambda drv: drv.current_url.rstrip("/") == BASE_URL)
        w.until(EC.presence_of_element_located((By.TAG_NAME, "select")))

        severe = d.get_log("browser")
        print(f"BROWSER_SEVERE_LOGS={len(severe)}")
        for entry in severe:
            print("CONSOLE_SEVERE:", entry.get("message", "")[:220])


if __name__ == "__main__":
    unittest.main()
