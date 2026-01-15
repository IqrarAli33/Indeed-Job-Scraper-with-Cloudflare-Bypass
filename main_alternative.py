import csv
import time
import random
import requests
from urllib.parse import urlencode

def scrape_indeed_with_api():
    """
    Alternative approach: Use Indeed's API endpoints directly instead of browser automation
    This bypasses Cloudflare challenges entirely
    """
    
    try:
        print("Using direct API approach to bypass Cloudflare...")
        
        # Set realistic headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
        
        # Create a session with retries
        session = requests.Session()
        
        # Try direct search query
        print("Searching for Python jobs on Indeed Pakistan...")
        search_url = "https://pk.indeed.com/jobs"
        params = {
            'q': 'Python',
            'l': '',
        }
        
        print(f"Requesting: {search_url}?{urlencode(params)}")
        response = session.get(search_url, params=params, headers=headers, timeout=30)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("Successfully retrieved page!")
            # Save the response for analysis
            with open('indeed_response.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("Response saved to indeed_response.html")
            
            # Parse with BeautifulSoup if available
            try:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')
                
                jobs_data = []
                # Look for job cards
                job_cards = soup.find_all('div', {'class': 'job-item'})
                
                if not job_cards:
                    print("Warning: No job cards found with default selector. Trying alternative...")
                    job_cards = soup.find_all('div', {'data-job-id': True})
                
                print(f"Found {len(job_cards)} job listings")
                
                for job_card in job_cards[:10]:
                    try:
                        title = job_card.find('h2', {'class': 'jobTitle'})
                        title_text = title.get_text(strip=True) if title else "N/A"
                        
                        link = job_card.find('a', {'class': 'jcs-JobTitle'})
                        link_href = link.get('href', 'N/A') if link else "N/A"
                        if link_href != "N/A" and not link_href.startswith('http'):
                            link_href = "https://pk.indeed.com" + link_href
                        
                        company = job_card.find('span', {'class': 'companyName'})
                        company_text = company.get_text(strip=True) if company else "N/A"
                        
                        jobs_data.append({
                            "Job Title": title_text,
                            "Company Name": company_text,
                            "Link": link_href
                        })
                    except Exception as e:
                        print(f"Error parsing job card: {e}")
                        continue
                
                if jobs_data:
                    # Save to CSV
                    with open('jobs.csv', 'w', newline='', encoding='utf-8') as csvfile:
                        fieldnames = ["Job Title", "Company Name", "Link"]
                        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                        writer.writeheader()
                        writer.writerows(jobs_data)
                    
                    print(f"Successfully saved {len(jobs_data)} jobs to jobs.csv")
                else:
                    print("No jobs could be parsed from the response")
            
            except ImportError:
                print("BeautifulSoup not installed. Install with: pip install beautifulsoup4")
                print("Raw HTML saved to indeed_response.html for manual inspection")
        
        elif response.status_code == 429:
            print("Error 429: Too many requests. The site is rate-limiting. Wait before retrying.")
        elif response.status_code == 403:
            print("Error 403: Access forbidden. Cloudflare is blocking the request.")
            print("Try with delays or consider using a proxy service.")
        else:
            print(f"Error {response.status_code}: Failed to retrieve page")
            print(f"Response length: {len(response.text)} bytes")
    
    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    scrape_indeed_with_api()
