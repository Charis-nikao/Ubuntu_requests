import os
import requests
from urllib.parse import urlparse
import hashlib

def is_safe_content(response):
    """
    Check HTTP headers to confirm it's likely an image.
    Returns True if content is safe to download.
    """
    content_type = response.headers.get('Content-Type', '')
    if not content_type.startswith('image/'):
        print(f"⚠️ Skipping: Not an image file (Content-Type: {content_type})")
        return False

    # Optional: Limit size to avoid huge downloads
    content_length = response.headers.get('Content-Length')
    if content_length and int(content_length) > 10 * 1024 * 1024:  # 10 MB limit
        print(f"⚠️ Skipping: File too large ({int(content_length)/1024/1024:.2f} MB)")
        return False

    return True


def generate_filename(url, directory):
    """
    Generate a safe, unique filename.
    Avoid duplicates by hashing URL content.
    """
    parsed_url = urlparse(url)
    base_name = os.path.basename(parsed_url.path)

    if not base_name:
        base_name = "image.jpg"

    # Add a short hash of the URL to avoid duplicates
    hash_suffix = hashlib.md5(url.encode()).hexdigest()[:8]
    filename = f"{os.path.splitext(base_name)[0]}_{hash_suffix}{os.path.splitext(base_name)[1]}"
    return os.path.join(directory, filename)


def download_image(url, directory, seen_hashes):
    """
    Download one image safely and save it if not duplicate.
    """
    try:
        response = requests.get(url, timeout=10, stream=True)
        response.raise_for_status()

        # Verify safe content before downloading
        if not is_safe_content(response):
            return

        # Compute hash of content to check for duplicates
        content = response.content
        content_hash = hashlib.md5(content).hexdigest()
        if content_hash in seen_hashes:
            print(f"🔁 Duplicate detected for {url}, skipping.")
            return
        seen_hashes.add(content_hash)

        filename = generate_filename(url, directory)
        with open(filename, "wb") as file:
            file.write(content)

        print(f"✅ Downloaded: {filename}")

    except requests.exceptions.MissingSchema:
        print(f"❌ Invalid URL format: {url}")
    except requests.exceptions.ConnectionError:
        print(f"❌ Connection error for: {url}")
    except requests.exceptions.HTTPError as err:
        print(f"❌ HTTP error for {url}: {err}")
    except requests.exceptions.Timeout:
        print(f"⏳ Timeout while fetching: {url}")
    except Exception as e:
        print(f"⚠️ Unexpected error for {url}: {e}")


def main():
    print("=== Multi Image Fetcher ===")
    print("A community-minded downloader that respects, shares, and protects.\n")

    urls_input = input("Enter image URLs (comma or space separated): ").strip()
    if not urls_input:
        print("⚠️ No URLs provided. Exiting gracefully.")
        return

    # Split by comma or space
    urls = [u.strip() for u in urls_input.replace(',', ' ').split() if u.strip()]
    directory = "Fetched_Images"
    os.makedirs(directory, exist_ok=True)

    print(f"\n📁 Directory ready: {directory}")
    print(f"🌍 Preparing to download {len(urls)} image(s)...\n")

    seen_hashes = set()
    for url in urls:
        download_image(url, directory, seen_hashes)

    print("\n🤝 All done — images fetched responsibly and duplicates avoided.")


if __name__ == "__main__":
    main()
