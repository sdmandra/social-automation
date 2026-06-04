import os
import json
import logging
from dotenv import load_dotenv
from meta_api import get_scheduled_posts, get_all_pages
from google_files import get_creds, upload_to_drive
from pdf_generator import generate_pdf

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s"
)

def load_clients():
    """Φορτώνει τους πελάτες από το clients.json"""
    with open("clients.json", "r", encoding="utf-8") as f:
        return json.load(f)

def run_pipeline():
    logging.info("🚀 Ξεκινάει το Social Media Report Pipeline...")

    creds = get_creds()
    clients = load_clients()

    # Παίρνει όλες τις Pages και τα tokens τους
    pages = get_all_pages()
    pages_map = {page["id"]: page["access_token"] for page in pages}

    for client in clients:
        logging.info(f"📋 Επεξεργασία: {client['name']}")

        page_token = pages_map.get(client["page_id"])
        if not page_token:
            logging.error(f"❌ Δεν βρέθηκε token για {client['name']}")
            continue

        try:
            posts = get_scheduled_posts(page_token, client["page_id"])
            if not posts:
                logging.warning(f"⚠️ Δεν βρέθηκαν posts για {client['name']}")
                continue

            pdf_path = generate_pdf(posts, f"report_{client['name']}.pdf")
            drive_link = upload_to_drive(pdf_path, client["drive_folder_id"], creds)
            logging.info(f"✅ {client['name']} → {drive_link}")

        except Exception as e:
            logging.error(f"❌ Error για {client['name']}: {e}")

    logging.info("🎉 Pipeline ολοκληρώθηκε!")

if __name__ == "__main__":
    run_pipeline()