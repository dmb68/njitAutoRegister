import re
from playwright.sync_api import Playwright, sync_playwright, expect
import time
from datetime import datetime, timedelta

def wait_until(hhmm): 
    """Wait until a 24-hour time such as "07:30"."""
    # find current time
    now = datetime.now()

    # get target time
    t = datetime.strptime(hhmm, "%H:%M")
    target = now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
    shiftedTarget = target + timedelta(seconds=2)

    if target <= now:              # already passed today
        print("Already past target time! starting now")
        return

    print("Waiting until", shiftedTarget)
    while datetime.now() < shiftedTarget:
        time.sleep(0.5)

def getRegistrationTerm():
    ################## input sPrIng -> return 2027 Spring
    inputPrint = "- Registration Term (spring, summer, fall, or winter): "
    term = input(inputPrint).strip().lower()

    # check if format is correct
    notCorrect = True
    while notCorrect:
        if term == "spring":
            notCorrect = False
        elif term == "summer":
            notCorrect = False
        elif term == "fall":
            notCorrect = False
        elif term == "winter":
            notCorrect = False
        else:
            inputPrint = "You must enter one of four seasons(spring, summer, fall, or winter): "
            term = input(inputPrint).strip().lower()
    
    # convert to value required by course registration UI
    # i want to take an input of a season and find the year that the season next occurs in
    ################## input sPrIng -> return 2027 Spring

    

    ## my strat is to move from foundational issues like num of tokens, then to more complex issues that wouldn't occur if the previous foundational issue wasn't correct
    ## or i could simplify by just having them enter one of four seasons, then having it auto convert to appropriate Year Season format
    # while notCorrect
        # if term is "spring", then notCorrect is false
        # elif

    ##########3 i need to capitalize at the end!!!!

def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    ## USER INPUT
    ucid = input("- UCID: ") # username
    password = input("- PASSWORD: ") # password
    registrationTerm = input("- REGISTRATION TERM\n\nFormat:\nYear Season\n2027 Spring\n2026-2027 Winter\n\nEnter registration term: ") # reg term
    targetTime = input("- TARGET TIME\nThis program logs in, passes duo, and gets to the course registration page, then waits to actually register for the courses.\nIt waits until the time you enter here.\n\nTo ensure correct functioning, enter your time in 24-hr time(military time) and formatted correctly\n\nFormat:\n8AM -> 08:00\n8PM -> 20:00\n7:30PM -> 19:30\n\nEnter target time: ") # the time that the program will wait until to run the registration section of this program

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

    wait_until(targetTime) # wait until target time (will start 2s after target time)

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
