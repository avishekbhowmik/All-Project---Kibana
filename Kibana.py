from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from dotenv import load_dotenv
import time
import os
import sys
# import pyautogui
import smtplib, ssl
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ────────────────────────────────────────────────
# APM Screenshot Automation (This script automates the process of taking screenshots of APM transactions and errors for each service listed on the APM page)
# ────────────────────────────────────────────────
# # Step 1: VPN Connection On
# pyautogui.click(x=1750, y=1050)  # Adjust coordinates to focus on the browser
# time.sleep(2)
# pyautogui.click(x=1800, y=585)  # Adjust coordinates to focus on the browser
# time.sleep(5)

# Setup Firefox options
options = Options()
options.add_argument("--start-maximized")
driver = webdriver.Firefox(options=options)
wait = WebDriverWait(driver, 30)

# Use a specific existing folder for screenshots (do not create it)
output_dir = r"C:\Users\Avishek-559679\apm_screenshots"
if not os.path.isdir(output_dir):
    print(f"Screenshot folder not found: {output_dir}")
    sys.exit(1)

# Open APM dashboard
driver.get("http://10.209.99.128:5601/")

# Click APM Project List
apm_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "(//span[@class='euiToolTipAnchor euiListGroupItem__tooltip'])[11]")))
apm_btn.click()

# Select 'Production' from environment filter
env_input = wait.until(EC.presence_of_element_located((By.XPATH, "//select[@class='euiSelect euiSelect--inGroup']")))
env_input.click()
time.sleep(1)
prod_option = wait.until(EC.presence_of_element_located((By.XPATH, "//option[text()='Production']")))
prod_option.click()
time.sleep(1)

# Click Refresh
refresh_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='euiButton__text euiSuperUpdateButton__text']")))
refresh_btn.click()

# Get total number of projects initially by collecting their hrefs
wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".euiTableCellContent a")))
project_elements = driver.find_elements(By.CSS_SELECTOR, ".euiTableCellContent a")
project_links = []
for i in range(len(project_elements)):
    try:
        # Re-find the element to avoid stale reference
        fresh_elem = driver.find_elements(By.CSS_SELECTOR, ".euiTableCellContent a")[i]
        project_links.append((fresh_elem.text.replace("/", "-"), fresh_elem.get_attribute("href")))
    except Exception as e:
        print(f"Could not get project info for element {i}: {e}")

print(f"Total projects found: {len(project_links)}")

# List of services to skip
services_to_skip = {
    "PeopleDesk-V2-Scheduler", "Peopledesk-ARL-API", "RmgFinance-API",
    "RMG-API", "RMGProduction-API", "TAX-Identity-API", "Tax-Domain-API", "SmeCPanelAPI"
}

# List of specific projects to capture (optional, set to None to disable)
projects_to_capture = None  # Example: ["SME-API"]

for project_name, project_url in project_links:
    # Skip if in skip list
    if project_name in services_to_skip:
        print(f"Skipping (in skip list): {project_name}")
        continue

    # If projects_to_capture is set, only process those
    if projects_to_capture is not None and project_name not in projects_to_capture:
        print(f"Skipping (not in capture list): {project_name}")
        continue

    print(f"Processing: {project_name}")

    # Navigate to the project link
    driver.get(project_url)

    # Wait until Transaction page loads
    wait.until(EC.presence_of_element_located((By.XPATH, "//h1[contains(@class, 'euiTitle')]")))
    time.sleep(5)

    # Click Avg. duration twice
    try:
        avg_button = driver.find_element(By.XPATH, "//span[text()='Avg. duration']")
        for _ in range(2):
            avg_button.click()
    except Exception as e:
        print(f"Avg. duration button not found for {project_name}: {e}")

    # Save Transaction screenshot
    driver.get_full_page_screenshot_as_file(f"{output_dir}/{project_name}_transaction.png")
    print(f"Saved: {project_name}_transaction.png")

    # Click Errors tab and save screenshot
    try:
        error_tab = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Errors']")))
        error_tab.click()
        time.sleep(5)
        driver.get_full_page_screenshot_as_file(f"{output_dir}/{project_name}_error.png")
        print(f"Saved: {project_name}_error.png")
    except Exception as e:
        print(f"Error tab not found for {project_name}: {e}")

    # Optional short wait before going to the next project
    time.sleep(2)

# Go back to the APM Services page
try:
    recall = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@class = 'euiLink euiLink--subdued euiBreadcrumb']")))
    recall.click()
    time.sleep(5)
except Exception as e:
    print(f"Could not return to APM Services page: {e}")

print("All screenshots captured.") 

driver.quit()

# # ────────────────────────────────────────────────
# # Email the screenshots
# # ────────────────────────────────────────────────
# print("Mailing screenshots In Progress...")
# sender_email = 'avishek@ibos.io'
# password = 'znzg ogwg mols koyg'  # Use an App Password if 2FA is enabled
# receiver_address = 'CDO@ibos.io'
# body = "Kibana APM Screenshots"

# # Create message container
# message = MIMEMultipart()
# message["From"] = sender_email
# message["To"] = receiver_address
# message["Subject"] = "Kibana APM All Project Screenshots"

# # Add body to email
# message.attach(MIMEText(body, "plain"))

# # Folder containing images
# image_folder = r"C:\Users\Avishek-559679\apm_screenshots"  # Replace with your folder path

# # Supported image extensions
# image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']

# # Attach all images from the folder
# for filename in os.listdir(image_folder):
#     if any(filename.lower().endswith(ext) for ext in image_extensions):
#         filepath = os.path.join(image_folder, filename)
#         with open(filepath, "rb") as attachment:
#             part = MIMEBase("application", "octet-stream")
#             part.set_payload(attachment.read())
#             encoders.encode_base64(part)
            
#             # Add headers to attachment
#             part.add_header(
#                 "Content-Disposition",
#                 f"attachment; filename= {filename}",
#             )
#             message.attach(part)

# # Send the email
# context = ssl.create_default_context()
# with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
#     server.login(sender_email, password)
#     server.sendmail(sender_email, receiver_address, message.as_string())

# print(f"Email Sent with {len(message._payload)-1} image attachments")  # Subtract 1 for the text body