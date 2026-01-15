
import csv
import time
import random
import json
from playwright.sync_api import sync_playwright, TimeoutError

def solve_cloudflare_turnstile(page):
    """
    Wait for Cloudflare Turnstile to be solved automatically
    Monitors for page title change or disappearance of challenge
    """
    print("Monitoring Turnstile challenge...")
    max_wait_time = 120  # Increased to 2 minutes
    start_time = time.time()
    last_title = page.title()
    
    while (time.time() - start_time) < max_wait_time:
        try:
            current_title = page.title()
            print(f"  Current page title: {current_title}")
            
            # Check if page title changed from "Just a moment"
            if current_title != "Just a moment..." and current_title != last_title:
                print(f"Page title changed! New title: {current_title}")
                time.sleep(3)  # Wait for content to load
                return True
            
            last_title = current_title
            
            # Check if challenge iframe is gone
            try:
                challenge_iframe = page.locator('iframe[src*="challenges.cloudflare.com"]').first
                if not challenge_iframe.is_visible(timeout=500):
                    print("Challenge iframe disappeared!")
                    time.sleep(3)
                    return True
            except:
                print("No challenge iframe found")
                time.sleep(3)
                return True
            
            # Check if actual content is loaded
            try:
                page.locator('input#text-input-what, input[name="q"]').first.is_visible(timeout=500)
                print("Page content found!")
                return True
            except:
                pass
            
        except Exception as e:
            print(f"  Monitoring error: {e}")
        
        time.sleep(2)
    
    print(f"Timeout waiting for challenge resolution after {max_wait_time}s")
    return False

