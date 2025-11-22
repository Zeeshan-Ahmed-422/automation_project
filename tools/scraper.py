import requests
from bs4 import BeautifulSoup
import logging

def run(**kwargs):
    """
    SIMPLE Scraper that just works
    """
    # Get whatever input we receive
    urls_input = kwargs.get("urls") or kwargs.get("url") or kwargs.get("input") or []
    query = kwargs.get("query", "")
    
    logging.info(f"📥 Scraper received input type: {type(urls_input)}")
    
    # Extract URLs from whatever input we get
    urls = []
    if isinstance(urls_input, list) and urls_input:
        for item in urls_input:
            if isinstance(item, dict) and 'link' in item:
                urls.append(item['link'])
                logging.info(f"  🔗 Found URL: {item['link'][:60]}...")
    
    # If no URLs found, use the search query to get relevant URLs
    if not urls and query:
        logging.info(f"🔄 Using query-based URLs: {query}")
        if "phone" in query.lower() and "pakistan" in query.lower():
            urls = [
                "https://priceoye.pk/mobiles",
                "https://mobileupdates.com.pk/",
                "https://www.gsmarena.com/"
            ]
    
    # If still no URLs, use default phone URLs
    if not urls:
        urls = [
            "https://priceoye.pk/mobiles",
            "https://mobileupdates.com.pk/", 
            "https://www.gsmarena.com/"
        ]
        logging.info("📱 Using default phone URLs")
    
    logging.info(f"🌐 Scraping {len(urls)} URLs")
    
    scraped = []
    for url in urls[:3]:  # Limit to 3 URLs
        try:
            logging.info(f"Scraping: {url[:70]}...")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, timeout=10, headers=headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.title.string if soup.title else "No title"
            
            # Get content from paragraphs
            paragraphs = soup.find_all('p')
            content = ' '.join([p.get_text(strip=True) for p in paragraphs[:8]])
            
            if not content.strip():
                content = "Content not easily extractable"
            
            scraped.append({
                "url": url,
                "title": title,
                "content": content[:800],  # Limit content
                "status": "success"
            })
            logging.info(f"✅ Scraped: {title[:50]}...")
            
        except Exception as e:
            logging.error(f"❌ Failed: {str(e)}")
            scraped.append({
                "url": url,
                "title": "Scraping failed", 
                "content": f"Error: {str(e)}",
                "status": "failed"
            })
    
    logging.info(f"📄 Done: {len([s for s in scraped if s['status'] == 'success'])} successful")
    return scraped