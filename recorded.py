import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    ## USER INPUT
    ucid = input("UCID: ") # username
    password = input("Password: ") # password
    registrationTerm = input("Registration term: ") # reg term

    ## NJIT LOGIN
    page.goto("https://my.njit.edu")
    page.get_by_role("textbox", name="UCID").click()
    page.get_by_role("textbox", name="UCID").fill(ucid)
    page.get_by_role("textbox", name="UCID").press("Tab")
    page.get_by_role("textbox", name="Password").fill(password)
    page.get_by_role("button", name="Sign in").click()
    page.get_by_role("button", name="Verify").click()

    ## DUO LOGIN

    # set up variables for ease of reading. process explained below in comments of while block
    tryAgain = page.get_by_role("button", name="Try again")
    skipUpdate = page.get_by_role("button", name="Skip for now")
    dontSaveInfo = page.get_by_role("button", name="No, other people use this")
    # continue to further verification
    dashboard = page.get_by_role("link", name="Course Registration - (Banner)")
    
    while not dashboard.is_visible(): # while course registration link on dashboard isn't visible
        if tryAgain.is_visible(): # if try again button visible, then click
            tryAgain.click()
            page.wait_for_timeout(2000) # 2 seconds
        elif skipUpdate.is_visible(): # if skip update button visible, then click
            skipUpdate.click()
            page.wait_for_timeout(2000) # 2 seconds
        elif dontSaveInfo.is_visible(): # if "no, other people use this" button visible, then click
            dontSaveInfo.click()
            page.wait_for_timeout(2000) # 2 seconds
        # further verification needed path? (idk the exact phrasing)

    ## COURSE REGISTRATION
    with page.expect_popup() as page1_info:
        page.get_by_role("link", name="Course Registration - (Banner)").click()
    page1 = page1_info.value
    page1.get_by_role("link", name="Register for Classes You must").click()
    page1.get_by_role("link", name="Select a term...").click()
    page1.get_by_role("combobox", name="Terms Open for Registration", exact=True).fill(registrationTerm) # have the term filled be user input
    page.wait_for_timeout(2000) # 2 seconds, so the directly subsequent .press("Enter") registers
    page1.get_by_role("combobox", name="Terms Open for Registration", exact=True).press("Enter")
    page1.get_by_role("button", name="Continue").click()
    page1.get_by_role("link", name="Plans").click()
    # i could add get_by_role for specific plan, but i would need to collect user input to have that feature
    page1.get_by_role("button", name="Add All").click()
    page1.get_by_role("button", name="Submit").click()

    ## WAIT UNTIL USER INDICATES FINISHED
    while input("Type 'exit' to close window and program: ").strip().lower() != "exit":
        pass
    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
