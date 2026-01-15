import csv
import time
import random
import requests
from playwright.sync_api import sync_playwright, TimeoutError

def solve_turnstile_2captcha(page, api_key=None):
    """
    Solve Cloudflare Turnstile using 2Captcha API
    
    Get a free API key from: https://2captcha.com?from=11955056
    """
    if not api_key:
        print("\n" + "="*60)
        print("2CAPTCHA INTEGRATION REQUIRED")
        print("="*60)
        print("To automatically solve Cloudflare Turnstile:")
        print("1. Sign up at: https://2captcha.com?from=11955056")
        print("2. Add balance (as low as $0.30)")
        print("3. Get your API key from settings")
        print("4. Use: python main_with_2captcha.py <YOUR_API_KEY>")
        print("="*60 + "\n")
        return False
    
    try:
        print("Attempting to solve Turnstile with 2Captcha...")
        
        # Get the sitekey from the page
        sitekey = page.evaluate("""
            () => {
                const script = document.querySelector('script[src*="challenges.cloudflare.com"]');
                if (script) {
                    return new URLSearchParams(script.src.split('?')[1]).get('render');
                }
                return null;
            }
        """)
        
        if not sitekey:
            # Try alternative method
            sitekey = page.evaluate("""
                () => {
                    const forms = document.querySelectorAll('[data-sitekey]');
                    if (forms.length > 0) {
                        return forms[0].getAttribute('data-sitekey');
                    }
                    return null;
                }
            """)
        
        if not sitekey:
            print("Could not extract sitekey from page")
            return False
        
        print(f"Found sitekey: {sitekey}")
        
        # Submit to 2Captcha
        print("Submitting to 2Captcha for solving...")
        submit_url = "http://2captcha.com/in.php"
        submit_data = {
            'method': 'turnstile',
            'sitekey': sitekey,
            'pageurl': page.url,
            'apikey': api_key,
            'json': 1
        }
        
        response = requests.post(submit_url, data=submit_data)
        result = response.json()
        
        if result['status'] != 0:
            print(f"Error submitting: {result}")
            return False
        
        captcha_id = result['captcha']
        print(f"Captcha ID: {captcha_id}")
        print("Waiting for solution (usually 15-30 seconds)...")
        
        # Poll for result
        get_url = "http://2captcha.com/res.php"
        for attempt in range(60):  # Wait up to 2 minutes
            time.sleep(2)
            
            get_data = {
                'apikey': api_key,
                'action': 'get',
                'id': captcha_id,
                'json': 1
            }
            
            response = requests.get(get_url, params=get_data)
            result = response.json()
            
            if result['status'] == 0:
                if result.get('request') == 'CAPCHA_NOT_READY':
                    print(f"  Attempt {attempt + 1}/60: Still processing...")
                    continue
                else:
                    print(f"Error: {result}")
                    return False
            elif result['status'] == 1:
                token = result['captcha']
                print(f"✓ Solution received!")
                print(f"Token: {token[:50]}...")
                
                # Inject the token into the page
                print("Injecting token into Turnstile...")
                success = page.evaluate(f"""
                    () => {{
                        try {{
                            if (window.turnstile) {{
                                window.turnstile.callback = (token) => {{
                                    console.log('Token callback called');
                                }};
                                // Try to reset and render
                                window.turnstile.reset();
                                window.turnstile.render('#cf-chl-widget-j6ki4_response', {{
                                    sitekey: '{sitekey}',
                                    callback: (token) => {{
                                        document.querySelector('[name=cf-turnstile-response]').value = '{token}';
                                    }}
                                }});
                                return true;
                            }}
                            return false;
                        }} catch(e) {{
                            console.error(e);
                            return false;
                        }}
                    }}
                """)
                
                if success:
                    print("Token injected successfully!")
                    # Try to submit the form
                    time.sleep(2)
                    
                    # Look for submit button or form
                    try:
                        page.click('button[type="submit"]')
                        print("Clicked submit button")
                    except:
                        # Try to find and submit form
                        page.evaluate("""
                            () => {
                                const form = document.querySelector('form');
                                if (form) form.submit();
                            }
                        """)
                        print("Submitted form")
                    
                    time.sleep(3)
                    return True
                return False
    
    except Exception as e:
        print(f"Error in 2Captcha solving: {e}")
        import traceback
        traceback.print_exc()
        return False

def main(api_key=None):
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
            ]
        )
        
        # Create context with realistic options
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080},
            locale='en-US',
            timezone_id='Asia/Karachi',
            geolocation={'latitude': 24.8607, 'longitude': 67.0011},
            permissions=['geolocation'],
        )
        
        page = context.new_page()
        
        # Inject JavaScript to hide automation indicators
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
            Object.defineProperty(navigator, 'languages', {
                get: () => ['en-US', 'en'],
            });
        """)
        
        try:
            print("Navigating to https://pk.indeed.com/...")
            page.goto("https://pk.indeed.com/", timeout=120000)
            
            time.sleep(random.uniform(3, 5))
            
            # Try to solve Turnstile with 2Captcha
            if api_key:
                print("Attempting automated Turnstile solving...")
                solved = solve_turnstile_2captcha(page, api_key)
                if not solved:
                    print("Automatic solving failed. Waiting for manual solve...")
                    time.sleep(30)
            else:
                print("No API key provided. Waiting for manual solve...")
                time.sleep(30)
            
            # Wait for page to load
            time.sleep(random.uniform(3, 5))
            
            print(f"Current URL: {page.url}")
            print(f"Page title: {page.title()}")
            
            # Wait for search input
            what_input_selector = 'input#text-input-what'
            location_input_selector = 'input#text-input-where'
            
            print("Waiting for search input...")
            page.wait_for_selector(what_input_selector, state='visible', timeout=30000)
            
            print("Filling 'what' search input with 'Python'...")
            page.locator(what_input_selector).click()
            time.sleep(random.uniform(0.5, 1))
            page.locator(what_input_selector).type("Python", delay=random.randint(50, 150))
            
            print("Clearing 'where' search input...")
            page.locator(location_input_selector).click()
            time.sleep(random.uniform(0.5, 1))
            page.locator(location_input_selector).fill("")
            
            print("Clicking search button...")
            page.locator('button[type="submit"]').first.click()
            
            time.sleep(random.uniform(2, 4))
            
            print("Waiting for job results...")
            job_card_selector = '.jobsearch-SerpJobCard'
            page.wait_for_selector(job_card_selector, state='visible', timeout=30000)
            
            jobs_data = []
            job_listings = page.locator(job_card_selector).all()
            
            print(f"Found {len(job_listings)} job listings")
            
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
            
            # Save to CSV
            with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ["Job Title", "Company Name", "Link"]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(jobs_data)
            
            print(f"✓ Scraping complete. Data saved to jobs.csv")
        
        except TimeoutError as e:
            print(f"A timeout error occurred: {e}")
            page.screenshot(path="error_indeed_screenshot.png")
        except Exception as e:
            print(f"An error occurred: {e}")
            page.screenshot(path="error_indeed_screenshot.png")
        finally:
            context.close()
            browser.close()

if __name__ == "__main__":
    import sys
    api_key = sys.argv[1] if len(sys.argv) > 1 else None
    main(api_key)
