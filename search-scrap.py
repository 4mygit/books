import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

def scrape_and_match(url, search_text, case_sensitive=False):
    """
    Scrape a URL and find content matching the given text/string.
    
    Args:
        url (str): The URL to scrape
        search_text (str): The text to search for
        case_sensitive (bool): Whether the search should be case-sensitive
    
    Returns:
        dict: Dictionary containing matched content and metadata
    """
    try:
        # Set headers to mimic a browser request
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Fetch the webpage
        print(f"Fetching {url}...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # Parse the HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract all text
        page_text = soup.get_text(separator=' ', strip=True)
        
        # Prepare search text
        search_pattern = search_text if case_sensitive else search_text.lower()
        compare_text = page_text if case_sensitive else page_text.lower()
        
        # Find matches
        matches = []
        if search_pattern in compare_text:
            # Find all occurrences
            pattern = re.compile(re.escape(search_pattern), 
                               re.IGNORECASE if not case_sensitive else 0)
            
            for match in pattern.finditer(compare_text):
                start = max(0, match.start() - 100)
                end = min(len(page_text), match.end() + 100)
                
                context = page_text[start:end].strip()
                matches.append({
                    'position': match.start(),
                    'context': f"...{context}..."
                })
        
        # Extract page metadata
        title = soup.title.string if soup.title else "No title"
        
        # Extract all links
        links = []
        for link in soup.find_all('a', href=True):
            href = urljoin(url, link['href'])
            text = link.get_text(strip=True)
            links.append({'url': href, 'text': text})
        
        return {
            'url': url,
            'title': title,
            'search_text': search_text,
            'case_sensitive': case_sensitive,
            'matches_found': len(matches),
            'matches': matches,
            'page_length': len(page_text),
            'links_found': len(links),
            'links': links[:10] if links else []  # Return first 10 links
        }
    
    except requests.exceptions.RequestException as e:
        return {
            'url': url,
            'error': f"Failed to fetch URL: {str(e)}",
            'matches_found': 0,
            'matches': []
        }
    except Exception as e:
        return {
            'url': url,
            'error': f"An error occurred: {str(e)}",
            'matches_found': 0,
            'matches': []
        }


def print_results(results):
    """Pretty print the results."""
    print("\n" + "="*60)
    print("SCRAPING RESULTS")
    print("="*60)
    
    if 'error' in results:
        print(f"❌ Error: {results['error']}")
        return
    
    print(f"URL: {results['url']}")
    print(f"Title: {results['title']}")
    print(f"Page Length: {results['page_length']} characters")
    print(f"\nSearch Term: '{results['search_text']}'")
    print(f"Case Sensitive: {results['case_sensitive']}")
    print(f"Matches Found: {results['matches_found']}")
    
    if results['matches']:
        print("\n--- MATCHED CONTENT ---")
        for i, match in enumerate(results['matches'], 1):
            print(f"\nMatch {i} (Position: {match['position']}):")
            print(f"  {match['context']}")
    else:
        print("\nNo matches found.")
    
    if results['links']:
        print(f"\n--- LINKS FOUND ({results['links_found']} total, showing first 10) ---")
        for i, link in enumerate(results['links'], 1):
            print(f"{i}. {link['text'][:50]}")
            print(f"   {link['url']}")
    
    print("\n" + "="*60)


# Example usage
if __name__ == "__main__":
    # Configuration
   # URL = "https://example.com"
    #SEARCH_TEXT = "example"
    SEARCH_TEXT = "Babai"
    URL = "https://www.iana.org/help/example-domains"
    CASE_SENSITIVE = False
    
    # Run scraper
    results = scrape_and_match(URL, SEARCH_TEXT, CASE_SENSITIVE)
    
    # Print results
    print_results(results)
    
    # Or access results programmatically
    print(f"\nTotal matches: {results['matches_found']}")