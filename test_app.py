import os
import re
import urllib
import json
from importlib.metadata import version
from os import environ
from time import sleep
from playwright.sync_api import sync_playwright, expect

capabilities = {
    'browserName': 'Chrome',
    'browserVersion': 'latest',
    'LT:Options': {
        'platform': os.environ.get("TARGET_OS"),
        'build': 'Playwright Build',
        'name': 'Playwright Test',
        'user': os.environ.get("LT_USERNAME"),
        'accessKey': os.environ.get("LT_ACCESS_KEY"),
        'network': True,
        'video': True,
        'console': True
    }
}

def test_homepage_has_Playwright_in_title_and_get_started_link_linking_to_the_intro_page(playwright):
    playwrightVersion = version("playwright")
    capabilities['LT:Options']['playwrightVersion'] = playwrightVersion
    capabilities['LT:Options']['playwrightClientVersion'] = playwrightVersion
    lt_cdp_url = 'wss://cdp.lambdatest.com/playwright?capabilities=' + urllib.parse.quote(json.dumps(capabilities))
    browser = playwright.chromium.connect(lt_cdp_url)
    page = None
    try:
        page = browser.new_page()
        timeout = 30000
        page.set_default_navigation_timeout(timeout)
        page.set_viewport_size({"width": 1600, "height": 1200})
        page.goto("https://playwright.dev/")
        expect(page).to_have_title(re.compile("Playwright"))
        get_started = page.locator("text=Get Started")
        expect(get_started).to_have_attribute("href", "/docs/intro")
        get_started.click()
        page.wait_for_url(re.compile(".*intro"))
        sleep(2)
        #Lambdatest sample app test
        page.goto('https://www.testmuai.com/selenium-playground/todo-app/')
        # The page is server-rendered: clicks made before React hydrates it are discarded.
        page.wait_for_function(
            "Object.keys(document.getElementById('addbutton') || {}).some(k => k.startsWith('__reactProps'))")
        page.locator("input[name='li1']").click()
        page.locator("input[name='li2']").click()
        page.locator("input[name='li3']").click()
        page.locator("input[name='li4']").click()
        page.locator("input[name='li5']").click()
        page.locator('#sampletodotext').fill('Hypertest LambdaTest')
        page.locator('#addbutton').click()
        page.locator("input[name='li6']").click()
        page.locator('#sampletodotext').fill('Hypertest LambdaTest')
        page.locator('#addbutton').click()
        page.locator("input[name='li7']").click()
        expect(page.locator("li.todo-item")).to_have_count(7)
        for number in range(1, 8):
            assert page.locator(f"input[name='li{number}']").is_checked(), f"li{number} is not checked"
        set_test_status(page, "passed", "All to-do items added and checked")
    except Exception as err:
        print("Error:: ", err)
        if page:
            try:
                set_test_status(page, "failed", str(err))
            except Exception as status_err:
                print("Could not report the status:: ", status_err)
        raise
    finally:
        browser.close()

def set_test_status(page, status, remark):
    page.evaluate("_ => {}",
                  "lambdatest_action: " + json.dumps({"action": "setTestStatus", "arguments": {"status": status, "remark": remark}}))

def clickOnElement(page, name):
    page.locator('[href="/' + name + '"]').first.click()
    sleep(4)

if __name__ == "__main__":
    with sync_playwright() as playwright:
        test_homepage_has_Playwright_in_title_and_get_started_link_linking_to_the_intro_page(playwright)
