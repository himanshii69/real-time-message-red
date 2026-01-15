from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import timedelta
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import datetime
import smtplib
import time
import requests
import random 
import json    
import pickle  
import os
import logging

login_username = "Adarsh.jadhav@mindcrew.in"
password = "Mindcrew!@QW"
 
max_daily_urls = 20
daily_count = 0
last_execution = None
counter = False
last_reset_date = None
weekly_limit_timestamp = None
last_checked = None
last_msg_check = None
second_followup = None
third_followup = None
fourth_followup = None
start_date = datetime.date(2025, 2, 3)  # Replace this with the start date of your script
max_limit = 30  # Maximum URLs per day

# Email configuration
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
EMAIL_ADDRESS = 'testing6924@gmail.com'
EMAIL_PASSWORD = 'qahu jzdh hzrz xsyw'
MAIN_RECEIVER = 'himanshi.jain@mindcrewtech.com'
CC_RECEIVER = 'raghuwanshirahul451@gmail.com'

logging.basicConfig(
    level=logging.INFO,  # Log level (INFO, WARNING, ERROR, etc.)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Log format with timestamp
    handlers=[
        logging.StreamHandler(),  # Print logs to terminal
        logging.FileHandler('message_received_logs.txt', mode='a')  # Append logs to a file (app_logs.txt)
    ]
)

def take_screenshot(driver, filename):
    """Takes a screenshot of the current browser window."""
    filepath = os.path.join(os.getcwd(), filename)
    driver.save_screenshot(filepath)
    return filepath

