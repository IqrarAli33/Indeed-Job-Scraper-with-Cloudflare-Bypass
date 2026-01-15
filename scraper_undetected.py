"""
REAL SOLUTION: Using undetected-chromedriver
This is specifically designed to bypass Cloudflare and other anti-bot systems
"""
import csv
import time
import random
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_indeed_jobs():
    print("="*60)
    print("Starting Indeed Job Scraper with Cloudflare Bypass")
    print("="*60)
    
    # Create undetected Chrome driver
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    
    driver = uc.Chrome(options=options, version_main=None)
    
    try:
        print("\n1. Navigating to Indeed Pakistan...")
        driver.get("https://pk.indeed.com/jobs?q=Python")
        
        print("2. Waiting for page to load after Cloudflare...")
        time.sleep(5)
        
        # Check if we're past Cloudflare
        print(f"   Current URL: {driver.current_url}")
        print(f"   Page title: {driver.title}")
        
        # Take a screenshot to verify
        driver.save_screenshot("indeed_after_cf.png")
        print("   Screenshot saved: indeed_after_cf.png")
        
        # Wait for job results to load
        print("\n3. Waiting for job listings to appear...")
        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "jobsearch-SerpJobCard"))
            )
            print("   ✓ Job listings loaded!")
        except Exception as e:
            print(f"   Warning: Could not find job cards: {e}")
            # Try alternative selectors
            try:
                WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.XPATH, "//div[@data-job-id]"))
                )
                print("   ✓ Found job listings with alternative selector")
            except:
                print("   Could not find job listings")
                return False
        
        # Extract job data
        print("\n4. Extracting job data...")
        jobs_data = []
        
        try:
            # Try primary selector
            job_cards = driver.find_elements(By.CLASS_NAME, "jobsearch-SerpJobCard")
        except:
            # Try alternative
            job_cards = driver.find_elements(By.XPATH, "//div[@data-job-id]")
        
        print(f"   Found {len(job_cards)} job listings")
        
        for i, job_card in enumerate(job_cards[:10]):
            try:
                # Extract title
                try:
                    title_elem = job_card.find_element(By.CSS_SELECTOR, "h2.jobTitle > a")
                    title = title_elem.text
                    link = title_elem.get_attribute("href")
                    if link and not link.startswith("http"):
                        link = "https://pk.indeed.com" + link
                except:
                    title = "N/A"
                    link = "N/A"
                
                # Extract company
                try:
                    company = job_card.find_element(By.CLASS_NAME, "companyName").text
                except:
                    company = "N/A"
                
                jobs_data.append({
                    "Job Title": title,
                    "Company Name": company,
                    "Link": link
                })
                
                print(f"   [{i+1}] {title[:50]}... - {company}")
            
            except Exception as e:
                print(f"   Error parsing job {i+1}: {e}")
                continue
        
        # Save to CSV
        if jobs_data:
            print(f"\n5. Saving {len(jobs_data)} jobs to jobs.csv...")
            with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ["Job Title", "Company Name", "Link"]
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(jobs_data)
            
            print("   ✓ Successfully saved jobs.csv")
            return True
        else:
            print("   ✗ No jobs were extracted")
            return False
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        driver.save_screenshot("error_screenshot.png")
        return False
    
    finally:
        print("\n6. Closing browser...")
        driver.quit()
        print("   Done!")

if __name__ == "__main__":
    success = scrape_indeed_jobs()
    if success:
        print("\n" + "="*60)
        print("✓ SCRAPING SUCCESSFUL!")
        print("Check jobs.csv for results")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("✗ Scraping failed. Check error_screenshot.png")
        print("="*60)