def main():
    with sync_playwright() as p:
        # Launch browser with anti-detection options
        browser = p.chromium.launch(
            headless=False,
            slow_mo=100,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-first-run',
                '--no-default-browser-check',
                '--disable-popup-blocking',
                '--disable-notifications',
                '--disable-sync',
                '--disable-extensions',
                '--disable-component-extensions-with-background-pages',
                '--disable-background-networking',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-breakpad',
                '--disable-client-side-phishing-detection',
                '--disable-component-extensions',
                '--disable-component-update',
                '--disable-default-apps',
                '--disable-device-discovery-notifications',
                '--metrics-recording-only',
                '--mute-audio',
                '--no-default-browser-check',
                '--no-service-autorun',
            ]
        )
        
        # Create context with realistic options
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 EdgE/120.0.0.0',
            viewport={'width': 1920, 'height': 1080},
            locale='en-US',
            timezone_id='Asia/Karachi',
            geolocation={'latitude': 24.8607, 'longitude': 67.0011},
            permissions=['geolocation'],
            extra_http_headers={
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-User': '?1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Ch-Ua': '" Not A;Brand";v="99", "Chromium";v="120", "Microsoft Edge";v="120"',
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': '"Windows"',
            }
        )
        
        page = context.new_page()
        
        # Inject JavaScript to hide automation indicators and bypass Cloudflare
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [
                    {name: 'Chrome PDF Plugin'},
                    {name: 'Chrome PDF Viewer'},
                    {name: 'Native Client Plugin'},
                ],
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en'],
            });
            window.chrome = {
                runtime: {},
            };
            Object.defineProperty(navigator, 'vendor', {
                get: () => 'Google Inc.',
            });
            Object.defineProperty(navigator, 'maxTouchPoints', {
                get: () => 10,
            });
        """)

        try:
            print("Navigating to https://pk.indeed.com/...")
            response = page.goto("https://pk.indeed.com/", timeout=120000)
            
            # Add initial delay to allow page to render
            time.sleep(random.uniform(3, 5))
            
            # Handle Cloudflare Turnstile challenge
            print("\n" + "="*60)
            print("CLOUDFLARE TURNSTILE CHALLENGE DETECTED")
            print("="*60)
            print("Manual action required:")
            print("1. Look at the browser window")
            print("2. You should see 'Verify you are human' checkbox")
            print("3. CLICK the checkbox")
            print("4. Wait for the page to load")
            print("5. This script will continue automatically")
            print("="*60 + "\n")
            
            turnstile_solved = solve_cloudflare_turnstile(page)
            
            if not turnstile_solved:
                print("WARNING: Timeout waiting for challenge")
                print("The page may still be loading. Waiting 15 more seconds...")
                time.sleep(15)
            
            # Take a screenshot after challenge to see what's loaded
            print("Taking screenshot after challenge...")
            page.screenshot(path="after_challenge.png")
            
            # Wait for page to fully stabilize
            print("Waiting for page to stabilize...")
            try:
                page.wait_for_load_state('domcontentloaded', timeout=20000)
            except:
                print("DOMContentLoaded timeout - continuing")
            
            time.sleep(random.uniform(2, 3))
            
            # Debug: Print page title and URL
            print(f"Current URL: {page.url}")
            print(f"Page title: {page.title()}")
            
            # Try to find any input elements on the page
            print("Looking for input elements on the page...")
            inputs = page.locator('input').all()
            print(f"Found {len(inputs)} input elements")
            
            # Try different selectors
            what_input_selectors = [
                'input#text-input-what',
                'input[name="q"]',
                'input[placeholder*="job"]',
                'input[placeholder*="what"]',
                'input.searchInputField',
                'input[type="text"]',
            ]
            
            what_input_found = False
            what_input_selector = None
            for selector in what_input_selectors:
                try:
                    print(f"Trying selector: {selector}")
                    element = page.locator(selector).first
                    if element.is_visible(timeout=3000):
                        print(f"✓ Found with selector: {selector}")
                        what_input_found = True
                        what_input_selector = selector
                        break
                except:
                    pass
            
            if not what_input_found:
                print("\n❌ ERROR: Could not find search input")
                print("This might mean:")
                print("- Cloudflare challenge was not solved")
                print("- The page layout has changed")
                print("- The website structure is different")
                print("\nDebug screenshot saved to: debug_screenshot.png")
                page.screenshot(path="debug_screenshot.png")
                raise Exception("Search input not found")
            page.locator(what_input_selector).click()
            time.sleep(random.uniform(0.5, 1))
            page.locator(what_input_selector).type("Python", delay=random.randint(50, 150))

            # Clear location if pre-filled and then fill
            print("Clearing 'where' search input...")
            page.locator(location_input_selector).click()
            time.sleep(random.uniform(0.5, 1))
            page.locator(location_input_selector).fill("") # Clear existing location
            time.sleep(random.uniform(0.5, 1))

            print("Clicking the search button...")
            search_button_selector = 'button[type="submit"]'
            page.locator(search_button_selector).first.click()
            
            time.sleep(random.uniform(1, 2))

            print("Waiting for job search results to load...")
            # Wait for job cards to appear. Indeed usually has a class for job cards, e.g., "jobsearch-SerpJobCard"
            job_card_selector = '.jobsearch-SerpJobCard'
            page.wait_for_selector(job_card_selector, state='visible', timeout=60000)

            jobs_data = []
            # Get the first 10 job listings
            job_listings = page.locator(job_card_selector).all()

            for i, job_listing in enumerate(job_listings[:10]):
                try:
                    title_element = job_listing.locator('h2.jobTitle > a')
                    title = title_element.inner_text()
                    link = "https://pk.indeed.com" + title_element.get_attribute('href')
                except:
                    title = "N/A"
                    link = "N/A"

                try:
                    company = job_listing.locator('.companyName').inner_text()
                except:
                    company = "N/A"
                
                jobs_data.append({
                    "Job Title": title,
                    "Company Name": company,
                    "Link": link
                })

            # Save the data to a CSV file
            with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ["Job Title", "Company Name", "Link"]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(jobs_data)

            print("Scraping complete. Data saved to jobs.csv")

        except TimeoutError as e:
            print(f"A timeout error occurred: {e}")
            print("Failed to complete scraping due to a timeout. This might indicate a network issue or a problem with the website's loading.")
            page.screenshot(path="error_indeed_screenshot.png")
            print("A screenshot of the page at the time of the error was saved as error_indeed_screenshot.png")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            page.screenshot(path="error_indeed_screenshot.png")
            print("A screenshot of the page at the time of the error was saved as error_indeed_screenshot.png")

        finally:
            print("Closing the browser.")
            context.close()
            browser.close()

if __name__ == "__main__":
    main()
