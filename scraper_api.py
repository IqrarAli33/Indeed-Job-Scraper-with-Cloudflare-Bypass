"""
ULTIMATE SOLUTION: Using ScraperAPI which handles Cloudflare automatically
ScraperAPI is a service that bypasses Cloudflare and other anti-bot systems

Free tier: 5,000 requests/month
Sign up at: https://www.scraperapi.com?_go=radarr
"""
import csv
import requests
from bs4 import BeautifulSoup

def scrape_with_scraperapi(api_key=None):
    if not api_key:
        print("="*70)
        print("ULTIMATE SOLUTION: ScraperAPI (Handles Cloudflare Automatically)")
        print("="*70)
        print("\nOption 1: Use ScraperAPI (Recommended)")
        print("  1. Sign up free: https://www.scraperapi.com?_go=radarr")
        print("  2. Get your API key")
        print("  3. Run: python scraper_api.py YOUR_API_KEY")
        print("  Free tier includes 5,000 requests/month\n")
        
        print("="*70)
        print("Option 2: Try with longer waits (no API needed)")
        print("="*70)
        try_longer_wait()
        return False
    
    try:
        print(f"Using ScraperAPI with key: {api_key[:10]}...")
        url = 'http://api.scraperapi.com'
        
        params = {
            'api_key': api_key,
            'url': 'https://pk.indeed.com/jobs?q=Python',
            'country_code': 'pk',
        }
        
        print("Requesting page through ScraperAPI...")
        response = requests.get(url, params=params, timeout=60)
        
        if response.status_code == 200:
            print("✓ Successfully retrieved page!")
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            jobs_data = []
            job_cards = soup.find_all('div', {'class': 'jobsearch-SerpJobCard'})
            
            print(f"Found {len(job_cards)} job listings")
            
            for job_card in job_cards[:10]:
                try:
                    title_elem = job_card.find('h2', {'class': 'jobTitle'})
                    if title_elem:
                        title = title_elem.get_text(strip=True)
                    else:
                        title = "N/A"
                    
                    link_elem = job_card.find('a', {'class': 'jcs-JobTitle'})
                    if link_elem:
                        link = link_elem.get('href', 'N/A')
                        if link != 'N/A' and not link.startswith('http'):
                            link = 'https://pk.indeed.com' + link
                    else:
                        link = "N/A"
                    
                    company_elem = job_card.find('span', {'class': 'companyName'})
                    company = company_elem.get_text(strip=True) if company_elem else "N/A"
                    
                    jobs_data.append({
                        "Job Title": title,
                        "Company Name": company,
                        "Link": link
                    })
                    
                except Exception as e:
                    print(f"Error parsing job: {e}")
                    continue
            
            if jobs_data:
                with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ["Job Title", "Company Name", "Link"]
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(jobs_data)
                
                print(f"\n✓ Successfully saved {len(jobs_data)} jobs to jobs.csv")
                return True
        else:
            print(f"Error: {response.status_code}")
            print(response.text[:500])
            return False
    
    except Exception as e:
        print(f"Error: {e}")
        return False

def try_longer_wait():
    """
    Try with much longer waits and undetected-chromedriver
    """
    print("\nAttempting with longer timeouts and undetected-chromedriver...")
    
    try:
        import undetected_chromedriver as uc
        from selenium.webdriver.common.by import By
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        import time
        
        options = uc.ChromeOptions()
        options.add_argument("--start-maximized")
        
        driver = uc.Chrome(options=options)
        
        try:
            print("Loading page...")
            driver.get("https://pk.indeed.com/jobs?q=Python")
            
            print("Waiting 30 seconds for Cloudflare to complete...")
            # Wait much longer for Cloudflare
            for i in range(30):
                print(f"  {i+1}/30 - Title: {driver.title}")
                if "Indeed" in driver.title or "job" in driver.title.lower():
                    print("  ✓ Page loaded!")
                    break
                time.sleep(1)
            
            time.sleep(5)
            
            # Check if past Cloudflare
            if "Just a moment" in driver.title:
                print("  ✗ Still blocked by Cloudflare")
                print("  This requires an API service like ScraperAPI")
                driver.quit()
                return False
            
            print("Waiting for JavaScript to render content...")
            
            # Wait for body to have content
            WebDriverWait(driver, 15).until(
                lambda d: len(d.find_elements(By.XPATH, "//div[@data-job-id]")) > 0 or 
                         len(d.find_elements(By.CLASS_NAME, "jobsearch-SerpJobCard")) > 0
            )
            
            print("Extracting jobs...")
            
            # Wait a bit more for interactive elements to load
            time.sleep(3)
            
            # Try to find job cards
            try:
                job_cards = driver.find_elements(By.CLASS_NAME, "jobsearch-SerpJobCard")
            except:
                # Alternative selector
                job_cards = driver.find_elements(By.XPATH, "//div[contains(@class, 'job')]")
            
            print(f"Found {len(job_cards)} job cards")
            
            if len(job_cards) == 0:
                print("No job cards found. Trying alternative selectors...")
                # Get all divs with data-job-id
                job_cards = driver.find_elements(By.XPATH, "//*[@data-job-id]")
                print(f"Found {len(job_cards)} with data-job-id")
            
            jobs_data = []
            
            for i, job_card in enumerate(job_cards[:10]):
                try:
                    # Try multiple selectors for title
                    title = "N/A"
                    link = "N/A"
                    company = "N/A"
                    
                    try:
                        title_elem = job_card.find_element(By.CSS_SELECTOR, "h2.jobTitle > a")
                        title = title_elem.text
                        link = title_elem.get_attribute("href")
                    except:
                        try:
                            title_elem = job_card.find_element(By.CSS_SELECTOR, "[data-testid='jobTitle']")
                            title = title_elem.text
                        except:
                            pass
                    
                    try:
                        company_elem = job_card.find_element(By.CLASS_NAME, "companyName")
                        company = company_elem.text
                    except:
                        try:
                            company_elem = job_card.find_element(By.CSS_SELECTOR, "[data-testid='companyName']")
                            company = company_elem.text
                        except:
                            pass
                    
                    if link and not link.startswith("http"):
                        link = "https://pk.indeed.com" + link
                    
                    jobs_data.append({
                        "Job Title": title,
                        "Company Name": company,
                        "Link": link
                    })
                    
                    if title != "N/A":
                        print(f"  [{i+1}] {title[:50]}...")
                except Exception as e:
                    print(f"  Error on card {i+1}: {e}")
                    pass
            
            if jobs_data:
                with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                    fieldnames = ["Job Title", "Company Name", "Link"]
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(jobs_data)
                
                print(f"\n✓ Successfully saved {len(jobs_data)} jobs!")
                return True
            
            driver.quit()
        except Exception as e:
            print(f"Error: {e}")
            driver.quit()
            return False
    
    except Exception as e:
        print(f"Could not use undetected-chromedriver: {e}")
        return False

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
        scrape_with_scraperapi(api_key)
    else:
        scrape_with_scraperapi()
