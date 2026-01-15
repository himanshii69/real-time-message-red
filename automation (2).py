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

login_username = ""
password = ""
 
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
EMAIL_PASSWORD = 'stgk buzj gmlu sike'
MAIN_RECEIVER = 'himanshi.jain@mindcrewtech.com'
CC_RECEIVER = 'raghuwanshirahul451@gmail.com'

logging.basicConfig(
    level=logging.INFO,  # Log level (INFO, WARNING, ERROR, etc.)
    format='%(asctime)s - %(levelname)s - %(message)s',  # Log format with timestamp
    handlers=[
        logging.StreamHandler(),  # Print logs to terminal
        logging.FileHandler('app_logs.txt', mode='a')  # Append logs to a file (app_logs.txt)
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
        password.send_keys("Honey@246")
 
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
        password.send_keys("Honey@246")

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
  
def api_call(url, linkedin_id):    
    payload = {"linkedIn_id" : linkedin_id, "linkedIn_user" : "Twinkle"}
    response = requests.post(url, json=payload,verify=False)
    logging.info(f"Api called for : {url} and this is the response : {response.text}")
    return response

def fetch_data_from_api(url, payload):
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()  # Raise an HTTPError if the response code is not 200
        data = response.json()
        if data["status"]:
            return data["data"]
        else:
            logging.error(f"API Error: {data['message']}")
            return []
    except Exception as e:
        logging.error(f"Error fetching data from API: {e}")
        return []
    
def get_list_of_connections_from_network_tab(cookies):
    cookies_dict = dict(item.split("=", 1) for item in cookies.split("; "))
    csrf = cookies_dict.get("JSESSIONID").replace('"',"")  
    base_api_url = "https://www.linkedin.com/voyager/api/relationships/dash/connections?decorationId=com.linkedin.voyager.dash.deco.web.mynetwork.ConnectionListWithProfile-16&count=15&q=search&sortType=RECENTLY_ADDED&start=0"
    headers = {
        "cache-control":"no-cache, no-store",
        "accept":'application/vnd.linkedin.normalized+json+2.1',
        "accept-language":'en-US,en;q=0.9',
        "cookie":cookies,
        "csrf-token":csrf,
        "user-agent":'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36',
        "accept-encoding":'gzip, deflate, br, zstd',
        "connection":'keep-alive',
        "priority":"u=1, i",
        "referer":"https://www.linkedin.com/mynetwork/invite-connect/connections/",
        "sec-ch-prefers-color-scheme":"dark",
        "sec-ch-ua":'Chromium";v="134", "Not:A-Brand";v="24", "Google Chrome";v="134',
        "sec-ch-ua-mobile":'?0',
        "sec-ch-ua-platform":"macOS",
        "sec-fetch-dest":"empty",
        "sec-fetch-mode":"cors",
        "sec-fetch-site":"same-origin",
        "x-li-lang":"en_US",
        "x-li-page-instance":'urn:li:page:d_flagship3_people_connections;hpH/Bt6sRj+VFwLbuUUv/Q==',
        "x-li-track":'{"clientVersion":"1.13.32393","mpVersion":"1.13.32393","osName":"web","timezoneOffset":5.5,"timezone":"Asia/Calcutta","deviceFormFactor":"DESKTOP","mpName":"voyager-web","displayDensity":2,"displayWidth":2560,"displayHeight":1600}',
        "x-restli-protocol-version":"2.0.0",
    }

    links = []
    response = requests.get(base_api_url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        
        try:
            elements = data.get("data", {}).get("*elements", None)
            if elements is None:
                print("No elements found in the response. Skipping this iteration.")
            else:
                pass
                # print("Extracted Elements:")
                # print(elements)
                
            for element in elements:
                if element is None:
                    print("Skipping None element.")
                    continue
                try:
                    print(element)
                    urn = element.split("connection:")[1]
                    name = get_profile_by_urn(urn, cookies)
                    linkedin_url = "https://www.linkedin.com/in/" + name
                    print(linkedin_url)
                    links.append(linkedin_url)
                except:
                    print(f"Skipping element : {element}")
        
        except:
            print("Error processing the response.")
            
        time.sleep(1)
        print("returning links")
        return links 
       
def click_on_connect(driver, fifth_li, linkedin_id, send_note_msg):
    try:
        time.sleep(random.randint(15,23))
        if fifth_li.is_displayed() and fifth_li.is_enabled():
            fifth_li.click() 
        logging.info("Found connect button in the dropdown!")
        send_without_note(driver, linkedin_id, send_note_msg) 
    except Exception as e: 
        logging.error(f"Error occured in sending connection request : {e}")

def send_without_note(driver, linkedin_id, send_note_msg):
    global daily_count
    x = 0
    while True:
        try:
            time.sleep(random.randint(11, 17))
            send_without_note = driver.find_element(By.CLASS_NAME, 'artdeco-modal__actionbar')
            time.sleep(random.randint(11, 17))
            send_without_note = send_without_note.find_element(By.CLASS_NAME, 'artdeco-button--2')
            time.sleep(random.randint(11, 17))
            send_without_note.click()
            time.sleep(random.randint(11, 17))
            
            try:
                label_element = WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, '//label[@for="email"]')))
                if label_element:
                    dismiss_but = driver.find_element(By.CSS_SELECTOR, '[aria-label="Dismiss"]')
                    dismiss_but.click()
                    api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                    logging.info("Connection didnt send because it required email address")
                    break
            except:
                logging.info("No option for entering email address")

            send_without_note = driver.find_element(By.CLASS_NAME, 'connect-button-send-invite__custom-message-box')
            time.sleep(random.randint(11, 17))
            send_without_note = send_without_note.find_element(By.XPATH, '//*[@id="custom-message"]')
            time.sleep(random.randint(11, 17))  
            send_without_note.click()
            time.sleep(random.randint(11, 17))       
            send_without_note.send_keys(send_note_msg)
            time.sleep(random.randint(35, 60))
            send_without_note = driver.find_element(By.CSS_SELECTOR, '[aria-label="Send invitation"]')
            send_without_note.click()
            logging.info("Connect request sent without a note!")

            weekly_limit = weekly_limit_reached(driver)
            if weekly_limit:
                break

            screenshot_path = take_screenshot(driver, 'requestSent.png')
            send_email(
                subject="Linkedin Connection request sent",
                message = "Hi, A linkedin connnection request has been sent from Twinkle's account. Please find attached document useful.",
                screenshot_path=screenshot_path,
                to_address=MAIN_RECEIVER,
                cc_address=CC_RECEIVER
            )

            api_call("https://app.leadhack.info:3000/api/admin/updateLinkedInIdAutomation", linkedin_id)
            daily_count+=1
            break
        except Exception as e:
            logging.error("Error sending invite without a note!")
            time.sleep(20)
            x +=1 
            if x == 10:
                api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                x = 0
                break

