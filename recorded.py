import re
from playwright.sync_api import Playwright, sync_playwright, expect


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://eis-prod.ec.njit.edu/samlsso?SAMLRequest=nVPLbtswEPwVgXdRDz9UEbYDVUZRA2lr2G4OuRQbct0wpUiVSyXu3xeWrcKHxgdfubuzszPD2d2hMdEretLOzlnGU3a3mBE0phVVF57tBn93SCE6NMaS6Atz1nkrHJAmYaFBEkGKbfXlXuQ8Fa13wUlnWLRaztmP0XSPkw8gp%2BlkjwiTdIxFBk%2B5LMqiHKmiLMbjDECy6GEgkfOURSuiDleWAtgwZ3maT%2BMsj0fZLs%2FFaCqygqfl9JFF6%2FO6j9oqbX9e5%2FZ0aiLxebdbx%2Btv2x2LlkhBWwj96ucQWhJJgpri1jvFUXL7ogNH1YnxeJQcBSByLKqI0B%2BHamepa9Bv0b9qid839xcwiDG0mmdpmk44GtNJDVYa1ykuXdOj9XuS4H6hZSflRX%2B7v5D8%2BlUwUGELPLToNVqJ9kW7UOblLLmAHJz9Cg2ulmtntPxzi7OVMe6t9ggB5yz4Dln0yfkGwvsAGc%2F6F63ifd8qsAFtKqU8ErFkoHbOG6o%2BfbWzAQ83pa92TQte09FWPIAMg7qXwLUBog3ub9H6apsU8giNJNZA9Oa8OgYVZUC182CpdT6crfkfn8Wp9o4c%2F6qXP3TxFw%3D%3D&RelayState=eyJ0ZW5hbnRJZCI6Ijg0OTk1YmI0LTc5NzYtNDhiMy1iYzQ0LWNkYzE5NTRkYTIyYiIsImFjY291bnRJZCI6IjAwMUcwMDAwMDBpSG1wNElBQyIsImp3dENhbGxiYWNrVXJsIjoiaHR0cHM6Ly9leHBlcmllbmNlLmVsbHVjaWFuY2xvdWQuY29tL25qaW90OTI5L2F1dGgvY2FsbGJhY2s%2FbG9naW5UeElkPWZlNTQ5YzJiLWI2YjctNDQ0NS1iMzk2LWEyNDM4NTYyMzI5ZSIsImlkcExvZ291dFVybCI6Imh0dHBzOi8vZXhwZXJpZW5jZS5lbGx1Y2lhbmNsb3VkLmNvbS9pZHAtbG9nb3V0IiwidG9rZW5WZXJzaW9uIjoiMS4xLjAiLCJzaWduYXR1cmUiOiI4MGMyYTViNGYxNTVmNTE3OTA1OWQzOTFjMjBhZTA2MDRmMTEzZDBiMTVkNzk4YWIxYmE2MTQ0YWI5MmNlZjFiIn0%3D&SigAlg=http%3A%2F%2Fwww.w3.org%2F2001%2F04%2Fxmldsig-more%23rsa-sha256&Signature=gzzPU4Y0jSBc4TQUxIdeAAiHicHHXa6nk3f2ks32Z2Sq%2B%2BmvxbEP%2FwJeqbj79lwMfUoaOTFlxubcD61xju8oqQG91tiT712YiJyTRKOTHxMpYoi9Lzosm53DJ0AALrY7pdw%2BIYBr%2B0AlR9BCk7t9ti8O7YNYV04kckt45xu7QanOg1vk%2FhKtmzpg2CUGPxjO%2FiwSQUlLc2E24WKPjF9Hb1kBxiro9YbA8TMUty%2FmIsO4BC9pEmEdlnqciuVoLjOksui2ogjkY1fEpncTJwgMXzzON5wSGbodX5zbWVwZ1qvBNdVACTSs%2F48Xxki3kuYeS%2Fmq8oazm8vnQFuXJvlIyQ%3D%3D")
    page.goto("https://login.njit.edu/app/njit_elluciancloudeis_2/exk1y3vqofgB3ZoBF1d8/sso/saml")
    page.get_by_role("textbox", name="UCID").click()
    page.get_by_role("textbox", name="UCID").fill("[username]") # have the ucid filled be user input
    page.get_by_role("textbox", name="UCID").press("Tab")
    page.get_by_role("textbox", name="Password").fill("[password]") # have the password filled be user input
    page.get_by_role("button", name="Sign in").click()
    page.get_by_role("button", name="Verify").click()
    # within the duo section below, there is some variability in the sequence of events, so i'll have to figure out how to deal with that
    page.get_by_role("button", name="Skip for now").click()
    page.get_by_role("button", name="No, other people use this").click()
    page.goto("https://eis-prod.ec.njit.edu/samlsso?sessionDataKey=487246cc-9aa9-4ed3-ab65-ef358122a153")
    page.goto("https://eee-api.10005.elluciancloud.com/saml-prod/token")
    page.goto("https://experience.elluciancloud.com/njiot929/")
    with page.expect_popup() as page1_info:
        page.get_by_role("link", name="Course Registration - (Banner)").click()
    page1 = page1_info.value
    page1.get_by_role("link", name="Register for Classes You must").click()
    page1.get_by_role("combobox", name="Terms Open for Registration", exact=True).fill("[Term]") # have the term filled be user input
    page1.get_by_role("combobox", name="Terms Open for Registration", exact=True).press("Enter")
    page1.get_by_role("button", name="Continue").click()
    page1.get_by_role("link", name="Plans").click()
    # i could add get_by_role for specific plan, but i would need to collect user input to have that feature
    page1.get_by_role("button", name="Add All").click()
    page1.get_by_role("button", name="Submit").click()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
