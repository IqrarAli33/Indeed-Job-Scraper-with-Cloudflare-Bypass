"""
Alternative approach: Use Playwright's built-in features to handle Cloudflare
without relying on Turnstile auto-solving
"""
import csv
import time
import random
from playwright.sync_api import sync_playwright, TimeoutError

def main():
    with sync_playwright() as p:
        # Launch with minimal args to avoid detection
        browser = p.chromium.launch(
            headless=False,
            slow_mo=100
        )
        
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1920, 'height': 1080},
        )
        
        page = context.new_page()
        
        try:
            print("Attempting to navigate to Indeed...")
            # Use a longer timeout
            page.goto("https://pk.indeed.com/jobs?q=Python", timeout=180000)
            
            print("Page loaded. Waiting 10 seconds for any challenges...")
            time.sleep(10)
            
            # Check if we got past Cloudflare
            print(f"Page title: {page.title()}")
            print(f"URL: {page.url}")
            
            # Take screenshot to see current state
            page.screenshot(path="current_page.png")
            
            # If we're on a job search page, we're past Cloudflare
            if "job" in page.title().lower() or "search" in page.url.lower():
                print("✓ Successfully bypassed Cloudflare!")
                
                # Extract job data
                jobs_data = []
                try:
                    job_cards = page.locator('.jobsearch-SerpJobCard').all()
                    print(f"Found {len(job_cards)} job listings")
                    
                    for job_card in job_cards[:10]:
                        try:
                            title = job_card.locator('h2.jobTitle > a').inner_text()
                            link = job_card.locator('h2.jobTitle > a').get_attribute('href')
                            company = job_card.locator('.companyName').inner_text()
                            
                            if link and not link.startswith('http'):
                                link = "https://pk.indeed.com" + link
                            
                            jobs_data.append({
                                "Job Title": title,
                                "Company Name": company,
                                "Link": link
                            })
                        except:
                            pass
                    
                    if jobs_data:
                        with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                            fieldnames = ["Job Title", "Company Name", "Link"]
                            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                            writer.writeheader()
                            writer.writerows(jobs_data)
                        
                        print(f"✓ Successfully saved {len(jobs_data)} jobs to jobs.csv")
                    else:
                        print("No jobs found with current selectors")
                except Exception as e:
                    print(f"Error extracting jobs: {e}")
            else:
                print("✗ Still blocked by Cloudflare")
                print("You'll need to use the 2Captcha solution")
                print("See: python main_with_2captcha.py")
        
        except Exception as e:
            print(f"Error: {e}")
        finally:
            context.close()
            browser.close()

if __name__ == "__main__":
    main()
