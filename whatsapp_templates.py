# import os
# import requests
# import json

# WHATSAPP_API_URL = "https://graph.facebook.com/v19.0"
# WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
# WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# WHATSAPP_FLOW_NAME = os.getenv("Pharma")  # default to "Pharma"
# WHATSAPP_FLOW_ID = os.getenv("W715867638024887")  # optional

# HEADERS = {
#     "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
#     "Content-Type": "application/json"
# }


# def send_flow(wa_id: str):
#     """Send Meta WhatsApp Flow: uses flow_id if given, otherwise falls back to published name"""
#     flow_payload = {
#         "messaging_product": "whatsapp",
#         "to": wa_id,
#         "type": "interactive",
#         "interactive": {
#             "type": "flow",
#             "body": {
#                 "text": "Let's begin. Please select product and region."
#             },
#             "flow": {
#                 "language": {"code": "en_US"}
#             }
#         }
#     }

#     if WHATSAPP_FLOW_ID:
#         flow_payload["interactive"]["flow"]["flow_id"] = WHATSAPP_FLOW_ID
#     else:
#         flow_payload["interactive"]["flow"]["name"] = WHATSAPP_FLOW_NAME

#     url = f"{WHATSAPP_API_URL}/{WHATSAPP_PHONE_NUMBER_ID}/messages"

#     print("📤 Payload sent:", json.dumps(flow_payload, indent=2))
#     print(f"🌐 Sending to: {url}")

#     response = requests.post(url, headers=HEADERS, json=flow_payload)

#     print(f"📥 Meta Response: {response.status_code} - {response.text}")
#     return response

# ----------------------------x---------------------------------x----------------------------
# import os, requests, json

# WHATSAPP_API_URL = "https://graph.facebook.com/v19.0"
# WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
# WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# WHATSAPP_FLOW_NAME = ("Pharma")
# WHATSAPP_FLOW_ID = os.getenv("WHATSAPP_FLOW_ID")  # optional

# HEADERS = {
#   "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
#   "Content-Type": "application/json"
# }

# def send_flow(to: str, greeting_name: str = ""):
#     flow_id = os.getenv("FLOW_ID")
#     flow_token = os.getenv("FLOW_TOKEN")
#     block_id = os.getenv("FLOW_BLOCK_ID", "start")

#     headers = {
#         "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
#         "Content-Type": "application/json"
#     }

#     payload = {
#         "messaging_product": "whatsapp",
#         "to": to,
#         "type": "interactive",
#         "interactive": {
#             "type": "flow",
#             "header": {"type": "text", "text": "Let's get started"},
#             "body": {
#                 "text": f"Hi {greeting_name}, please fill out this short form."
#                         if greeting_name else
#                         "Please fill out this short form."
#             },
#             "footer": {"text": "PharmaAI"},
#             "action": {
#                 "name": "flow",
#                 "parameters": {
#                     "flow_id": flow_id,
#                     "flow_token": flow_token,
#                     "block_id": block_id,
#                     "flow_cta": "Start"
#                 }
#             }
#         }
#     }

#     resp = requests.post(
#         f"{WHATSAPP_API_URL}/{WHATSAPP_PHONE_NUMBER_ID}/messages",
#         headers=headers,
#         json=payload,
#         timeout=10
#     )

#     print("📦 Flow Payload:", json.dumps(payload, indent=2))
#     print("📨 Flow push response:", resp.status_code, resp.text)
#     resp.raise_for_status()
















# import os
# import requests
# from dotenv import load_dotenv

# load_dotenv()

# ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
# BASE_URL = os.getenv("BASE_URL", "https://graph.facebook.com/v21.0")

# # Replace with your actual test number in E.164 format
# TO_PHONE_NUMBER = "+91 90000 00000"

# url = f"{BASE_URL}/{PHONE_NUMBER_ID}/messages"

# headers = {
#     "Authorization": f"Bearer {ACCESS_TOKEN}",
#     "Content-Type": "application/json"
# }

# payload = {
#     "messaging_product": "whatsapp",
#     "to": TO_PHONE_NUMBER,
#     "type": "template",
#     "template": {
#         "name": "voice_assist",
#         "language": {"code": "en"},
#         "components": [
#             {
#                 "type": "header",
#                 "parameters": [
#                     {
#                         "type": "image",
#                         "image": {
#                             "link": "https://upload.wikimedia.org/wikipedia/commons/6/65/Acmeai_Logo.png"
#                         }
#                     }
#                 ]
#             },
#             # Include body/text parameters if your template uses them
#         ]
#     }
# }

# response = requests.post(url, headers=headers, json=payload)

# print("Status Code:", response.status_code)
# print("Response:", response.json())











# import os
# import requests
# from dotenv import load_dotenv

# load_dotenv()

# ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID") or "785189784668868"
# TO_PHONE_NUMBER = "919967636175"  # replace with your test number

# url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"

# headers = {
#     "Authorization": f"Bearer {ACCESS_TOKEN}",
#     "Content-Type": "application/json"
# }

