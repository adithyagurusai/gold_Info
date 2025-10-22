import os
import json
import requests

# Load API key from Lambda environment variable (set it in AWS Lambda → Configuration → Environment Variables)
API_KEY = os.environ.get("GOLD_API_KEY")

def get_gold_price(currency="INR"):
    """Fetch live gold price using goldapi.io"""
    url = f"https://www.goldapi.io/api/XAU/{currency}"
    headers = {"x-access-token": API_KEY, "Content-Type": "application/json"}

    try:
        response = requests.get(url, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data.get("price", 0)
    except Exception as e:
        print(f"Error fetching gold price: {e}")
        return None


def build_response(speech_text, should_end_session=False):
    """Helper function to build Alexa-compatible JSON response"""
    return {
        "version": "1.0",
        "response": {
            "outputSpeech": {
                "type": "SSML",
                "ssml": f"<speak>{speech_text}</speak>"
            },
            "shouldEndSession": should_end_session
        }
    }


def lambda_handler(event, context):
    """Main Lambda entry point for Alexa Skill"""
    try:
        request_type = event["request"]["type"]
    except KeyError:
        return build_response("Sorry, I had trouble understanding your request.", True)

    # 1️⃣ Launch Request → When user says "Alexa, open Asha"
    if request_type == "LaunchRequest":
        return build_response(
            "Welcome to Asha! You can ask me the gold price in rupees, dollars, or any currency you like."
        )

    # 2️⃣ Intent Request → Handle different user intents
    elif request_type == "IntentRequest":
        intent_name = event["request"]["intent"]["name"]

        # GetGoldPriceIntent — fetches price
        if intent_name == "GetGoldPriceIntent":
            slots = event["request"]["intent"].get("slots", {})
            currency = slots.get("currency", {}).get("value", "INR").upper()

            price = get_gold_price(currency)
            if price:
                speech = f"The current gold price is {price} {currency} per ounce."
            else:
                speech = "Sorry, I couldn't fetch the gold price right now. Please try again later."

            return build_response(speech)

        # HelloWorldIntent (optional)
        elif intent_name == "HelloWorldIntent":
            return build_response("Hey there! Asha here — how can I assist you today?")

        # AMAZON.FallbackIntent — handles unrecognized phrases
        elif intent_name == "AMAZON.FallbackIntent":
            return build_response(
                "Sorry, I didn’t catch that. You can ask me things like, 'What’s the gold price in INR?'"
            )

        # AMAZON.CancelIntent or AMAZON.StopIntent
        elif intent_name in ["AMAZON.CancelIntent", "AMAZON.StopIntent"]:
            return build_response("Goodbye!", True)

    # 3️⃣ SessionEndedRequest — end gracefully
    elif request_type == "SessionEndedRequest":
        return build_response("Goodbye!", True)

    # Default fallback
    return build_response("Sorry, something went wrong.", True)