def check_new_connections(driver, current_time, current_hour, current_datetime, cookies):
    global last_execution
    processed_file = "processed_urls.txt"

    if 10 <= current_hour < 20:
        if last_execution is None:
            links = get_list_of_connections_from_network_tab(cookies)
            file_path = "current_connections_list.txt"
            write_links_to_file(file_path, links)
            last_execution = current_time

        if current_time - last_execution >= 21600:
            links = get_list_of_connections_from_network_tab(cookies)
            old_links = read_links_from_file("current_connections_list.txt")

            if not old_links or links[0] != old_links[0]:
                new_entries = []
                for link in links:
                    if link not in old_links:
                        new_entries.append(link)

                        
                write_links_to_file("new_connections_added.txt", new_entries)
                write_links_to_file("current_connections_list.txt", links)

                new_links = read_links_from_file("new_connections_added.txt")

                # check if the person has sent message before sending followup message
                profiles = get_new_messages_list(cookies)
                if profiles:
                    try:
                        for i in profiles:
                            url = get_profile_by_urn(i, cookies)
                            if url:
                                full_url = f"https://www.linkedin.com/in/{url}/"
                                if full_url in new_links:
                                    full_url = full_url.rstrip('/')
                                    api_call("https://app.leadhack.info:3000/api/admin/acceptedLinkedInIdAutomation", full_url)
                                    api_call("https://app.leadhack.info:3000/api/admin/updateLinkedInIdAutomationInProcess", full_url)
                                    mark_url_as_processed(full_url, processed_file)  # Mark as processed
                                    logging.info(f"Message received from this person : {full_url}")
                                    send_email(
                                        subject="Message received",
                                        message=f"Hi, Message received from this person on Twinkle's account : {full_url} ",
                                        screenshot_path=None,
                                        to_address = MAIN_RECEIVER,
                                        cc_address = CC_RECEIVER,
                                    ) 
                                    logging.info(f"Message received from this url : {full_url}")
                                    new_links.remove(full_url)
                    except:
                        logging.info("No new messages, send first follow up.")

                try:
                    for i in new_links:
                        if i.endswith('/'):
                            i = i.rstrip('/')

                        api_call("https://app.leadhack.info:3000/api/admin/acceptedLinkedInIdAutomation", i)
                        url = "https://app.leadhack.info:3000/api/admin/getLIFirstFollowUpAutomation"
                        payload = {"linkedIn_user" : "Twinkle"}
                        data = fetch_data_from_api(url, payload)
            
                        for item in data:
                            linkedin_id = item.get("linkedin_id")
                            followup_msg = item.get("msg_data")
                            if followup_msg:
                                decoded_msg_data = json.loads(followup_msg)

                            # Safely access the third message
                            if isinstance(decoded_msg_data, list) and len(decoded_msg_data) > 2:
                                followup_msg = decoded_msg_data[0].get("msg")
                                logging.info(f"First message: {followup_msg}")
                            else:
                                logging.error("msg_data is not a valid list or doesn't have enough elements.")

                        time.sleep(random.randint(7,12))
                        driver.get(linkedin_id)
                        time.sleep(random.randint(10,15))

                        send_followup_message(followup_msg, driver)
                        api_call("https://app.leadhack.info:3000/api/admin/sendLIFirstFollowUpAutomation", i)
                        logging.info(f"First followup sent to {i}")
                    delete_file("new_connections_added.txt")
                except:
                    logging.error("New_links.txt file is empty")
            else:
                logging.info("No one accepted connection request, will check after an hour!")

            # Update the last execution timestamp
            last_execution = current_time
    else:
        next_execution_time = current_datetime.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        sleep_duration = (next_execution_time - current_datetime).total_seconds()
        logging.info(f"Sleeping until 10:00 AM next day ({next_execution_time}).")
        time.sleep(sleep_duration)

