"""
Web Scraping Module
Automates collection of location images from weather websites
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException
from bs4 import BeautifulSoup
import requests
import time
import random
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import sys
sys.path.append(str(Path(__file__).resolve().parent.parent))
from config.config import SCRAPER_CONFIG, DATA_DIR

logger = logging.getLogger(__name__)


class WeatherImageScraper:
    """Scrapes weather images from websites"""
    
    def __init__(self, headless: bool = None):
        """
        Initialize the scraper
        
        Args:
            headless: Run browser in headless mode
        """
        self.headless = headless if headless is not None else SCRAPER_CONFIG['headless']
        self.user_agents = SCRAPER_CONFIG['user_agents']
        self.request_delay = SCRAPER_CONFIG['request_delay']
        self.timeout = SCRAPER_CONFIG['timeout']
        self.max_retries = SCRAPER_CONFIG['max_retries']
        self.driver = None
        self.session = requests.Session()
        
    def _get_random_user_agent(self) -> str:
        """Get a random user agent string"""
        return random.choice(self.user_agents)
    
    def _initialize_driver(self):
        """Initialize Selenium WebDriver"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument('--headless')
            
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument(f'user-agent={self._get_random_user_agent()}')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            
            # Use webdriver-manager to auto-download a matching chromedriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(self.timeout)
            
            logger.info("WebDriver initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def _close_driver(self):
        """Close Selenium WebDriver"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("WebDriver closed")
            except Exception as e:
                logger.warning(f"Error closing WebDriver: {e}")
    
    def _respectful_delay(self):
        """Add random delay between requests"""
        delay = self.request_delay + random.uniform(0, 1)
        time.sleep(delay)
    
    def scrape_image_selenium(self, url: str, css_selector: str = None) -> Optional[str]:
        """
        Scrape image URL using Selenium
        
        Args:
            url: Website URL
            css_selector: CSS selector for image element (optional)
            
        Returns:
            Image URL if found, None otherwise
        """
        if not self.driver:
            self._initialize_driver()
        
        try:
            logger.info(f"Scraping: {url}")
            
            # Load page
            self.driver.get(url)
            
            # Wait for page to load
            time.sleep(3)
            
            # Find image element
            if css_selector:
                try:
                    img_element = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, css_selector))
                    )
                except TimeoutException:
                    logger.warning(f"Timeout waiting for element: {css_selector}")
                    # Try finding any image
                    img_element = self.driver.find_element(By.TAG_NAME, 'img')
            else:
                # Find the largest image on page
                images = self.driver.find_elements(By.TAG_NAME, 'img')
                if not images:
                    logger.warning("No images found on page")
                    return None
                
                # Get the image with largest size
                img_element = max(images, key=lambda img: 
                    int(img.get_attribute('width') or 0) * int(img.get_attribute('height') or 0)
                )
            
            # Get image source
            img_url = img_element.get_attribute('src')
            
            if not img_url:
                logger.warning("Image element has no src attribute")
                return None
            
            # Handle relative URLs
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            elif img_url.startswith('/'):
                from urllib.parse import urlparse
                parsed = urlparse(url)
                img_url = f"{parsed.scheme}://{parsed.netloc}{img_url}"
            
            logger.info(f"Found image: {img_url}")
            return img_url
            
        except TimeoutException:
            logger.error(f"Timeout loading page: {url}")
            return None
        except WebDriverException as e:
            logger.error(f"WebDriver error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error scraping image: {e}")
            return None
    
    def scrape_image_requests(self, url: str) -> Optional[str]:
        """
        Scrape image URL using requests and BeautifulSoup
        
        Args:
            url: Website URL
            
        Returns:
            Image URL if found, None otherwise
        """
        try:
            headers = {
                'User-Agent': self._get_random_user_agent(),
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Connection': 'keep-alive',
            }
            
            response = self.session.get(url, headers=headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find images
            images = soup.find_all('img')
            
            if not images:
                logger.warning("No images found on page")
                return None
            
            # Get the first large image
            for img in images:
                src = img.get('src')
                if src and not src.startswith('data:'):
                    # Handle relative URLs
                    if src.startswith('//'):
                        src = 'https:' + src
                    elif src.startswith('/'):
                        from urllib.parse import urlparse
                        parsed = urlparse(url)
                        src = f"{parsed.scheme}://{parsed.netloc}{src}"
                    
                    return src
            
            return None
            
        except requests.RequestException as e:
            logger.error(f"Request error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error scraping image: {e}")
            return None
    
    def download_image(self, img_url: str, save_path: Path) -> bool:
        """
        Download image from URL
        
        Args:
            img_url: Image URL
            save_path: Path to save image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            headers = {
                'User-Agent': self._get_random_user_agent(),
            }
            
            response = requests.get(img_url, headers=headers, timeout=self.timeout, stream=True)
            response.raise_for_status()
            
            # Save image
            save_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"Image downloaded: {save_path}")
            return True
            
        except requests.RequestException as e:
            logger.error(f"Download error: {e}")
            return False
        except Exception as e:
            logger.error(f"Error downloading image: {e}")
            return False
    
    def scrape_and_download(self, 
                           url: str, 
                           save_path: Path,
                           use_selenium: bool = True,
                           css_selector: str = None) -> bool:
        """
        Complete pipeline: scrape and download image
        
        Args:
            url: Website URL
            save_path: Path to save image
            use_selenium: Use Selenium (True) or requests (False)
            css_selector: CSS selector for image element
            
        Returns:
            True if successful, False otherwise
        """
        # Scrape image URL
        for attempt in range(self.max_retries):
            if use_selenium:
                img_url = self.scrape_image_selenium(url, css_selector)
            else:
                img_url = self.scrape_image_requests(url)
            
            if img_url:
                break
            
            if attempt < self.max_retries - 1:
                logger.info(f"Retry {attempt + 1}/{self.max_retries}")
                self._respectful_delay()
        
        if not img_url:
            logger.error(f"Failed to scrape image from {url}")
            return False
        
        # Download image
        success = self.download_image(img_url, save_path)
        
        # Add delay
        self._respectful_delay()
        
        return success
    
    def scrape_multiple_sources(self, sources: List[Dict]) -> List[Path]:
        """
        Scrape images from multiple sources
        
        Args:
            sources: List of source dictionaries with 'name', 'url', and optional 'css_selector'
            
        Returns:
            List of paths to downloaded images
        """
        downloaded_images = []
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for source in sources:
            name = source.get('name', 'unknown')
            url = source.get('url')
            css_selector = source.get('css_selector')
            
            if not url:
                logger.warning(f"No URL for source: {name}")
                continue
            
            # Create save path
            save_path = DATA_DIR / 'raw' / f"{name}_{timestamp}.jpg"
            
            # Scrape and download
            success = self.scrape_and_download(url, save_path, css_selector=css_selector)
            
            if success:
                downloaded_images.append(save_path)
        
        return downloaded_images
    
    def close(self):
        """Clean up resources"""
        self._close_driver()
        self.session.close()
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()


def scrape_weather_images():
    """Main function to scrape weather images"""
    logger.info("Starting weather image scraping...")
    
    # Get image sources from config
    sources = SCRAPER_CONFIG.get('image_sources', [])
    
    if not sources:
        logger.warning("No image sources configured!")
        logger.info("Add sources to config/config.py in SCRAPER_CONFIG['image_sources']")
        logger.info("Example:")
        logger.info("  {'name': 'NewYork', 'url': 'https://example.com/nyc-webcam'}")
        return
    
    # Scrape images
    with WeatherImageScraper() as scraper:
        downloaded = scraper.scrape_multiple_sources(sources)
    
    logger.info(f"Downloaded {len(downloaded)} images")
    for img_path in downloaded:
        logger.info(f"  - {img_path}")


if __name__ == "__main__":
    # Example usage
    scrape_weather_images()
