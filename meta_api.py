import requests
import os
from dotenv import load_dotenv

load_dotenv()

USER_TOKEN = os.getenv("META_USER_TOKEN")

def get_all_pages():
    """Παίρνει όλες τις Pages που διαχειρίζεσαι"""
    url = "https://graph.facebook.com/v19.0/me/accounts"
    params = {"access_token": USER_TOKEN}
    response = requests.get(url, params=params)
    data = response.json()

    if "error" in data:
        print(f"❌ Meta API Error: {data['error']['message']}")
        return []

    return data.get("data", [])

def download_image(url, filename):
    """Κατεβάζει μια εικόνα τοπικά"""
    response = requests.get(url)
    if response.status_code == 200:
        with open(filename, "wb") as f:
            f.write(response.content)
        return filename
    return None

def get_scheduled_posts(page_token, page_id):
    """Παίρνει τα scheduled posts μιας συγκεκριμένης Page"""
    url = f"https://graph.facebook.com/v19.0/{page_id}/scheduled_posts"
    params = {
        "fields": "message,scheduled_publish_time,attachments{media,type,url}",
        "access_token": page_token,
    }
    response = requests.get(url, params=params)
    data = response.json()

    if "error" in data:
        print(f"❌ Error για page {page_id}: {data['error']['message']}")
        return []

    posts = []
    for post in data.get("data", []):
        images = []

        # Παίρνει τις εικόνες από τα attachments
        attachments = post.get("attachments", {}).get("data", [])
        for i, attachment in enumerate(attachments):
            media = attachment.get("media", {})
            image_url = media.get("image", {}).get("src")
            media_type = attachment.get("type", "")

            if image_url and media_type != "video_inline":
                filename = f"temp_img_{post['id']}_{i}.jpg"
                downloaded = download_image(image_url, filename)
                if downloaded:
                    images.append(downloaded)

        posts.append({ 
            "id": post.get("id"),
            "caption": post.get("message", ""),
            "scheduled_time": post.get("scheduled_publish_time", ""),
            "images": images,
            "platform": "Facebook",
        })

    print(f"✅ Βρέθηκαν {len(posts)} posts")
    return posts


if __name__ == "__main__":
    print("🔍 Παίρνω λίστα Pages...")
    pages = get_all_pages()
    if pages:
        for page in pages:
            print(f"✅ Page: {page['name']} | ID: {page['id']}")
    else:
        print("❌ Δεν βρέθηκαν Pages — έλεγξε το token στο .env")