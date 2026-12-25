
from time import time
from dotenv import load_dotenv
from fastapi import APIRouter, Request, HTTPException,BackgroundTasks
from fastapi.responses import PlainTextResponse  
from pydantic import BaseModel
import requests
import json
import os
from mongodb_handler import MongoDBHandler
from gcs import upload_to_gcs
from datetime import datetime
from fastapi import BackgroundTasks
import logging
import os
from google.cloud import storage
from io import BytesIO
from gcs import upload_metadata_json
from stt import transcribe_audio, generate_summary
from datetime import timedelta
from io import BytesIO
# import google.generativeai as genai
# import tempfile


def clean_flow_value(value: str) -> str:
    parts = value.split("_", 1)
    cleaned = parts[1] if len(parts) == 2 else value
    return cleaned.replace("_", " ").strip()


router = APIRouter()
load_dotenv()


os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "accounts_key1.json"

# Define your actual GCS bucket name
GCS_BUCKET_NAME = "pharmagpt-transcripts"

logging.basicConfig(
    level=logging.INFO,  
    format="%(asctime)s - %(levelname)s - %(message)s"
)
summary_cache = {}
last_audio_id_cache = {}

def cleanup_summary_cache():
    now = datetime.utcnow()
    expired_keys = [
        k for k, v in summary_cache.items()
        if (now - v.get("timestamp", now)) > timedelta(minutes=10)
    ]
    for k in expired_keys:
        del summary_cache[k]
        logging.info(f"🧹 Removed expired summary cache for user {k}")