# payload = {
#     "messaging_product": "whatsapp",
#     "to": TO_PHONE_NUMBER,
#     "type": "template",
#     "template": {
#         "name": "voice_assist",        # ✅ matches screenshot
#         "language": {"code": "en"},    # ✅ "English", not en_US
#         "components": [
#             {
#                 "type": "header",
#                 "parameters": [
#                     {
#                         "type": "image",
#                         "image": {
#                             "link": "https://upload.wikimedia.org/wikipedia/commons/6/65/Acmeai_Logo.png"
#                         }
#                     }
#                 ]
#             }
#         ]
#     }
# }

# response = requests.post(url, headers=headers, json=payload, timeout=10)

# print("Status Code:", response.status_code)
# print("Response:", response.json())

# import os
# import requests
# from dotenv import load_dotenv

# # Load env
# load_dotenv()

# ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
# PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
# API_URL = f"https://graph.facebook.com/v23.0/{PHONE_NUMBER_ID}/messages"

# def send_full_template(to_number: str):
#     headers = {
#         "Authorization": f"Bearer {ACCESS_TOKEN}",
#         "Content-Type": "application/json"
#     }

#     payload = {
#         "messaging_product": "whatsapp",
#         "recipient_type": "individual",
#         "to": to_number,
#         "type": "template",
#         "template": {
#             "name": "voice_assist",   # 👈 exact template name
#             "language": {"code": "en"},  # or en_US / en_GB
#             "components": [
#                 {
#                     "type": "header",
#                     "parameters": [
#                         {
#                             "type": "image",
#                             "image": {
#                                 "link": "https://api.example.com/wp-content/uploads/2018/07/Pharmaceutical-industry-odisha.jpg"
#                                 # "link": "https://photos.app.goo.gl/2MgzYrMSF8QPb6ki7"  # 👈 your image link
#                             }
#                         }
#                     ]
#                 }
#                 # 🚨 Removed button parameters since your template has URL buttons
#             ]
#         }
#     }

#     resp = requests.post(API_URL, headers=headers, json=payload)
#     print("📤 Template Response:", resp.status_code, resp.text)
#     return resp.json()


# if __name__ == "__main__":
#     send_full_template("919321827828")




# -----------------------------------------------x------------------------------------------------x------------------------------------


# from mongodb_handler import MongoDBHandler

# mongo = MongoDBHandler()

# # Query in temp_metadata instead of users
# mumbai_users = list(mongo.temp_metadata.find({"metadata.region": "Mumbai"}))

# print(f"Found {len(mumbai_users)} users in Mumbai:")
# for doc in mumbai_users:
#     wa_id = doc.get("wa_id")
#     region = doc.get("metadata", {}).get("region")
#     print(f"WA_ID: {wa_id}, Region: {region}")

# -----------------------------------------------x------------------------------------------------x------------------------------------


# from mongodb_handler import MongoDBHandler

# mongo = MongoDBHandler()

# # Define target products
# target_products = ["Acmevita", "Acmezyme", "Acmezith", "Ospaan D"]

# # Query temp_metadata where any product matches
# product_users = list(
#     mongo.temp_metadata.find({"metadata.products": {"$in": target_products}})
# )

# print(f"Found {len(product_users)} users with target products:")
# for doc in product_users:
#     wa_id = doc.get("wa_id")
#     products = doc.get("metadata", {}).get("products", [])
#     print(f"WA_ID: {wa_id}, Products: {products}")

# mongo.temp_metadata.find({
#     "metadata.region": "Mumbai",
#     "metadata.products": {"$in": target_products}
# })

# from mongodb_handler import MongoDBHandler

# mongo = MongoDBHandler()

# # Individual medicines of interest
# medicines = ["Acmevita", "Acmezyme", "Acmezith", "Ospaan D"]

# for med in medicines:
#     users = list(mongo.temp_metadata.find({"metadata.products": med}))
#     print(f"\n🔹 Users for {med} ({len(users)} found):")
#     for doc in users:
#         wa_id = doc.get("wa_id")
#         products = doc.get("metadata", {}).get("products", [])
#         print(f"   WA_ID: {wa_id}, Products: {products}")

# from mongodb_handler import MongoDBHandler

# mongo = MongoDBHandler()

# # Include both spellings just in case
# ospaan_variants = ["Acmezith"]

# ospaan_users = list(
#     mongo.temp_metadata.find({"metadata.products": {"$in": ospaan_variants}})
# )

# wa_ids = [doc["wa_id"] for doc in ospaan_users]

# print(f"Found {len(wa_ids)} users for Acmezyme-AP:")
# for wa_id in wa_ids:
#     print(wa_id)


# from mongodb_handler import MongoDBHandler

# mongo = MongoDBHandler()

# # Target filters
# target_region = "Delhi"
# target_product = "Acmecal D"

# # Query temp_metadata with both conditions
# results = list(
#     mongo.temp_metadata.find({
#         "metadata.region": target_region,
#         "metadata.products": target_product
#     })
# )

# wa_ids = [doc["wa_id"] for doc in results]

# print(f"Found {len(wa_ids)} users in {target_region} with {target_product}:")
# for wa_id in wa_ids:
#     print(wa_id)



import jwt
import datetime

secret = "REDACTED"  # your NEXTAUTH_SECRET

payload = {
    "email": "user@example.com",  # or whichever email you want linked to uploads
    "exp": datetime.datetime.utcnow() + datetime.timedelta(days=50000)  # token valid 1 day
}

token = jwt.encode(payload, secret, algorithm="HS256")
print(token)
