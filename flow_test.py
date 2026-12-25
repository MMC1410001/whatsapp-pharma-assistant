# import os
# import json
# import requests
# from dotenv import load_dotenv

# load_dotenv()

# WHATSAPP_API_URL = "https://graph.facebook.com/v21.0"
# PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
# WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")

# def send_test_flow(wa_id: str, greeting_name: str = ""):
#     flow_id = os.getenv("FLOW_ID")
#     flow_token = os.getenv("FLOW_TOKEN")
#     block_id = os.getenv("FLOW_BLOCK_ID", "RECOMMEND")

#     headers = {
#         "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}",
#         "Content-Type": "application/json"
#     }

#     payload = {
#         "messaging_product": "whatsapp",
#         "to": wa_id,
#         "type": "interactive",
#         "interactive": {
#             "type": "flow",
#             "header": { "type": "text", "text": "Test Flow Launch" },
#             "body": {
#                 "text": f"Hi {greeting_name}, tap to fill the form." if greeting_name else "Tap to start the form."
#             },
#             "footer": { "text": "Test Pharma Flow" },
#             "action": {
#                 "name": "flow",
#                 "parameters": {
#                     "flow_id": flow_id,
#                     "flow_token": flow_token,
#                     "flow_cta": "Fill form",
#                     "flow_message_version": "3",
#                     "flow_action": "data_exchange"
#                 }
#             }
#         }
#     }

#     print("📦 Sending Flow Payload:")
#     print(json.dumps(payload, indent=2))

#     url = f"{WHATSAPP_API_URL}/{PHONE_NUMBER_ID}/messages"
#     response = requests.post(url, headers=headers, json=payload)

#     print("📨 Response:")
#     print(response.status_code, response.text)

# if __name__ == "__main__":
#     send_test_flow("919967636175", "TestUser")


# import os
# import json
# import requests
# from dotenv import load_dotenv

# # Load environment variables from .env
# load_dotenv()

# WABA_ID = os.getenv("WABA_ID")
# WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")

# def list_whatsapp_templates():
#     if not WABA_ID or not WHATSAPP_ACCESS_TOKEN:
#         print("❌ Please check .env file — WABA_ID or WHATSAPP_ACCESS_TOKEN is missing.")
#         return

#     url = f"https://graph.facebook.com/v19.0/{WABA_ID}/message_templates"
#     headers = {
#         "Authorization": f"Bearer {WHATSAPP_ACCESS_TOKEN}"
#     }
#     params = {
#         "fields": "name,status,language,category,components"
#     }

#     print("📡 Fetching WhatsApp templates...")
#     res = requests.get(url, headers=headers, params=params)

#     if res.status_code != 200:
#         print("❌ Failed to fetch templates:", res.text)
#         return

#     data = res.json()
#     templates = data.get("data", [])
#     print(f"\n✅ Found {len(templates)} templates.\n")

#     for tmpl in templates:
#         print(f"📄 Template: {tmpl['name']}")
#         print(f"   Status:   {tmpl['status']}")
#         print(f"   Language: {tmpl['language']}")
#         print(f"   Category: {tmpl['category']}")
#         for comp in tmpl.get("components", []):
#             print(f"   🔸 Component Type: {comp['type']}")
#             if comp["type"] == "button":
#                 for btn in comp.get("buttons", []):
#                     print(f"     ⚙️ Button Type: {btn.get('type')}")
#                     if btn.get("type") == "flow":
#                         print(f"     ✅ Flow Button Found → Flow ID: {btn.get('flow_id')}")
#                     else:
#                         print(f"     ⚠️ Not a flow button → Raw: {json.dumps(btn, indent=2)}")
#         print("-" * 60)

# if __name__ == "__main__":
#     list_whatsapp_templates()