# Environment variables
# genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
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
    logging.info("📥 Incoming WhatsApp Payload")
    body_bytes = await request.body()
    cleanup_summary_cache()
    data = await request.json()
    logging.debug("📨 Raw Request Body: %s", body_bytes.decode("utf-8"))
    data = json.loads(body_bytes)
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
                    send_message(wa_id, "👋 Hi there! I’m Acmeai and I’m here to help you submit your field insight.")
                    send_message(wa_id, "Hi! What's your name?")
                    return {"status": "name_requested"}



                if message_type == "text" and user and user.get("status") == "awaiting_name":
                    temp_name = message.get("text", {}).get("body", "").strip()
                    mongo_handler.update_user_temp_data(wa_id, {"temp_name": temp_name})
                    mongo_handler.update_user_status(wa_id, "confirming_name")
                    send_message(wa_id, f"Just to confirm, is your name *{temp_name}*?\nReply *Yes* to confirm or *No* to enter again.")
                    return {"status": "name_confirmation_requested"}


                # STEP 2: Handle yes/no when confirming name
                if message_type == "text" and user and user.get("status") == "confirming_name":
                    text = message.get("text", {}).get("body", "").strip().lower()

                    if text == "yes":
                        temp_data = mongo_handler.get_user_temp_data(wa_id)
                        final_name = temp_data.get("temp_name", "").strip()

                        if final_name:
                            mongo_handler.update_user_name(wa_id, final_name)
                            mongo_handler.update_user_status(wa_id, "awaiting_form")
                            send_message(wa_id, f"Nice to meet you, *{final_name}*! Let's get started.")
                            send_flow(wa_id, final_name)
                            return {"status": "name_confirmed_and_flow_sent"}
                        else:
                            send_message(wa_id, "Oops, I lost the name. Please type it again.")
                            mongo_handler.update_user_status(wa_id, "awaiting_name")
                            return {"status": "name_missing_retry"}

                    elif text == "no":
                        mongo_handler.update_user_status(wa_id, "awaiting_name")
                        send_message(wa_id, "No worries! Please type your correct name.")
                        return {"status": "name_retry_requested"}

                    else:
                        send_message(wa_id, "❓ Please reply *Yes* to confirm your name or *No* to retype it.")
                        return {"status": "name_confirmation_invalid_reply"}


                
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

                    greetings = [
                        "hi", "hello", "hey", "yo", "hola",  # global
                        "hii", "hiii", "hiiii", "hiiiiii", "hiiiiiii",  # spelling variations
                        "namaste", "namaskar", "namaskaram",  # Hindi, Marathi, South Indian
                        "vanakkam", "namaskara", "sasriyakal", "salaam",  # Tamil, Kannada, Punjabi, Urdu
                        "gm", "good morning", "good mrng", "gud mrng",  # shorthand morning
                        "gn", "good night", "gud nite",  # night greetings
                        "whatsup", "whats up", "wassup", "sup",  # casual
                        "yo bro", "yo man", "hi bot", "hey bot", "hey there",  # informal
                        "helloo", "helo", "heloo", "hellooo",  # misspellings
                    ]

                    if user.get("status") == "idle" or any(greet in text for greet in greetings):
                        if user.get("name"):
                            # send_message(wa_id, "👋 Hi there! I’m Acmeai Bot and I’m here to help you submit your field insight.")
                            send_flow(wa_id, user.get("name", "there"))  # directly trigger the flow
                            mongo_handler.update_user_status(wa_id, "awaiting_form")
                            return {"status": "flow_sent_after_hi"}
                        else:
                            mongo_handler.update_user_status(wa_id, "awaiting_name")
                            send_message(wa_id, "Hi! What's your full name?")
                            return {"status": "name_requested"}

                if message_type == "interactive" and message.get("interactive", {}).get("type") == "nfm_reply":
                    response_json = message["interactive"]["nfm_reply"].get("response_json", "{}")
                    form_data = json.loads(response_json)
                    logging.debug("📝 Flow Form Data: %s", json.dumps(form_data, indent=2))

                    # ✅ Use exact keys from your flow payload
                    # product = form_data.get("screen_0_Choose_one_0")
                    # region = form_data.get("screen_0_Select_One__1")
                    
                    # product_raw = form_data.get("screen_0_Choose_one_0", "")
                    raw_products = form_data.get("screen_0_Choose_one_0", [])
                    region_raw = form_data.get("screen_0_Select_One__1", "")

                    # Apply cleaning only if value exists
                    # product = clean_flow_value(product_raw) if product_raw else ""
                    products = [clean_flow_value(p) for p in raw_products if p]
                    region = clean_flow_value(region_raw) if region_raw else ""

                    logging.info(f"🧼 Cleaned Product: {products}")
                    logging.info(f"🧼 Cleaned Region: {region}")

                    # if product and region:
                    #     mongo_handler.store_temp_metadata(wa_id, {
                    #         "product": product,
                    #         "region": region
                    #     })
                    if products and region:
                        mongo_handler.store_temp_metadata(wa_id, {
                            "products": products,
                            "region": region
                        })

                        mongo_handler.update_user_status(wa_id, "awaiting_audio")
                        send_message(wa_id, "✅ Got it! Please Share your Insights by uploading an audio file.")
                        return {"status": "form_data_processed"}
                    else:
                        send_message(wa_id, "❗ I couldn’t extract product/region. Please try again.")
                        return {"status": "form_data_missing"}




                # elif message_type == "audio" and user.get("status") == "awaiting_audio":
                logging.info(f"🔍 Incoming message: type={message_type}, wa_id={wa_id}, CURRENT status = {user.get('status')}")
                user = mongo_handler.get_user(wa_id)  # Refresh latest status from MongoDB
                temp_metadata = mongo_handler.get_temp_metadata(wa_id)
                if message_type == "audio" and user.get("status") == "awaiting_audio":
                    media_id = message.get("audio", {}).get("id")
                    # logging.info(f"🎧 media_id received = {media_id}")
                    # audio_path = download_audio(media_id)
                    if last_audio_id_cache.get(wa_id) == media_id:
                        logging.info(f"🔁 Duplicate audio {media_id} ignored for {wa_id}")
                        return {"status": "duplicate_audio_ignored"}

                    last_audio_id_cache[wa_id] = media_id
                    logging.info(f"🎧 media_id received = {media_id}")
                    audio_path = download_audio(media_id)
                    logging.info(f"📁 Audio uploaded path = {audio_path}")  # uploads audio and returns GCS URI

                    # Fetch metadata
                    temp_metadata = mongo_handler.get_temp_metadata(wa_id)
                    user_name = user.get("name", "Unknown")
                    # confirmed_product = temp_metadata.get("product")
                    # confirmed_region = temp_metadata.get("region")
                    confirmed_products = temp_metadata.get("products", [])
                    confirmed_region = temp_metadata.get("region")
                    timestamp = datetime.utcnow().isoformat()
                    formatted_ts = timestamp.replace(":", "-").replace(".", "-")
                    base_filename = f"audio_{wa_id}_{formatted_ts}"
                    if not confirmed_products or not confirmed_region:
                        send_message(wa_id, "❗ I couldn’t find product or region info. Please re-enter the product name.")
                        mongo_handler.update_user_status(wa_id, "awaiting_product")
                        return {"status": "missing_metadata"}

                    # Final metadata
                    full_metadata = {
                        "mr_name": user_name,
                        "wa_id": wa_id,
                        "products": confirmed_products,
                        "region": confirmed_region,
                        "timestamp": timestamp
                    }

                    # ✅ Do NOT re-upload audio, just assign GCS URI
                    audio_gcs_url = audio_path
         # --- Forward same audio to backend API (/upload-audio) for each product -------------------------------------------------
                    AUDIO_UPLOAD_ENDPOINT = os.getenv("NEXT_PUBLIC_AUDIO_UPLOAD")
                    logging.info(f"AUDIO_UPLOAD_ENDPOINT={AUDIO_UPLOAD_ENDPOINT}")

                    # Replace the audio forwarding section with this:

                    # Download audio file first
                    headers = {"Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}"}
                    media_response = requests.get(f"{WHATSAPP_API_URL}/{media_id}", headers=headers)
                    media_response.raise_for_status()
                    media_url = media_response.json().get("url")

                    # Download audio content
                    audio_response = requests.get(media_url, headers=headers)
                    audio_content = audio_response.content

                    # Forward to backend for each product
                    for product in confirmed_products:
                        try:
                            # Create a NEW BytesIO instance for each product
                            audio_buffer = BytesIO(audio_content)
                            
                            files = {
                                "file": ("audio.ogg", audio_buffer, "audio/ogg")
                            }
                            data = {
                                "region": confirmed_region,
                                "product_name": product,
                                "date": datetime.utcnow().strftime("%Y-%m-%d")
                            }

                            headers = {}
                            token = os.getenv("NEXTAUTH_JWT")
                            if token:
                                headers["Authorization"] = f"Bearer {token}"

                            backend_resp = requests.post(
                                AUDIO_UPLOAD_ENDPOINT,
                                files=files,
                                data=data,
                                headers=headers,
                                timeout=30
                            )
                            
                            # Check for 409 conflict specifically
                            if backend_resp.status_code == 409:
                                logging.warning(f"⚠️  Duplicate detected for product={product}, skipping")
                                continue  # Skip to next product instead of failing
                                
                            backend_resp.raise_for_status()

                            logging.info(f"✅ Sent audio to backend for product={product}: {backend_resp.json()}")

                        except requests.exceptions.HTTPError as e:
                            if e.response.status_code == 409:
                                logging.warning(f"⚠️  Duplicate upload for product={product}, skipping")
                                continue  # Skip duplicate
                            else:
                                logging.error(f"❌ Failed to forward audio for product={product}: {e}")
                        except Exception as e:
                            logging.error(f"❌ Failed to forward audio for product={product}: {e}")
                    

                    upload_metadata_json(
                        wa_id=wa_id,
                        products=confirmed_products,
                        region=confirmed_region,
                        timestamp=timestamp,
                        bucket_name=os.getenv("GCS_BUCKET_NAME", "pharmagpt-transcripts"),
                        # transcript=transcript,
                        # summary=summary
                    )

                    
                    # ✅ Save to DB
                    mongo_handler.store_insight(wa_id, {
                        "products": confirmed_products,
                        "location": confirmed_region,
                        "audio_url": audio_gcs_url,
                        "timestamp": timestamp
                    })


                    send_message(
                        wa_id,
                        "✅ Success! Your audio has been saved. Thank You for sharing your insight 🙏\n\n"
                        "Would you like to see a quick *summary* of your insight? Reply *Yes* or *No*."
                    )

                    # Update status so we can handle summary confirmation next
                    mongo_handler.update_user_status(wa_id, "confirming_summary")

                    # 🎙️ Background: Generate summary (don’t send yet, store in cache)
                    try:
                        transcript = transcribe_audio(audio_gcs_url)
                        summary = generate_summary(transcript)

                        summary_cache[wa_id] = {
                            "status": "ready",
                            "summary": summary,
                            "timestamp": datetime.utcnow()
                        }

                    except Exception as e:
                        logging.error(f"❌ STT or Summary generation failed: {e}")
                        summary_cache[wa_id] = {
                            "status": "error",
                            "summary": None,
                            "timestamp": datetime.utcnow()
                        }

                    return {"status": "audio_uploaded"}
                
                # STEP: Handle summary confirmation
                if message_type == "text" and user.get("status") == "confirming_summary":
                    user_text = message.get("text", {}).get("body", "").strip().lower()

                    if user_text == "yes":
                        cache_entry = summary_cache.get(wa_id, {})
                        if cache_entry.get("status") == "ready" and cache_entry.get("summary"):
                            send_message(wa_id, f"📝 Here’s a quick summary of your insight:\n\n{cache_entry['summary']}")
                        elif cache_entry.get("status") == "processing":
                            send_message(wa_id, "⏳ The summary is still being prepared. Please try again in a moment.")
                            return {"status": "summary_still_processing"}
                        else:
                            send_message(wa_id, "⚠️ Sorry, I couldn’t generate the summary this time.")

                        # After showing/skipping summary → ask about more audio
                        send_message(wa_id, "Would you like to upload another audio? Reply *Yes* or *No*.")
                        mongo_handler.update_user_status(wa_id, "awaiting_another")
                        return {"status": "summary_sent_then_ask_another"}

                    elif user_text == "no":
                        # Skip summary, go straight to next audio option
                        send_message(wa_id, "Would you like to upload another audio? Reply *Yes* or *No*.")
                        mongo_handler.update_user_status(wa_id, "awaiting_another")
                        return {"status": "summary_skipped_then_ask_another"}

                    else:
                        send_message(wa_id, "❓ Please reply *Yes* if you want the summary, or *No* to skip.")
                        return {"status": "summary_invalid_response"}

                
                if message_type == "text" and user.get("status") == "confirming_acmevoice":
                    user_text = message.get("text", {}).get("body", "").strip().lower()

                    if user_text == "yes":
                        # ✅ Send Acmevoice link
                        # send_link_message(wa_id, "https://api.example.com/")
                        send_acmevoice_template(wa_id)
                        mongo_handler.update_user_status(wa_id, "idle")
                        return {"status": "acmevoice_link_sent"}

                    elif user_text == "no":
                        # ❌ End politely
                        send_message(wa_id, "✅ Got it! Thank you. Talk to you next time!")
                        mongo_handler.update_user_status(wa_id, "idle")
                        return {"status": "acmevoice_cancelled"}

                    else:
                        send_message(wa_id, "❓ Please reply with 'Yes' to open Acmevoice or 'No' to cancel.")
                        return {"status": "acmevoice_invalid_response"}

                if message_type == "text" and user.get("status") == "confirming_reuse":
                    user_text = message.get("text", {}).get("body", "").strip().lower()

                    if user_text == "same":
                        # ✅ Reuse last product & region from temp metadata
                        temp_metadata = mongo_handler.get_temp_metadata(wa_id)
                        products = temp_metadata.get("products", [])
                        region = temp_metadata.get("region")

                        if products and region:
                            mongo_handler.update_user_status(wa_id, "awaiting_audio")
                            send_message(
                                wa_id,
                                f"Great! Please upload your next audio for *{', '.join(products)}* in *{region}*."
                            )
                            return {"status": "ready_for_next_audio"}
                        else:
                            # If metadata missing → fallback to form
                            send_message(wa_id, "❗ I lost the product/region info, let's fill the form again.")
                            send_flow(wa_id, user.get("name", ""))
                            mongo_handler.update_user_status(wa_id, "awaiting_form")
                            return {"status": "fallback_to_form"}

                    elif user_text == "change":
                        # ✅ Open the form again
                        send_flow(wa_id, user.get("name", ""))
                        mongo_handler.update_user_status(wa_id, "awaiting_form")
                        return {"status": "flow_reopened_for_change"}

                    else:
                        send_message(wa_id, "❓ Please reply 'same' to reuse or 'change' to update product/region.")
                        return {"status": "invalid_reuse_change_reply"}

                # ADD THIS NEW BLOCK: Handle audio messages during confirming_reuse state
                if message_type == "audio" and user.get("status") == "confirming_reuse":
                    send_message(
                        wa_id,
                        "⚠️ Please reply 'same' to reuse previous product/region or 'change' to update them first."
                    )
                    return {"status": "audio_rejected_in_confirming_reuse"}



                if user.get("status") == "awaiting_another":
                    if message_type == "text":
                        user_text = message.get("text", {}).get("body", "").strip().lower()

                        if user_text == "yes":
                            send_message(
                                wa_id,
                                "Would you like to use the *same product & region* as before, or *change* them?\n\nReply with 'same' or 'change'."
                            )
                            mongo_handler.update_user_status(wa_id, "confirming_reuse")
                            return {"status": "reuse_or_change_requested"} # <- Ensure this return is here
                        elif user_text == "no":
                            send_message(
                                wa_id,
                                "✅ Got it! We’ve saved your insights.\n\n"
                                "Would you like to continue with *Acmevoice*, our AI assistant, "
                                "to get answers about medicines, doctors, or field queries?\n\n"
                                "Reply *Yes* to open Acmevoice or *No* to finish."
                            )
                            mongo_handler.update_user_status(wa_id, "confirming_acmevoice")
                            return {"status": "audio_session_ended_offer_acmevoice"} # <- And this one

                        else:
                            send_message(wa_id, "❓ Please reply with 'Yes' to upload another insight or 'No' to finish.")
                            return {"status": "invalid_response"} # <- And this one

                    elif message_type == "audio":
                        send_message(
                            wa_id,
                            "⚠️ Please reply *Yes* or *No* first. If you want to add more audio, reply *Yes* and I’ll open the form again."
                        )
                        return {"status": "audio_rejected_in_awaiting_another"} # <- And this one

                # +++ ADD THIS RETURN STATEMENT BELOW THE ENTIRE 'AWAITING_ANOTHER' BLOCK +++


