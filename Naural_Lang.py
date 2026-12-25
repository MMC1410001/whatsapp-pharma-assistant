

# Stable code : Natural Language

from dotenv import load_dotenv
from fastapi import APIRouter, Request, HTTPException,BackgroundTasks
from fastapi.responses import PlainTextResponse  # if not already imported
from pydantic import BaseModel
import requests
import json
import os
from mongodb_handler import MongoDBHandler
from gcs import upload_to_gcs
from datetime import datetime
from fastapi import BackgroundTasks
import google.generativeai as genai
import logging
from qdrant import QdrantEmbedder
import tempfile
import os
from google.cloud import storage
from io import BytesIO

qdrant = QdrantEmbedder()


router = APIRouter()
load_dotenv()


os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key1.json"

# Define your actual GCS bucket name
GCS_BUCKET_NAME = "pharmagpt-transcripts"

logging.basicConfig(
    level=logging.INFO,  
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Environment variables
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
WHATSAPP_API_URL = "https://graph.facebook.com/v21.0"
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")

# Initialize MongoDB handler
mongo_handler = MongoDBHandler()

class WhatsAppWebhook(BaseModel):
    object: str
    entry: list



@router.get("/webhook")
async def verify_webhook(request: Request):
    verify_token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if verify_token == os.getenv("WEBHOOK_VERIFY_TOKEN"):
        return PlainTextResponse(content=challenge)
    else:
        raise HTTPException(status_code=403, detail="Invalid verify token")


@router.post("/webhook")
async def webhook(request: Request, background_tasks: BackgroundTasks):
    print("📥 Incoming WhatsApp Payload")
    print(await request.body()) 
    data = await request.json()
    webhook_data = WhatsAppWebhook(**data)
    
    if webhook_data.object != "whatsapp_business_account":
        return {"status": "ignored"}

    for entry in webhook_data.entry:
        for change in entry.get("changes", []):
            if change.get("field") != "messages":
                continue
                
            for message in change.get("value", {}).get("messages", []):
                wa_id = message.get("from")
                message_type = message.get("type")
                
                # Check if user exists
                user = mongo_handler.get_user(wa_id)
                
                if not user:
                    mongo_handler.create_user(wa_id, None)
                    mongo_handler.update_user_status(wa_id, "awaiting_name")
                    send_message(wa_id, "Hi! What's your name?")
                    return {"status": "name_requested"}

                if message_type == "text" and user and user.get("status") == "awaiting_name":
                    name = message.get("text", {}).get("body", "").strip()
                    mongo_handler.update_user_name(wa_id, name)
                    mongo_handler.update_user_status(wa_id, "awaiting_product")
                    send_message(wa_id, f"Nice to meet you, *{name}*! Let's continue.")
                    send_message(wa_id, "Which product is this insight about?")
                    return {"status": "name_saved_and_asking_product"}

                if message_type == "text":
                    text = message.get("text", {}).get("body", "").strip().lower()
                    if text == "change my name":
                        mongo_handler.update_user_status(wa_id, "awaiting_name")
                        send_message(wa_id, "Sure! What name should I use now?")
                        return {"status": "name_change_requested"}

                
                if message_type == "text":
                    text = message.get("text", {}).get("body", "").lower()
                    if text == "change my name":
                        send_message(wa_id, "Sure! What name should I use now?")
                        mongo_handler.update_user_status(wa_id, "awaiting_name")
                        return {"status": "name_change_requested"}
                    elif user.get("status") == "awaiting_name":
                        mongo_handler.update_user_name(wa_id, text)
                        mongo_handler.update_user_status(wa_id, "awaiting_form")  # update status
                        send_flow(wa_id, text)
                        return {"status": "name_updated_and_flow_sent"}


                if message_type == "text":
                    text = message.get("text", {}).get("body", "").strip().lower()

                    if user.get("status") == "idle" or text == "hi":
                        mongo_handler.update_user_status(wa_id, "awaiting_product")
                        send_message(wa_id, "Which product is this insight about?")
                        return {"status": "asked_for_product"}

                    elif user.get("status") == "awaiting_product":
                        best_match, confidence = qdrant.get_product_match(text)

                        try:
                            confidence_pct = int(confidence * 100)
                        except Exception as e:
                            logging.error(f"Confidence score conversion failed: {e}")
                            confidence_pct = 0


                        if best_match:
                            mongo_handler.store_temp_metadata(wa_id, {
                                "raw_product": text,
                                "suggested_product": best_match
                            })
                            mongo_handler.update_user_status(wa_id, "confirming_product")

                            if confidence >= 0.75:
                                # send_message(wa_id, f"Did you mean *{best_match}*? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f"Did you mean *{best_match}*?  Reply Yes or No.")
                            elif confidence >= 0.35:
                                # send_message(wa_id, f"Hmm... did you mean *{best_match}*? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f" Did you mean *{best_match}*?  Reply Yes or No.")
                            else:
                                # send_message(wa_id, f"I'm not confident, but did you mean *{best_match}*? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f"I'm not confident, but did you mean *{best_match}*? Reply Yes or No.")
                        else:
                            send_message(wa_id, "Sorry, I couldn't recognize the product. Please try again.")

                        return {"status": "product_received"}
                    
                    elif user.get("status") == "confirming_product":
                        if text == "yes":
                            metadata = mongo_handler.get_temp_metadata(wa_id)
                            confirmed_product = metadata.get("suggested_product")
                            mongo_handler.store_temp_metadata(wa_id, {"product": confirmed_product})
                            mongo_handler.update_user_status(wa_id, "awaiting_region")
                            send_message(wa_id, "Great! Now which region is this about?")
                        else:
                            mongo_handler.update_user_status(wa_id, "awaiting_product")
                            send_message(wa_id, "Okay, please re-enter the product name.")
                        return {"status": "product_confirmed"}


                    elif user.get("status") == "awaiting_region":
                        best_match, confidence = qdrant.get_region_match(text)
                        confidence_pct = int(confidence * 100)

                        if best_match:
                            mongo_handler.store_temp_metadata(wa_id, {
                                "raw_region": text,
                                "suggested_region": best_match
                            })
                            mongo_handler.update_user_status(wa_id, "confirming_region")

                            if confidence >= 0.75:
                                # send_message(wa_id, f"Did you mean *{best_match}* region? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f"Did you mean *{best_match}* region? Reply Yes or No.")
                            elif confidence >= 0.35:
                                # send_message(wa_id, f"Hmm... did you mean *{best_match}* region? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f"Hmm... did you mean *{best_match}* region? Reply Yes or No.")
                            else:
                                # send_message(wa_id, f"I'm not confident, but did you mean *{best_match}* region? ({confidence_pct}% match) Reply Yes or No.")
                                send_message(wa_id, f"I'm not confident, but did you mean *{best_match}* region? Reply Yes or No.")
                        else:
                            send_message(wa_id, "Sorry, I couldn't recognize the region. Please try again.")

                        return {"status": "region_received"}




                    elif user.get("status") == "confirming_region":
                        if text == "yes":
                            metadata = mongo_handler.get_temp_metadata(wa_id)
                            confirmed_region = metadata.get("suggested_region")
                            mongo_handler.store_temp_metadata(wa_id, {"region": confirmed_region})
                            mongo_handler.update_user_status(wa_id, "awaiting_audio")
                            send_message(wa_id, "Awesome! Please send the audio insight now.")
                        else:
                            mongo_handler.update_user_status(wa_id, "awaiting_region")
                            send_message(wa_id, "Okay, please re-enter the region.")
                        return {"status": "region_confirmed"}



                # elif message_type == "audio" and user.get("status") == "awaiting_audio":
                print(f"🔍 Incoming message: type={message_type}, wa_id={wa_id}, CURRENT status = {user.get('status')}")
                user = mongo_handler.get_user(wa_id)  # Refresh latest status from MongoDB
                if message_type == "audio" and user.get("status") == "awaiting_audio":
                    media_id = message.get("audio", {}).get("id")
                    print(f"Step 3: media_id received = {media_id}")
                    audio_path = download_audio(media_id)
                    print(f"Step 3: download_audio returned path = {audio_path}")  # uploads audio and returns GCS URI

                    # Fetch metadata
                    temp_metadata = mongo_handler.get_temp_metadata(wa_id)
                    user_name = user.get("name", "Unknown")
                    confirmed_product = temp_metadata.get("product")
                    confirmed_region = temp_metadata.get("region")
                    timestamp = datetime.utcnow().isoformat()
                    formatted_ts = timestamp.replace(":", "-").replace(".", "-")
                    base_filename = f"audio_{wa_id}_{formatted_ts}"
                    if not confirmed_product or not confirmed_region:
                        send_message(wa_id, "❗ I couldn’t find product or region info. Please re-enter the product name.")
                        mongo_handler.update_user_status(wa_id, "awaiting_product")
                        return {"status": "missing_metadata"}

                    # Final metadata
                    full_metadata = {
                        "mr_name": user_name,
                        "wa_id": wa_id,
                        "product": confirmed_product,
                        "region": confirmed_region,
                        "timestamp": timestamp
                    }

                    # ✅ Do NOT re-upload audio, just assign GCS URI
                    audio_gcs_url = audio_path

                    # ✅ Upload metadata
                    metadata_gcs_url = upload_to_gcs(json.dumps(full_metadata), f"metadata/{base_filename}.json", wa_id)

                    # ✅ Save to DB
                    mongo_handler.store_insight(wa_id, {
                        "product": confirmed_product,
                        "location": confirmed_region,
                        "audio_url": audio_gcs_url,
                        "timestamp": timestamp
                    })

                    send_message(wa_id, "✅ Audio saved! Want to upload another insight? Reply 'Yes' or 'No'.")
                    mongo_handler.update_user_status(wa_id, "awaiting_another")
                    return {"status": "audio_uploaded"}


                elif message_type == "text" and user.get("status") == "awaiting_another":
                    text = message.get("text", {}).get("body", "").lower()
                    print("✅ Step 1: User replied in awaiting_another block:", text)

                    if text == "yes":
                        # Reuse last confirmed metadata
                        previous_metadata = mongo_handler.get_temp_metadata(wa_id)
                        print("🔁 Previous metadata for reuse:", previous_metadata)

                        # product = previous_metadata.get("product")
                        # region = previous_metadata.get("region")
                        product = previous_metadata.get("product") or previous_metadata.get("suggested_product")
                        region = previous_metadata.get("region") or previous_metadata.get("suggested_region")


                        if product and region:
                            # merge with existing to avoid dropping other keys
                            merged_metadata = {**previous_metadata, "product": product, "region": region}
                            mongo_handler.store_temp_metadata(wa_id, merged_metadata)

                            mongo_handler.update_user_status(wa_id, "awaiting_audio")
                            send_message(wa_id, f"Great! Please upload your next audio insight for *{product}* in *{region}*.")
                            return {"status": "ready_for_next_audio"}
                        else:
                            mongo_handler.update_user_status(wa_id, "awaiting_product")
                            send_message(wa_id, "Looks like I lost the context. What product is your next insight about?")
                            return {"status": "ask_product_again"}

                    elif text == "change product":
                        mongo_handler.update_user_status(wa_id, "awaiting_product")
                        send_message(wa_id, "Okay! What is the new product name?")
                        return {"status": "changing_product"}

                    elif text == "change region":
                        mongo_handler.update_user_status(wa_id, "awaiting_region")
                        send_message(wa_id, "Sure! What is the new region?")
                        return {"status": "changing_region"}

                    elif text == "no":
                        send_message(wa_id, "Thank you! See you next time.")
                        mongo_handler.update_user_status(wa_id, "idle")
                        return {"status": "session_ended"}


    return {"status": "processed"}




def send_message(to: str, text: str):
    print("🔍 Sending message to:", to)
    print("📞 PHONE_NUMBER_ID:", PHONE_NUMBER_ID)
    print("🔐 WHATSAPP_ACCESS_TOKEN exists:", bool(WHATSAPP_ACCESS_TOKEN))

    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text}
    }

    print("📦 Payload:", json.dumps(payload, indent=2))  # Debug

    response = requests.post(
        f"{WHATSAPP_API_URL}/{PHONE_NUMBER_ID}/messages",
        headers=headers,
        json=payload
    )
    print("📨 WhatsApp response:", response.status_code, response.text)
    response.raise_for_status()



