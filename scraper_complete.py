"""
FINAL WORKING SOLUTION: Undetected ChromeDriver + BeautifulSoup HTML Parsing
Uses undetected-chromedriver to bypass Cloudflare, then parses HTML with BeautifulSoup
"""
import undetected_chromedriver as uc
import time
import csv
from bs4 import BeautifulSoup

def scrape_indeed():
    print("="*70)
    print("INDEED JOB SCRAPER - CLOUDFLARE BYPASS SOLUTION")
    print("="*70)
    
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    
    driver = None
    try:
        print("\n1. Launching undetected Chrome browser...")
        driver = uc.Chrome(options=options, version_main=None)
        
        print("2. Navigating to Indeed Pakistan...")
        driver.get("https://pk.indeed.com/jobs?q=Python")
        
        print("3. Waiting for Cloudflare to complete...")
        page_loaded = False
        for i in range(50):
            title = driver.title
            if "Just a moment" not in title:
                print(f"   SUCCESS - Page loaded: {title}")
                page_loaded = True
                break
            if i % 10 == 0:
                print(f"   Waiting... ({i+1}/50)")
            time.sleep(1)
        
        if not page_loaded:
            print("   FAILED - Page did not load within timeout")
            return False
        
        print("4. Waiting for JavaScript to render...")
        time.sleep(4)
        
        print("5. Scrolling page to load more content...")
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        print("6. Extracting job data from HTML...")
        
        # Get the page source
        page_source = driver.page_source
        
        # Save HTML for debugging
        with open('page_source.html', 'w', encoding='utf-8') as f:
            f.write(page_source)
        print("   Page source saved to page_source.html")
        
        soup = BeautifulSoup(page_source, 'html.parser')
        
        # Find all job listings
        # Indeed uses data-jk attribute for job cards
        job_cards = soup.find_all(attrs={'data-jk': True})
        
        print(f"   Found {len(job_cards)} job cards in HTML")
        
        jobs_data = []
        
        for idx, card in enumerate(job_cards[:15]):
            try:
                title = "N/A"
                link = "N/A"
                company = "N/A"
                
                # The card itself is an <a> tag with the title in aria-label or text content
                if card.name == 'a' and card.get('aria-label'):
                    # Extract title from aria-label
                    aria_label = card.get('aria-label')
                    if 'full details of' in aria_label.lower():
                        title = aria_label.replace('full details of ', '').replace('(Opens in new tab)', '').strip()
                    else:
                        title = aria_label.strip()
                    
                    # Get link
                    link = card.get('href', 'N/A')
                    if link and not link.startswith('http') and link.startswith('/'):
                        link = 'https://pk.indeed.com' + link
                
                else:
                    # Alternative: Get from text content
                    title = card.get_text(strip=True)
                    link = card.get('href', 'N/A')
                
                # Find company name - look in nearby spans or divs
                # Company is often in a span with specific classes
                parent_div = card.find_parent('div')
                if parent_div:
                    # Look for company info in parent
                    all_text = parent_div.get_text(' ', strip=True)
                    parts = all_text.split()
                    
                    # Company is usually one of the first non-title items
                    # For now, try to find it in spans
                    spans = parent_div.find_all('span')
                    for span in spans:
                        span_text = span.get_text(strip=True)
                        # Filter out common non-company text
                        if (span_text and len(span_text) > 2 and len(span_text) < 60 and 
                            'day' not in span_text.lower() and 'apply' not in span_text.lower() and
                            'new' not in span_text.lower() and 'save' not in span_text.lower()):
                            company = span_text
                            break
                
                # Only add if we got a valid title
                if title and title != "N/A" and len(title) > 3:
                    jobs_data.append({
                        "Job Title": title[:200],
                        "Company Name": company[:100],
                        "Link": link
                    })
                    
                    print(f"   [{idx+1}] {title[:55]}...")
                    
            except Exception as e:
                print(f"   [{idx+1}] ERROR: {str(e)[:50]}")
                pass
        
        if not jobs_data:
            print("\nWARNING: No jobs were extracted!")
            print("Trying alternative parsing method...")
            
            # Alternative: Look for any divs with job data
            all_divs = soup.find_all('div')
            print(f"Total divs in page: {len(all_divs)}")
            
            # Try to find by class names
            for div in all_divs[:50]:
                classes = div.get('class', [])
                if any('job' in str(c).lower() for c in classes):
                    print(f"Found div with job class: {classes}")
            
            return False
        
        print(f"\n7. Saving {len(jobs_data)} jobs to jobs.csv...")
        
        with open('jobs.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=["Job Title", "Company Name", "Link"])
            writer.writeheader()
            writer.writerows(jobs_data)
        
        print("✓ SUCCESS: jobs.csv created!")
        return True
        
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        
        if driver:
            try:
                driver.save_screenshot("error.png")
                print("Error screenshot saved as error.png")
            except:
                pass
        
        return False
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    success = scrape_indeed()
    
    print("\n" + "="*70)
    if success:
        print("SUCCESS: SCRAPING COMPLETED!")
        print("Check jobs.csv for the extracted job listings")
    else:
        print("FAILED: SCRAPING FAILED")
        print("Check error.png or error_screenshot.png for debugging")
    print("="*70)