#   ---------------------------------------------x-----------------------------------------------------------x-------------------------------------------------              
                # return {"status": "processed_awaiting_another"} # This is the new line to add
#   ---------------------------------------------x-----------------------------------------------------------x------------------------------------------------- 

    return {"status": "processed"}


# ------------------------x--------------------------------------------x-------------------------------------------

def send_message(to: str, text: str):
    logging.info(f"🔍 Sending message to: {to}")
    logging.info(f"📞 PHONE_NUMBER_ID: {PHONE_NUMBER_ID}")
    logging.info(f"🔐 WHATSAPP_ACCESS_TOKEN exists: {bool(WHATSAPP_ACCESS_TOKEN)}")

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

    logging.info(f"📦 Payload: {json.dumps(payload, indent=2)}")  # Debug

    response = requests.post(
        f"{WHATSAPP_API_URL}/{PHONE_NUMBER_ID}/messages",
        headers=headers,
        json=payload
    )
    logging.info(f"📨 WhatsApp response: {response.status_code} {response.text}")
    response.raise_for_status()




def send_flow(to: str, greeting_name: str = ""):
    flow_id = os.getenv("FLOW_ID")
    flow_token = os.getenv("FLOW_TOKEN")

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
            "header": {"type": "text", "text": "Let's get started"},
            "body": {
                "text": f"Hi {greeting_name}, Kindly Select Product and Region in the Form"
                        if greeting_name else
                        "Please fill out this short form."
            },
            "footer": {"text": "Acmeai"},
            "action": {
                "name": "flow",
                "parameters": {
                    "flow_id": flow_id,
                    "flow_token": flow_token,
                    "flow_cta": "Fill form",
                    "flow_message_version": "3",
                    "flow_action": "data_exchange"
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

    logging.debug("📦 Flow Payload: %s", json.dumps(payload, indent=2))
    logging.info("📨 Flow push response: %d %s", resp.status_code, resp.text)
    resp.raise_for_status()

# ------------------------x--------------------------------------------x-------------------------------------------

def send_acmevoice_template(to: str):
    headers = {
        "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": to,
        "type": "template",
        "template": {
            "name": "voice_assist",   # 👈 your approved template name
            "language": {"code": "en"},
            "components": [
                {
                    "type": "header",
                    "parameters": [
                        {
                            "type": "image",
                            "image": {
                                "link": "https://storage.googleapis.com/pharmagpt-transcripts/Acmeai%20Ai-cropped.png"
                            }
                        }
                    ]
                }
            ]
        }
    }

    resp = requests.post(
        f"{WHATSAPP_API_URL}/{PHONE_NUMBER_ID}/messages",
        headers=headers,
        json=payload,
        timeout=10
    )

    logging.info("📨 Acmevoice Template response: %d %s", resp.status_code, resp.text)
    resp.raise_for_status()


# ------------------------x--------------------------------------------x-------------------------------------------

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
    logging.info(f"✅ Uploaded audio to GCS path: {gcs_path}")
    
    # Return the GCS URI path
    return f"gs://{GCS_BUCKET_NAME}/{gcs_path}"

# --------------------------------------x----------------------------------x--------------------------------------------------------


def generate_signed_url(bucket_name: str, blob_name: str, expiration: int = 300) -> str:
    """
    Generate a signed URL for a GCS object.
    Args:
        bucket_name (str): Name of the GCS bucket.
        blob_name (str): Object path inside the bucket.
        expiration (int): Time in seconds the URL will remain valid.
    Returns:
        str: Signed URL string.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    # Generate signed URL with proper method and expiration
    url = blob.generate_signed_url(
        version="v4",
        expiration=expiration,
        method="GET"
    )
    return url