def send_flow(to: str, greeting_name: str = ""):
    """
    Push the WhatsApp Flow to the user.
    `greeting_name` is optional – if you leave it blank the body text will
    just read “Please complete the form below”.
    """
    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "flow",
            "body": {
                # ⚠️  ≤ 160 chars, otherwise message is refused
                "text": f"Hi {greeting_name}, please fill out this short form."
                        if greeting_name else
                        "Please fill out this short form."
            },
            "action": {
                "name": "flow",
                "parameters": {
                    "flow_id": os.getenv("FLOW_ID"),   # set in .env
                    # You can omit flow_token the very first time;
                    # Meta will include it in the user's reply
                    "mode": "draft"                     # or "draft" while testing
                }
            }
        }
    }

    resp = requests.post(
        f"{WHATSAPP_API_URL}/{PHONE_NUMBER_ID}/messages",
        headers=headers,
        json=payload,
        timeout=10
    )
    print("📦 Flow Payload:", json.dumps(payload, indent=2))
    print("📨 Flow push response:", resp.status_code, resp.text)

    resp.raise_for_status()



def download_audio(media_id: str, folder: str = "whatsapp-audios") -> str:
    headers = {"Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}"}

    # Get the media download URL from WhatsApp API
    response = requests.get(f"{WHATSAPP_API_URL}/{media_id}", headers=headers)
    response.raise_for_status()
    media_url = response.json().get("url")

    # Download audio file to memory
    media_response = requests.get(media_url, headers=headers)
    audio_bytes = BytesIO(media_response.content)

    # Upload to Google Cloud Storage
    gcs_path = f"{folder}/{media_id}.ogg"
    storage_client = storage.Client()
    bucket = storage_client.bucket(GCS_BUCKET_NAME)
    blob = bucket.blob(gcs_path)
    blob.upload_from_file(audio_bytes, content_type="audio/ogg")

    # Return the GCS URI path
    return f"gs://{GCS_BUCKET_NAME}/{gcs_path}"



