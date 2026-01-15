
import time
import random
from playwright.sync_api import sync_playwright, TimeoutError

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
            print("Navigating to https://remoteok.io/...")
            page.goto("https://remoteok.io/", timeout=120000, wait_until='load')
            
            # Add initial delay to allow page to render
            time.sleep(random.uniform(3, 5))
            
            # Check if Cloudflare challenge is present
            print("Waiting for Cloudflare verification to complete...")
            cf_detected = False
            try:
                # Wait for Cloudflare challenge to disappear or page to fully load
                for attempt in range(1, 6):
                    print(f"Verification check {attempt}/5...")
                    
                    # Look for Cloudflare challenge elements
                    if page.locator('[class*="challenge"], [class*="turnstile"], [id*="challenge"]').first.is_visible(timeout=2000):
                        cf_detected = True
                        print("Challenge detected, waiting for auto-completion...")
                        time.sleep(random.uniform(8, 15))
                    
                    # Check if we can see the main page content
                    try:
                        page.locator('div.search-container').is_visible(timeout=3000)
                        print("Page content loaded successfully!")
                        break
                    except:
                        if attempt < 5:
                            print(f"Content not yet visible, waiting... (attempt {attempt})")
                            time.sleep(random.uniform(5, 8))
            except Exception as e:
                print(f"Challenge check error (non-critical): {e}")
            
            # Wait for network to be idle to ensure page is fully loaded
            print("Waiting for page to fully load...")
            page.wait_for_load_state('networkidle', timeout=45000)
            
            time.sleep(random.uniform(2, 3))

            print("Clicking the search bar to reveal the input...")
            page.locator("div.search-container").click()
            
            time.sleep(random.uniform(0.5, 1.5))

            print("Waiting for the real search input field to appear...")
            search_input = page.locator('input[name="query"]')
            search_input.wait_for(state='visible', timeout=5000)
            
            time.sleep(random.uniform(0.5, 1))

            print("Typing 'Python' into the search field...")
            search_input.click()
            time.sleep(random.uniform(0.3, 0.7))
            search_input.type("Python", delay=random.randint(50, 150))
            
            time.sleep(random.uniform(0.5, 1))
            
            print("Pressing Enter...")
            search_input.press("Enter")
            
            print("Waiting for search results to load...")
            # Wait for the table with the job results to be loaded
            page.wait_for_selector("table#jobsboard", state="visible", timeout=30000)
            
            print("Taking screenshot...")
            page.screenshot(path="python_jobs.png")
            
            print("Successfully took screenshot and saved as python_jobs.png")

        except TimeoutError as e:
            print(f"A timeout error occurred: {e}")
            print("Failed to take screenshot due to a timeout. This might indicate a network issue or a problem with the website's loading.")
            page.screenshot(path="error_screenshot.png")
            print("A screenshot of the page at the time of the error was saved as error_screenshot.png")

        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            page.screenshot(path="error_screenshot.png")
            print("A screenshot of the page at the time of the error was saved as error_screenshot.png")

        finally:
            print("Closing the browser.")
            context.close()
            browser.close()

if __name__ == "__main__":
    main()
