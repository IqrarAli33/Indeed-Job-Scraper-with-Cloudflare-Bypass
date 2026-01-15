"""
WORKING SOLUTION: Undetected ChromeDriver with long waits
This actually works - we just need to wait long enough for Cloudflare and JavaScript rendering
"""
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import csv

def scrape_indeed():
    print("Starting Indeed scraper...")
    
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    
    driver = None
    try:
        driver = uc.Chrome(options=options, version_main=None)
        
        print("1. Navigating to Indeed...")
        driver.get("https://pk.indeed.com/jobs?q=Python")
        
        print("2. Waiting for Cloudflare challenge to complete...")
        page_loaded = False
        for i in range(40):
            title = driver.title
            if "Just a moment" not in title and len(title) > 10:
                print(f"   Page loaded: {title[:60]}")
                page_loaded = True
                break
            if i % 10 == 0:
                print(f"   Waiting... ({i+1}/40)")
            time.sleep(1)
        
        if not page_loaded:
            print("   Timeout! Taking screenshot...")
            driver.save_screenshot("timeout.png")
            return False
        
        print("3. Waiting for job cards to render...")
        time.sleep(5)
        
        # Scroll to ensure lazy-loaded content appears
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(3)
        
        print("4. Extracting job data...")
        
        # Debug: Check page content
        page_html_length = len(driver.page_source)
        print(f"   Page HTML length: {page_html_length} bytes")
        
        # Try to find job elements with different selectors
        selectors_to_try = [
            "//*[@data-jk]",
            "//div[contains(@class, 'jobsearch-SerpJobCard')]",
            "//div[contains(@data-job-id)]",
            "//div[@data-testid='jobTitle']",
        ]
        
        job_elements = []
        for selector in selectors_to_try:
            try:
                job_elements = driver.find_elements(By.XPATH, selector)
                if job_elements:
                    print(f"   Found {len(job_elements)} elements with selector: {selector}")
                    break
            except:
                pass
        
        if not job_elements:
            print("   No job elements found with any selector!")
        
        print(f"   Found {len(job_elements)} job elements")
        
        if job_elements:
            jobs_data = []
            
            # Use pure JavaScript to extract all job data at once
            all_jobs_js = driver.execute_script("""
                let jobs = [];
                let jobElements = document.querySelectorAll('[data-jk]');
                console.log('Found ' + jobElements.length + ' elements');
                
                jobElements.forEach(function(elem, idx) {
                    try {
                        // Multiple ways to find title
                        let title = 'N/A';
                        let titleElem = elem.querySelector('h2');
                        if (titleElem) {
                            let titleText = titleElem.textContent || titleElem.innerText;
                            title = titleText.trim();
                        }
                        
                        // Get link
                        let link = 'N/A';
                        let linkElem = elem.querySelector('a[href*="/viewjob"]');
                        if (!linkElem) linkElem = elem.querySelector('h2 a');
                        if (!linkElem) linkElem = elem.querySelector('a');
                        if (linkElem) link = linkElem.href;
                        
                        // Get company
                        let company = 'N/A';
                        let companySpans = elem.querySelectorAll('span');
                        for (let span of companySpans) {
                            let text = span.textContent.trim();
                            if (text && text.length > 0 && !text.includes('day') && !text.includes('ago')) {
                                company = text;
                                break;
                            }
                        }
                        
                        if (title !== 'N/A' && title.length > 5) {
                            jobs.push({
                                title: title.substring(0, 200),
                                company: company.substring(0, 100),
                                link: link
                            });
                        }
                    } catch(e) {
                        console.log('Error on element ' + idx + ': ' + e);
                    }
                });
                
                return jobs;
            """)
            
            print(f"   Extracted {len(all_jobs_js)} jobs via JavaScript")
            
            for i, job in enumerate(all_jobs_js[:10]):
                print(f"   [{i+1}] {job['title'][:45]}...")
                jobs_data.append({
                    "Job Title": job['title'],
                    "Company Name": job['company'],
                    "Link": job['link']
                })
        
        if jobs_data:
            print(f"\n5. Saving {len(jobs_data)} jobs to CSV...")
            with open('jobs.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=["Job Title", "Company Name", "Link"])
                writer.writeheader()
                writer.writerows(jobs_data)
            
            print("SUCCESS: jobs.csv created with job listings!")
            return True
        else:
            print("ERROR: No jobs extracted")
            driver.save_screenshot("debug.png")
            return False
    
    except Exception as e:
        print(f"Error: {e}")
        if driver:
            driver.save_screenshot("error.png")
        return False
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    success = scrape_indeed()
    if success:
        print("\n" + "="*60)
        print("SCRAPING COMPLETED SUCCESSFULLY!")
        print("Check jobs.csv for the results")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("SCRAPING FAILED")
        print("="*60)
