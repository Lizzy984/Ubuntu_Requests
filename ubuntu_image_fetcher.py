import requests
import os
import hashlib
from urllib.parse import urlparse
from pathlib import Path

def calculate_file_hash(filepath):
    """Calculate MD5 hash of a file to check for duplicates."""
    hash_md5 = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except IOError:
        return None

def is_safe_to_download(response, max_size_mb=10):
    """
    Check if it's safe to download the file based on:
    - Content-Type (should be an image)
    - Content-Length (should be within reasonable limits)
    """
    # Check content type
    content_type = response.headers.get('Content-Type', '')
    if not content_type.startswith('image/'):
        return False, f"Unsupported content type: {content_type}"
    
    # Check content length
    content_length = response.headers.get('Content-Length')
    if content_length:
        size_mb = int(content_length) / (1024 * 1024)
        if size_mb > max_size_mb:
            return False, f"File too large: {size_mb:.2f}MB (max {max_size_mb}MB)"
    
    return True, "Safe to download"

def download_image(url, download_dir):
    """Download an image from a URL and save it to the specified directory."""
    try:
        # Send HEAD request first to check headers
        head_response = requests.head(url, timeout=10, allow_redirects=True)
        head_response.raise_for_status()
        
        # Check if it's safe to download
        is_safe, message = is_safe_to_download(head_response)
        if not is_safe:
            return False, message
        
        # Get filename from URL or generate one
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename or '.' not in filename:
            # Generate filename based on URL hash and common image extension
            content_type = head_response.headers.get('Content-Type', 'image/jpeg')
            extension = content_type.split('/')[-1]
            if extension == 'jpeg':
                extension = 'jpg'
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            filename = f"image_{url_hash}.{extension}"
        
        filepath = os.path.join(download_dir, filename)
        
        # Check if file already exists with same content
        if os.path.exists(filepath):
            # Send GET request to compare content
            response = requests.get(url, stream=True, timeout=10)
            response.raise_for_status()
            
            # Calculate hash of existing file and new content
            existing_hash = calculate_file_hash(filepath)
            
            temp_hash = hashlib.md5()
            for chunk in response.iter_content(chunk_size=4096):
                if chunk:
                    temp_hash.update(chunk)
            
            if existing_hash == temp_hash.hexdigest():
                return True, f"Image already exists: {filename}"
        
        # Download the image
        response = requests.get(url, stream=True, timeout=10)
        response.raise_for_status()
        
        # Save the image
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        return True, f"Successfully fetched: {filename}"
    
    except requests.exceptions.RequestException as e:
        return False, f"Connection error: {e}"
    except Exception as e:
        return False, f"An error occurred: {e}"

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    print("Ubuntu: 'I am because we are'")
    print("This tool connects us to the global community through shared resources.\n")
    
    # Create directory if it doesn't exist
    download_dir = "Fetched_Images"
    os.makedirs(download_dir, exist_ok=True)
    
    # Get URLs from user
    urls_input = input("Please enter image URLs (separated by commas): ")
    urls = [url.strip() for url in urls_input.split(',') if url.strip()]
    
    if not urls:
        print("No URLs provided. Exiting.")
        return
    
    successful_downloads = 0
    
    for url in urls:
        print(f"\nAttempting to fetch: {url}")
        success, message = download_image(url, download_dir)
        
        if success:
            print(f"✓ {message}")
            successful_downloads += 1
        else:
            print(f"✗ {message}")
    
    print(f"\nFetched {successful_downloads} of {len(urls)} images successfully.")
    print("Connection strengthened. Community enriched.")

if __name__ == "__main__":
    main()