def send_email(subject, message, screenshot_path, to_address, cc_address=None):
    """Sends an email with the specified subject, message, and screenshot."""
    try:
        msg = MIMEMultipart()
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = to_address
        if cc_address:
            msg['Cc'] = cc_address
 
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))
 
        # Attach screenshot
        if screenshot_path:
            with open(screenshot_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename={os.path.basename(screenshot_path)}')
                msg.attach(part)
 
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            recipients = [to_address] + ([cc_address] if cc_address else [])
            server.sendmail(EMAIL_ADDRESS, recipients, msg.as_string())
        logging.info(f"Email sent to {to_address}.")
 
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

def setup_driver(chromedriver_path): 
    options = webdriver.ChromeOptions()
    options.add_experimental_option("detach", True)
    options.add_argument("--start-maximized")  # Specify the custom user profile directory
    options.add_argument("--no-sandbox")  # Specify the custom user profile directory
    options.add_argument("--user-data-dir .")  # Specify the custom user profile directory
    service = Service(chromedriver_path) 
    return webdriver.Chrome(service=service, options=options)

def login(driver):
    global login_username, password
    # Navigate to LinkedIn
    driver.get('https://www.linkedin.com')
    time.sleep(random.randint(15,23))
 
    try:
    # Fill in email and password
        email = driver.find_element(By.XPATH, "//*[@id='session_key']")
        email.click()
 
        time.sleep(random.randint(8,12))
        email.send_keys(login_username)
 
        password = driver.find_element(By.XPATH, "//*[@id='session_password']")
        password.click()
 
        time.sleep(random.randint(8,12))
        password.send_keys("mindcrew@01")
 
        # Click sign in
        sign_in = driver.find_element(By.XPATH, "//*[@id='main-content']/section[1]/div/div/form/div[2]/button")
        sign_in.click()
 
    except:
 
        login_button = driver.find_element(By.XPATH, '//*[@id="main-content"]/section[1]/div/div/a')
        login_button.click()
 
        time.sleep(random.randint(8,12))
 
        email = driver.find_element(By.XPATH, '//*[@id="username"]')
        email.click()
 
        time.sleep(random.randint(8,12))
        email.send_keys(login_username)
 
        password = driver.find_element(By.XPATH, '//*[@id="password"]')
        password.click()
 
        time.sleep(random.randint(8,12))
        password.send_keys("mindcrew@01")
 
        # Click sign in
        sign_in = driver.find_element(By.CLASS_NAME, 'btn__primary--large')
        sign_in.click()

        #time.sleep(120)

        logging.info("Login is done successfully!")

def get_cookies(driver):
    # Extract cookies from the current session
    cookies = driver.get_cookies()

    # Save cookies to a file (pickle format)
    with open('cookies.pkl', 'wb') as file:
        pickle.dump(cookies, file)

    with open('cookies.json', 'w') as json_file:
        json.dump(cookies, json_file, indent=4)

    with open('cookies.json', 'r') as json_file:
        cookies = json.load(json_file)

    formatted_list = []
    for item in cookies:
        # Extract 'name' and 'value' keys and format them as key="value";
        if "name" in item and "value" in item:
            clean_value = item["value"].strip('"')
            formatted_list.append(f'{item["name"]}="{clean_value}";')

    result = " ".join(formatted_list)
    return result
  
def get_profile_by_urn(urn,cookies):
    cookies_dict = dict(item.split("=", 1) for item in cookies.split("; "))
    csrf = cookies_dict.get("JSESSIONID").replace('"',"")
    headers = {
        "accept":"application/vnd.linkedin.normalized+json+2.1",
    "accept-language":"en-US,en;q=0.9",
    "cookie":cookies,
    "csrf-token":csrf,
    "priority":"u=1, i",
    "referer":f"https://www.linkedin.com/in/{urn}/",
    "sec-ch-ua-mobile":'?0',
    "sec-ch-ua":'"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    "sec-ch-ua-platform":'"Windows"',
    "sec-fetch-dest":"empty",
    "sec-fetch-mode":"cors",
    "sec-fetch-site":"same-origin",
    "user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "x-li-lang":"en_US",
    "x-li-page-instance":"urn:li:page:d_flagship3_profile_view_base;2xb1h5DlQryozVedO1nrBw==",
    "x-li-pem-metadata":"Voyager - Profile=profile-tab-initial-cards",
    "x-li-track":'{"clientVersion":"1.13.28417","mpVersion":"1.13.28417","osName":"web","timezoneOffset":5.5,"timezone":"Asia/Calcutta","deviceFormFactor":"DESKTOP","mpName":"voyager-web","displayDensity":1,"displayWidth":1366,"displayHeight":768}',
    "x-restli-protocol-version":"2.0.0"
    }
    response = requests.get(f"https://www.linkedin.com/voyager/api/graphql?includeWebMetadata=true&variables=(profileUrn:urn%3Ali%3Afsd_profile%3A{urn})&queryId=voyagerIdentityDashProfileCards.9bf46b2bf1d0d48cbfb7de5da28360be",headers=headers).json()          
    for variable in response["included"]:
        if variable.get("$type") == "com.linkedin.voyager.dash.identity.profile.Profile" and variable.get("entityUrn") == f"urn:li:fsd_profile:{urn}":
            return variable.get("publicIdentifier")


def get_new_messages_list(cookies):
    cookies_dict = dict(item.split("=", 1) for item in cookies.split("; "))
    csrf = cookies_dict.get("JSESSIONID").replace('"',"")
    headers = {
        "accept":"application/graphql",
    "accept-language":"en-US,en;q=0.9",
    "cookie":cookies,
    "csrf-token":csrf,
    "priority":"u=1, i",
    # "referer":"https://www.linkedin.com/messaging/thread/2-N2EwYzE2NjktMmFjMy00ZTRmLWJmYWMtMjQ3NDhjMTJhZjRlXzAxMw==/",
    "referer":"https://www.linkedin.com/messaging/thread/2-N2I0MzQ2MDAtZDczNC00MDRkLWE1ODctOGJlY2ZmNTljNzY1XzEwMA==/",
    "sec-ch-ua-mobile":'?0',
    "sec-ch-ua":'"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
    "sec-ch-ua-platform":"Windows",
    "sec-fetch-dest":"empty",
    "sec-fetch-mode":"cors",
    "sec-fetch-site":"same-origin",
    "user-agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "x-li-lang":"en_US",
    "x-li-page-instance":"urn:li:page:d_flagship3_messaging_conversation_detail;VD01lkg+QoSKsIyIasGrig==",
    "x-li-track":'{"clientVersion":"1.13.28417","mpVersion":"1.13.28417","osName":"web","timezoneOffset":5.5,"timezone":"Asia/Calcutta","deviceFormFactor":"DESKTOP","mpName":"voyager-web","displayDensity":1,"displayWidth":1366,"displayHeight":768}',
    "x-restli-protocol-version":"2.0.0"
    }
    # response = requests.get("https://www.linkedin.com/voyager/api/voyagerMessagingGraphQL/graphql?queryId=messengerConversations.7b27164c5517548167d9adb4ba603e55&variables=(mailboxUrn:urn%3Ali%3Afsd_profile%3AACoAAEIlA1cBYSvE0eRGAZmReHBEe1nIk83OTwQ)",headers=headers).text
    response = requests.get("https://www.linkedin.com/voyager/api/voyagerMessagingGraphQL/graphql?queryId=messengerConversations.79f5a7753e548d86a69eadd8c64b83e0&variables=(mailboxUrn:urn%3Ali%3Afsd_profile%3AACoAAEiHYoUBLLezaP-8yg3x4lrjrI4HjoKDFsk)",headers=headers).text
    response = json.loads(response)
    participants = response["data"]["messengerConversationsBySyncToken"]["elements"]
    unread_profiles = []
    for participant in participants:
        try:
            if participant.get("read") is False and participant["creator"]["participantType"]["member"]["distance"] != 'OUT_OF_NETWORK' and participant["conversationParticipants"][1]["participantType"]["member"]["firstName"]["text"] != "Adarsh" and participant["conversationParticipants"][1]["participantType"]["member"]["lastName"]["text"] != "Jadhav":
                unread_profiles.append(participant["conversationParticipants"][1]["hostIdentityUrn"].split(":")[-1])
            else:
                if participant.get("read") is False and participant["creator"]["participantType"]["member"]["distance"] != 'OUT_OF_NETWORK' and participant["conversationParticipants"][0]["participantType"]["member"]["firstName"]["text"] != "Adarsh" and participant["conversationParticipants"][0]["participantType"]["member"]["lastName"]["text"] != "Jadhav":
                    unread_profiles.append(participant["conversationParticipants"][0]["hostIdentityUrn"].split(":")[-1])
        except Exception as e:
            logging.error(e)
    return unread_profiles

def is_url_processed(full_url, processed_file):
    """Check if a URL is already processed by reading the file."""
    if os.path.exists(processed_file):
        with open(processed_file, "r") as file:
            processed_urls = file.read().splitlines()
            return full_url in processed_urls
    return False

def api_call(url, linkedin_id):    
    payload = {"linkedIn_id" : linkedin_id, "linkedIn_user" : "Adarsh"}
    response = requests.post(url, json=payload)
    logging.info(f"Api called for : {url} and this is the response : {response.text}")
    return response

def mark_url_as_processed(full_url, processed_file):
    """Mark a URL as processed by appending it to the file."""
    with open(processed_file, "a") as file:
        file.write(full_url + "\n")

def check_new_messages(cookies):
    processed_file = "/Users/gs/Documents/streaming-now-developed/processed_urls.txt"
    profiles = get_new_messages_list(cookies)

    if profiles:
        try:
            for i in profiles:
                url = get_profile_by_urn(i, cookies)
                if url:
                    full_url = f"https://www.linkedin.com/in/{url}"
                    print(full_url)

                    if not is_url_processed(full_url, processed_file):
                        api_call("https://app.leadhack.info:3000/api/admin/updateLinkedInIdAutomationInProcess", full_url)
                        mark_url_as_processed(full_url, processed_file)  # Mark as processed
                        logging.info(f"Message received from this person : {full_url}")
                        send_email(
                            subject="Message received",
                            message=f"Hi, Message received from this person on Twinkle's account : {full_url} ",
                            screenshot_path=None,
                            MAIN_RECEIVER = MAIN_RECEIVER,
                            CC_RECEIVER = CC_RECEIVER,
                        )
                    else:
                        logging.info(f"URL already processed: {full_url}")

        except Exception as e:
            logging.info("No new messages!")
            logging.error(e)
    else:
        logging.info("So far no new messages!")
        
def random_periodic_task(driver):
    logging.info("Running periodic task...")
    network_tab = driver.find_element(By.XPATH, '//*[@id="global-nav"]/div/nav/ul/li[2]/a')
    network_tab.click()
    time.sleep(5)
    driver.back()

def main():
    global daily_count, max_daily_urls, last_execution, counter, last_reset_date, last_checked, last_msg_check, second_followup, third_followup, fourth_followup
    chromedriver_path = "/Users/gs/Downloads/chromedriver-mac-x64 2/chromedriver"

    #chromedriver_path = r"C:\Users\MindCrew\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
    driver = setup_driver(chromedriver_path)
    
    login(driver)
    cookies = get_cookies(driver)
    
    last_periodic_run = time.time()
    delay = random.randint(1500, 1800)

    # Keep the script running
    while True: 
        current_time = time.time()
        # Run periodic task if time passed
        if current_time - last_periodic_run >= delay:
            random_periodic_task(driver)
            last_periodic_run = current_time
            delay = random.randint(1500, 1800)  # Set new random delay
            logging.info(f"Next periodic run scheduled in {delay // 60} minutes.")
        try:
            try:
                # Attempt to find the header directly on the default page
                header = driver.find_element(By.XPATH, '//*[@id="msg-overlay"]/div[1]/header')
            except:
                try:
                    # Wait for iframe and switch to it
                    iframe = WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "iframe")))
                    driver.switch_to.frame(iframe)
                    header = driver.find_element(By.XPATH, '//*[@id="msg-overlay"]/div[1]/header')
                except:
                    # If iframe doesn't appear or any other error occurs, switch to default content
                    driver.switch_to.default_content()
                    continue  # Continue with the next iteration of the loop and try again to find the header
                    
            count = header.find_element(By.XPATH, '//*[@id="msg-overlay"]/div[1]/header/div[2]')
            counter = count.find_element(By.XPATH, '//*[@id="msg-overlay"]/div[1]/header/div[2]/mark')
            if counter.text:
                print("found new message voilaaaa")
                check_new_messages(cookies)
                header.click()
                header.click()
        except:
            print("sleepinggggg")
            time.sleep(3)
            
if __name__ == "__main__":
    main()