def is_past_next_monday_10am():
    """Check if the current time is past Monday at 10:00 AM of the next week."""
    now = datetime.datetime.now()
    next_monday = now + datetime.timedelta(days=(7 - now.weekday()))
    next_monday_10am = datetime.datetime.combine(next_monday, datetime.time(hour=10, minute=0, second=0))

    if now.weekday() == 0 and now.time() < datetime.time(hour=10, minute=0, second=0):
        # If today is Monday and before 10:00 AM
        next_monday_10am = datetime.datetime.combine(now, datetime.time(hour=10, minute=0, second=0))
    
    return now >= next_monday_10am

def set_weekly_limit():
    """Set the weekly limit and calculate when normal execution can resume."""
    global weekly_limit_timestamp
    weekly_limit_timestamp = datetime.datetime.now()
    logging.info(f"Weekly limit set at: {weekly_limit_timestamp}")

def calculate_daily_limit():
    global max_daily_urls, start_date
    # Calculate the number of weeks since the start date
    today = datetime.date.today()
    weeks_since_start = (today - start_date).days // 7

    # Increment the daily limit by 1 each week, but cap it at 30
    new_limit = 20 + weeks_since_start
    max_daily_urls = min(new_limit, max_limit)  # Ensure it doesn't exceed 30
    logging.info(f"Daily limit for today is : {max_daily_urls}")

def weekly_limit_reached(driver):
    try:
        weekly_limit_reached = driver.find_element(By.CLASS_NAME, 'ip-fuse-limit-alert')
        weekly_limit_reached = weekly_limit_reached.find_element(By.CLASS_NAME, 'ip-fuse-limit-alert__primary-action')
        weekly_limit_reached.click()  

        screenshot_path = take_screenshot(driver, 'weeklyLimitReached.png') 
        send_email(
        subject="weekly limit reached",
        message = "Hi, Weekly limit to send connection request has been reached on Twinkle's account. Please find attached document useful.",
        screenshot_path=screenshot_path,
        to_address=MAIN_RECEIVER,
        cc_address=CC_RECEIVER
        )     

        set_weekly_limit()
        logging.warning("Weekly limit reached. Waiting until next Monday 10:00 AM.")
        return True
    except:
        logging.info("Weekly limit not reached on linkedin.") 
        return False
      
