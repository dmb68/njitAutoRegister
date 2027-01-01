import re
from playwright.sync_api import Playwright, sync_playwright, expect
import time
from datetime import datetime, timedelta

def wait_until(datetimeObject): 
    """Wait until a 24-hour time such as "07:30"."""
    # find current time
    now = datetime.now()

    # get target time
    t = datetimeObject
    target = now.replace(hour=t.hour, minute=t.minute, second=0, microsecond=0)
    shiftedTarget = target + timedelta(seconds=2)

    if target <= now: # already passed today
        print("Already past target time! starting now")
        return

    # wait until registration/targeted time
    print("Waiting until", shiftedTarget)
    while datetime.now() < shiftedTarget:
        time.sleep(0.5)

def getRegistrationTerm():
    """Checks if user input for term is correct"""
    validSeasons = {"spring", "summer", "fall", "winter"}
    inputPrint = "Registration Term (spring, summer, fall, or winter): "
    term = input(inputPrint).strip().lower()

    # check if format is correct
    while term not in validSeasons:
        inputPrint = "You must enter one of four seasons (spring, summer, fall, or winter): "
        term = input(inputPrint).strip().lower()
    
    # once correct, return
    return term

def getRegistrationTime():
    """Checks if user input for registration opening time is correct"""
    
    inputPrint = "What time does registration open? (24-hour time HH:MM): "
    while True:
        try:
            regTime = datetime.strptime(input(inputPrint).strip(), "%H:%M") # try to create datetime object
        except ValueError: # if there is a ValueError, then time isn't correct 
            print("Your entered time must follow the format HH:MM (ex. 02:19)")
            continue # start at beginning of loop
        
        milTime = input(f"That's {regTime.strftime('%I:%M %p')}. Correct? (y/n): ").strip().lower() # have user confirm their entered time is correct and in 24-h format
        if milTime == "n": # if they say it isn't correct, then print hint and start at beginning of loop
            print("Your entered time must be in 24-hour time (8:13PM -> 20:13)")
        elif milTime == "y": # if they say it is correct, then return registration-time datetime object
            return regTime

def run(playwright: Playwright) -> None:
    ## PRINT PREFACE
    prompt = (
        "NJIT AUTO REGISTRATION PROGRAM\n\n"
        "This program's aim is to quickly register for NJIT classes as soon as registration opens.\n"
        "It does this by using a local automated browser to\n"
        "(1) log into njit account\n"
        "(2) nav to the course registration page\n"
        "(3) wait until registration opens\n"
        "(4) register for classes by applying your precreated class registration plan\n\n"
        "So to ensure that the program runs correctly,\n"
        "(1) you should have already created a course registration plan for the term you are using this program to register for\n"
        "(2) have exactly one plan for that term\n"
        "(3) start the program ~5m before your registration time, so you have enough time to login\n\n"
        "type 'run' to run the program or 'exit' to exit the program: "
    )

    # checks if the user wants to continue or exit the program
    choice = input(prompt).strip().lower()
    while True:
        if choice not in {"run", "exit"}: 
            choice = input("Type 'run' or 'exit': ").strip().lower()
            continue
        elif choice == "exit":
            return
        else:
            break

    ## USER INPUT
    ucid = input("\nUCID: ") # username
    password = input("Password: ") # password
    registrationTerm = getRegistrationTerm() 
    registrationTime = getRegistrationTime() # the time that the program will wait until to run the registration section of this program

    ## SETUP PLAYWRIGHT BROWSER
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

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

    wait_until(registrationTime) # wait until target time (will start 2s after target time)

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