def read_links_from_file(file_path):
    try:
        with open(file_path, "r") as file:
            return [line.strip() for line in file.readlines()]
    except FileNotFoundError:
        return []

def delete_file(file_path):
    """
    Delete the specified file if it exists.
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logging.info(f"File {file_path} deleted successfully.")
        else:
            logging.info(f"File {file_path} does not exist.")
    except Exception as e:
        logging.error(f"Error deleting file {file_path}: {e}")

def send_followup_message(first_msg, driver):
    try:
        message = driver.find_elements(By.CLASS_NAME, 'artdeco-button--primary')
        if len(message)>1 :
            message[1].click()
        
            time.sleep(random.randint(12,19))

            message_box = driver.find_element(By.CLASS_NAME, "msg-form--thread-footer-feature")
            message_box = message_box.find_element(By.CLASS_NAME, "msg-form__msg-content-container")
            message_box = message_box.find_element(By.CLASS_NAME, "msg-form__msg-content-container--scrollable")
            message_box = message_box.find_element(By.CLASS_NAME, "msg-form__contenteditable")
            message_box.click()

            time.sleep(random.randint(10,12))

            message_box.send_keys(first_msg)
            time.sleep(random.randint(35,60))

            send_button = driver.find_element(By.CLASS_NAME, 'msg-form__footer')
            send_button = send_button.find_element(By.CLASS_NAME, 'msg-form__right-actions')
            send_button = send_button.find_element(By.XPATH, './/div')
            send_button.click()

            time.sleep(random.randint(5,7))

            screenshot_path = take_screenshot(driver, 'Followupsent.png')
            send_email(
                subject="linkedin Followup sent",
                message = f"Hi, A followup has been sent from Twinkle's account. Please find attached document relevant. Message being sent : {first_msg}",
                screenshot_path=screenshot_path,
                to_address=MAIN_RECEIVER,
                cc_address=CC_RECEIVER
            )

            x = 0
            while True:
                try:
                    header = driver.find_element(By.CLASS_NAME, 'msg-overlay-conversation-bubble-header')
                    header.click()
                    time.sleep(random.randint(8,14))
                    header = header.find_elements(By.CLASS_NAME, 'msg-overlay-bubble-header__control')
                    header[0].click()
                    time.sleep(random.randint(6,12))
                    break
                except Exception as e:
                    logging.error(f"Error occured : {e}")
                    time.sleep(random.randint(9, 14))
                    x +=1 
                    if x == 10:
                        x = 0
                        break
        else:
            logging.info("It's not message button")
    except Exception as e:
        logging.error(e)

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
    response = requests.get(f"https://www.linkedin.com/voyager/api/graphql?includeWebMetadata=true&variables=(profileUrn:urn%3Ali%3Afsd_profile%3A{urn})&queryId=voyagerIdentityDashProfileCards.71fba8afa96636869731fc78a8ab762d",headers=headers).json()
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
    "referer":"https://www.linkedin.com/messaging/thread/2-N2EwYzE2NjktMmFjMy00ZTRmLWJmYWMtMjQ3NDhjMTJhZjRlXzAxMw==/",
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
    response = requests.get("https://www.linkedin.com/voyager/api/voyagerMessagingGraphQL/graphql?queryId=messengerConversations.7b27164c5517548167d9adb4ba603e55&variables=(mailboxUrn:urn%3Ali%3Afsd_profile%3AACoAAEIlA1cBYSvE0eRGAZmReHBEe1nIk83OTwQ)",headers=headers).text
    response = json.loads(response)
    participants = response["data"]["messengerConversationsBySyncToken"]["elements"]
    unread_profiles = []
    for participant in participants:
        try:
            if participant.get("read") is False and participant["creator"]["participantType"]["member"]["distance"] != 'OUT_OF_NETWORK' and participant["conversationParticipants"][1]["participantType"]["member"]["firstName"]["text"] != "Twinkle" and participant["conversationParticipants"][1]["participantType"]["member"]["lastName"]["text"] != "Asnani":
                unread_profiles.append(participant["conversationParticipants"][1]["hostIdentityUrn"].split(":")[-1])
            else:
                if participant.get("read") is False and participant["creator"]["participantType"]["member"]["distance"] != 'OUT_OF_NETWORK' and participant["conversationParticipants"][0]["participantType"]["member"]["firstName"]["text"] != "Twinkle" and participant["conversationParticipants"][0]["participantType"]["member"]["lastName"]["text"] != "Asnani":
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

def write_links_to_file(file_path, links):
    with open(file_path, "w") as file:
        file.write("\n".join(links)+ "\n")

def mark_url_as_processed(full_url, processed_file):
    """Mark a URL as processed by appending it to the file."""
    with open(processed_file, "a") as file:
        file.write(full_url + "\n")

def check_new_messages(cookies):
    processed_file = "processed_urls.txt"
    profiles = get_new_messages_list(cookies)

    if profiles:
        try:
            for i in profiles:
                url = get_profile_by_urn(i, cookies)
                if url:
                    full_url = f"https://www.linkedin.com/in/{url}"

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

def followup_send(cookies, driver, length):
    check_new_messages(cookies)
    time.sleep(random.randint(25, 37))

    while True:
        try:
            if length == 1:
                url = "https://app.leadhack.info:3000/api/admin/getLISecondFollowUpAutomation"
            elif length == 2:
                url = "https://app.leadhack.info:3000/api/admin/getLIThirdFollowUpAutomation"
            elif length == 3:
                url = "https://app.leadhack.info:3000/api/admin/getLIFourthFollowUpAutomation"
            payload = {"linkedIn_user" : "Twinkle"}
            data = fetch_data_from_api(url, payload)

            if not data:
                logging.info("No more records to send followup Message")
                break

            for item in data:
                linkedin_id = item.get("linkedin_id")
                followup_msg = item.get("msg_data")
                if followup_msg:
                    decoded_msg_data = json.loads(followup_msg)

                # Safely access the third message
                if isinstance(decoded_msg_data, list) and len(decoded_msg_data) > 2:
                    followup_msg = decoded_msg_data[length - 1].get("msg")
                    logging.info(f"followup message: {followup_msg}")
                else:
                    logging.info("msg_data is not a valid list or doesn't have enough elements.")

            driver.get(linkedin_id)
            time.sleep(random.randint(11, 17))
            send_followup_message(followup_msg, driver)
            if length == 1:
                api_call("https://app.leadhack.info:3000/api/admin/sendLISecondFollowUpAutomation", linkedin_id)
                logging.info(f"Second followup sent to : {linkedin_id}")
            elif length == 2:
                api_call("https://app.leadhack.info:3000/api/admin/sendLIThirdFollowUpAutomation", linkedin_id)
                logging.info(f"Third followup sent to : {linkedin_id}")
            elif length == 3:
                api_call("https://app.leadhack.info:3000/api/admin/sendLIFourthFollowUpAutomation", linkedin_id)
                logging.info(f"Fourth followup sent to : {linkedin_id}")
        except Exception as e:
            logging.error(f"Error : {e}")

def is_within_timeframe(start_hour=10, end_hour=20):
    """Check if the current time is within the allowed timeframe."""
    current_hour = datetime.datetime.now().hour
    print(current_hour)
    return start_hour <= current_hour < end_hour

def main():
    global daily_count, max_daily_urls, last_execution, counter, last_reset_date, last_checked, last_msg_check, second_followup, third_followup, fourth_followup
    chromedriver_path = r"/root/Downloads/chromedriver-linux64/chromedriver"
    #chromedriver_path = r"C:\Users\MindCrew\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe"
    driver = setup_driver(chromedriver_path)
    
    login(driver)
    cookies = get_cookies(driver)

    # Keep the script running
    while True:
        try:
            if not is_within_timeframe():
                # Calculate time until 10:00 AM the next day
                current_datetime = datetime.datetime.now()
                print(current_datetime)
                next_execution_time = current_datetime.replace(hour=11, minute=0, second=0, microsecond=0)
                if current_datetime.hour >= 20:
                    next_execution_time += datetime.timedelta(days=1)
                sleep_duration = (next_execution_time - current_datetime).total_seconds()
                
                logging.info(f"Outside allowed timeframe. Sleeping until 10:00 AM ({next_execution_time}).")
                time.sleep(sleep_duration)
                daily_count = 0
                calculate_daily_limit()

            current_time = time.time()  # Current timestamp in seconds
            current_date = datetime.datetime.now().strftime("%Y-%m-%d")
            current_time_object = datetime.datetime.now().time()
            reset_time = datetime.datetime.strptime("10:00", "%H:%M").time()
            current_datetime = datetime.datetime.now()
            current_hour = current_datetime.hour
            time.sleep(random.randint(10,20))

            logging.info(f"Current hour : {current_hour}")
            check_new_connections(driver, current_time, current_hour, current_datetime, cookies)

            if second_followup is None or current_time - second_followup >= 84600:
                followup_send(cookies, driver, 1)
                second_followup = current_time

            if third_followup is None or current_time - third_followup >=84600:
                followup_send(cookies, driver, 2)
                third_followup = current_time

            if fourth_followup is None or current_time - fourth_followup >= 84600:
                followup_send(cookies, driver, 3)
                fourth_followup = current_time

            if weekly_limit_timestamp and not is_past_next_monday_10am():
                 # Check if it's between 10:00 AM and 8:00 PM
                if 10 <= current_hour < 20:
                    # Check if an hour has passed since the last execution
                    if current_time - last_checked >= 3600:
                        logging.info("Weekly limit still active. Executing specific function within allowed timeframe.")
                        try:
                            check_new_connections(driver, current_time)  # Replace this with your specific function
                        except:
                            logging.info(f"Error executing check_new_connections function: {e}")
                
                        last_checked = current_time
                    else:
                        logging.info("Waiting for an hour before executing the specific function again.")
                else:
                    # Calculate time until 10:00 AM the next day
                    next_execution_time = current_datetime.replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
                    sleep_duration = (next_execution_time - current_datetime).total_seconds()
                    logging.info(f"Outside allowed timeframe. Sleeping until 10:00 AM next day ({next_execution_time}).")
                    time.sleep(sleep_duration)
                continue

            if daily_count >= max_daily_urls and counter == False:
                screenshot_path = take_screenshot(driver, 'daily_target_met.png')
                send_email(
                    subject="Daily Target of sending request met",
                    message=f"Congratulations! The daily target of {daily_count} has been met on Twinkle's account.",
                    screenshot_path=screenshot_path,
                    to_address=MAIN_RECEIVER,
                    cc_address=CC_RECEIVER
                )
                counter = True
                last_reset_date = datetime.datetime.now().strftime("%Y-%m-%d")

            if daily_count >=max_daily_urls and last_reset_date!= current_date and  current_time_object >= reset_time:
                daily_count = 0
                counter = False
                logging.info("Daily count reset for a new day.")
                calculate_daily_limit()
            
            if daily_count <= max_daily_urls:
                api_url_connection_req = "https://app.leadhack.info:3000/api/admin/getLinkedInIdAutomation"
                payload = {"linkedIn_user" : "Twinkle"}
                data = fetch_data_from_api(api_url_connection_req, payload)
 
                if data:
                    for item in data:
                        linkedin_id = item.get("linkedin_id")
                        send_note_msg = item.get("msg_data")
                        if send_note_msg:
                            decoded_msg_data = json.loads(send_note_msg)

                        # Safely access the third message
                        if isinstance(decoded_msg_data, list) and len(decoded_msg_data) > 2:
                            send_note_msg = decoded_msg_data[0].get("msg")
                            logging.info(f"Send a note Message: {send_note_msg}")
                    
                    if not linkedin_id:
                        continue
                    
                    if 'linkedin' not in linkedin_id:
                        api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                        logging.info("The linkedin id did not had the word linkedin in it. ")
                        send_email(
                            subject="Invalid linkedin id",
                            message = f"Hi, invalid linkedin_id : {linkedin_id}",
                            screenshot_path=None,
                            to_address=MAIN_RECEIVER,
                            cc_address=CC_RECEIVER
                        )
                        continue

                    if len(send_note_msg) > 300:
                        api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                        logging.info("The length of add a note message is more than 300 characters!")
                        send_email(
                            subject="Message length exceeded",
                            message = f"Hi, the length of add a note message is more than 300 characters. Message : {send_note_msg}",
                            screenshot_path=None,
                            to_address=MAIN_RECEIVER,
                            cc_address=CC_RECEIVER
                        )
                        continue
                    
                    logging.info(f"Processing URL: {linkedin_id}")
                    if linkedin_id.startswith("linkedin"):
                        driver.get(f"https://www.{linkedin_id}")
                    else: 
                        driver.get(linkedin_id)
                    time.sleep(random.randint(8,15))

                    if any(substring in driver.current_url for substring in ['404', 'https://www.linkedin.com/404/', 'https://www.linkedin.com/404']):
                        logging.info(f"Linkedin id does not exist : {linkedin_id}")
                        screenshot_path = take_screenshot(driver, '404error.png')
                        send_email(
                            subject="404 URL",
                            message = f"Hi, the linkedin id led to 404 page : {linkedin_id}.",
                            screenshot_path=screenshot_path,
                            to_address=MAIN_RECEIVER,
                            cc_address=CC_RECEIVER
                            )
                        api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                        continue
 
                    try:
                        connect = driver.find_element(By.XPATH, '//*[@id="profile-content"]/div/div[2]/div/div/main/section[1]/div[2]/div[3]/div')
                        connect = connect.find_element(By.XPATH, './/button')
                        time.sleep(random.randint(5, 10))
                        if connect.text == "Pending":
                            logging.info("Connection request already being sent sometimes before")
                            send_email(
                            subject="Connection request already sent (Twinkle)",
                            message = f"Hi, The connection request is already being sent from Twinkle's account to this linkedin_id : {linkedin_id}. The job posting might have come again for this person.",
                            screenshot_path=None,
                            to_address=MAIN_RECEIVER,
                            cc_address=CC_RECEIVER
                            )
                            api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                            continue

                        if connect.text == "Connect":
                            connect.click()
                            time.sleep(random.randint(9,17))
                            logging.info("Found connect button at the top.")
                            send_without_note(driver, linkedin_id, send_note_msg)  
                        else:
                            dropdown_button = driver.find_element(By.XPATH, '//*[@id="profile-content"]/div/div[2]/div/div/main/section[1]/div[2]/div[3]/div')
                            dropdown_button = dropdown_button.find_element(By.CLASS_NAME, "artdeco-dropdown--placement-bottom")
        
                            if dropdown_button:
                                dropdown_button = dropdown_button.find_element(By.XPATH, ".//button")
                                driver.execute_script("arguments[0].click();", dropdown_button)
                                time.sleep(20)
        
                                logging.info("clicked")
                                driver.execute_script("window.scrollBy(0, 350);")
                                options = WebDriverWait(driver, 30).until(
                                        EC.visibility_of_element_located((By.CLASS_NAME, 'artdeco-dropdown--is-open'))
                                    ).find_element(By.CLASS_NAME, 'artdeco-dropdown__content-inner')
                                
                                options = WebDriverWait(options, 10).until(
                                            EC.presence_of_all_elements_located((By.TAG_NAME, 'li')))
                                
                                if len(options) == 6:
                                    time.sleep(5)
                                    fifth_li = options[2]
                                    click_on_connect(driver, fifth_li, linkedin_id, send_note_msg)

                                elif len(options) == 8:
                                    time.sleep(5)
                                    fifth_li = options[4]
                                    click_on_connect(driver, fifth_li, linkedin_id, send_note_msg)

                                elif len(options) == 7:
                                    time.sleep(5)
                                    fifth_li = options[3]
                                    click_on_connect(driver, fifth_li, linkedin_id, send_note_msg)

                                elif len(options) == 9:
                                    logging.info("Connection already exists")
                                    send_email(
                                        subject="Connection already exist (Rahul)",
                                        message = f"Hi, The connection already exist on Rahul's account for this linkedin_id : {linkedin_id}. The job posting might have come again for this person.",
                                        screenshot_path=None,
                                        to_address=MAIN_RECEIVER,
                                        cc_address=CC_RECEIVER
                                    )
                                    api_call("https://app.leadhack.info:3000/api/admin/ignoreLinkedInIdAutomation", linkedin_id)
                                    continue

                    except Exception as e:
                        logging.error(f"Error sending connection request : {e}")         
        except Exception as e:
            logging.error(f"Browser closed: {e}")
 
        logging.info(f"Total request sent : {daily_count}")
        time.sleep(random.randint(1500, 2000))

        if any(substring in driver.current_url for substring in ['auth', 'linkedin.com/checkpoint/challenge']):
            logging.warning("Alert")
            screenshot_path = take_screenshot(driver, 'linkedinAlert.png')
            send_email(
                subject="linkedin send connection Alert",
                message = "Hi, there might be some issues with the script of sending connection requests with followups. Please find attached document useful",
                screenshot_path=screenshot_path,
                to_address=MAIN_RECEIVER,
                cc_address=CC_RECEIVER
            )
            time.sleep(259200)
  
if __name__ == "__main__":
    main()