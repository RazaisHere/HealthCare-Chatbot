import os
import re
import logging
import csv
import datetime

import base64
from flask import Flask, request, jsonify
from bs4 import BeautifulSoup
import openai
import requests
import base64
from flask_cors import CORS, cross_origin
'''
Auth: Musawir
'''
from config.database import DB_Config
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect
from flask_bcrypt import Bcrypt
from flask_cors import CORS 
import jwt
import datetime

from Helpers.ChatHistory.ChatHistoryChain import ChatHistoryChain
from config.ExternalConfiguration import ExternalConfiguration

from Helpers.OpenAIDocSearch.Approaches.ChatReadRetrieveReadApproach import (
    ChatReadRetrieveReadApproach,
)
# Importing the external configuration
config = ExternalConfiguration()


# Setting the OpenAI API key from the configuration
os.environ["AZURE_OPENAI_API_INSTANCE_NAME"] = config.CHATGPT_DEPLOYMENT
os.environ["AZURE_OPENAI_API_DEPLOYMENT_NAME"] = config.CHATGPT_DEPLOYMENT
os.environ["AZURE_OPENAI_API_VERSION"] = config.OPENAI_VERSION

KB_FIELDS_CONTENT = os.environ.get("KB_FIELDS_CONTENT") or "content"
KB_FIELDS_SOURCEPAGE = os.environ.get("KB_FIELDS_SOURCEPAGE") or "sourcepage"

# Creating a Flask application instance
app = Flask(__name__)
bcrypt = Bcrypt(app) # Auth: Musawir
cors = CORS(app)

# Auth: Musawir
app.config.from_object(DB_Config)  # Load DB configuration
db = SQLAlchemy(app)
# Initialize SQLAlchemy with the app
#db.init_app(app)

app.secret_key = os.urandom(24)  # Secret key for signing session data

bcrypt.init_app(app)  # Initialize Bcrypt for password hashing

app.config['CORS_HEADERS'] = 'Content-Type'
 
chat_approach = ChatReadRetrieveReadApproach(
        config.CHATGPT_DEPLOYMENT,
        config.CHATGPT_DEPLOYMENT,
        KB_FIELDS_CONTENT,
    )

# Function to remove HTML tags from a string using regex
def remove_html_tags(text):
    clean = re.compile("<.*?>")
    return re.sub(clean, "", text)

# Function to remove all HTML tags from a string using BeautifulSoup
def remove_html_all_tags(text):
    return BeautifulSoup(text, "html.parser").get_text()

CHAT_HISTORY_COLLECTION = ChatHistoryChain()

def validate_logs_existence(path_to_file: str) -> bool:
    if os.path.isfile(os.path.abspath(path_to_file)) is True:
        return True
    else:
        return False

# WE ARE IDENTIFYING USERS UNIQUELY BY THEIR COOKIE ID
def maintain_user_chat_logs(cookie_id: str, date_time: datetime, message_from: str, message: str):
    try:
        path_to_file = str(os.path.abspath("user_chat_logs/user-chat-logs-" + date_time.strftime('%Y-%m-%d') + ".csv"))
        formatted_time = date_time.strftime("%Y-%m-%d %H:%M:%S %p")
        if validate_logs_existence(path_to_file) is True:
            with open(path_to_file, 'a', encoding='UTF-8', newline='') as csv_file:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow([formatted_time, cookie_id, message_from, message])
        else:
            with open(path_to_file, 'w+', encoding='UTF-8', newline='') as csv_file:
                csv_writer = csv.writer(csv_file)
                csv_writer.writerow(["Date Time", "User Id", "User/AI", "Message"])
                csv_writer.writerow([formatted_time, cookie_id, message_from, message])
    except Exception as e:
        print(str(e))

#SECRET_KEY = os.environ.get('SECRET_KEY', 'your_secret_key')
SECRET_KEY = 'test_key'

def generate_token(user):
    payload = {
        'user_id': user.id,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1),  # Expiration time (1 hour)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm='HS256')

def verify_token(token):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        return payload  # Token is valid, return the payload (user data)
    except jwt.ExpiredSignatureError:
        return None  # Token has expired
    except jwt.InvalidTokenError:
        return None  # Invalid token

# Log the request information before each request
@app.before_request
def log_request_info():
    app.logger.info("Received request: %s %s", request.method, request.path)

conversation_histories = {}
MAX_HISTORY_LENGTH = 5

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        incoming_data = request.json
        # print("Incoming Data Structure:", incoming_data)
        service = incoming_data[0]['service']
        print("Incoming data from service:",service)
        if not incoming_data or not isinstance(incoming_data, list):
            return jsonify({"error": "Invalid data format"}), 400

        event_data = incoming_data[0]
        sender_id = event_data["contact"]["id"]
        if service == "whatsapp":
            user_message = event_data["info"]["message"]["channel_data"]["message"]["text"]["body"]
        else:
            user_message = event_data["info"]["message"]["channel_data"]["message"]["text"]

        print("Sender ID:", sender_id)
        print("User Message:", user_message)

        # Retrieve or initialize the full conversation history for this sender
        user_history = conversation_histories.get(sender_id, [])

        # Create a new message object and append it to the full history
        new_message = type('UserMessage', (object,), {"user_message": user_message, "bot_message": None})()
        user_history.append(new_message)

        # Update the global store with the complete history
        conversation_histories[sender_id] = user_history

        # Only pass the last MAX_HISTORY_LENGTH messages to the chatbot
        recent_history = user_history[-MAX_HISTORY_LENGTH:]

        # Pass the recent history to the chat approach
        response = chat_approach.run(recent_history, overrides={})
        bot_reply = response.get('answer', 'Sorry, I am unable to respond at the moment.')
        print("Bot Reply:", bot_reply)

        # Append the bot reply to the last message in the full conversation history
        user_history[-1].bot_message = bot_reply
        # Send the response back via SendPulse
        if service == "instagram":
            send_message_to_Instagram(sender_id,bot_reply)
        elif service == "messenger":
            send_message_to_messenger(sender_id,bot_reply)
        elif service == "whatsapp":
            send_message_to_Whatsapp(sender_id,bot_reply)

        return jsonify({"status": "success"}), 200

    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        return jsonify({"error": str(e)}), 500
    
def split_message_smartly(text, max_length=512):
    """
    Splits a long text into chunks without breaking sentences or abbreviations like 'Dr.'
    """
    chunks = []
    
    while len(text) > max_length:
        # Find the last proper sentence-ending punctuation before the limit
        match = re.search(r'(?<!\bDr)(?<!\bMr)(?<!\bMs)(?<!\bMrs)(?<!\bProf)\.|\?|!', text[:max_length])  
        
        if match:
            split_index = match.end()  # Get the position after the punctuation
        else:
            split_index = text.rfind('\n', 0, max_length)  # Try splitting at a newline if no punctuation found
            if split_index == -1:  # If no newline, fallback to max length
                split_index = max_length
        
        # Add the chunk and remove it from the text
        chunks.append(text[:split_index].strip())
        text = text[split_index:].strip()  # Remove processed part

    # Add the remaining text as the last chunk
    if text:
        chunks.append(text)

    return chunks


def send_message_to_Instagram(contact_id, message):
    """
    Send a message back to the user via SendPulse, ensuring it does not exceed 512 characters
    while keeping sentences intact.
    """
    access_token = get_valid_sendpulse_token()
    if not access_token:
        print("Failed to retrieve valid access token.")
        return

    url = "https://api.sendpulse.com/instagram/contacts/send"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Split the message smartly without cutting sentences
    message_chunks = split_message_smartly(message, max_length=512)

    responses = []
    for chunk in message_chunks:
        payload ={
            "contact_id": contact_id,
            "messages":[
                {
                    "type":"text",
                    "message":{
                        "text":chunk
                    }
                }
            ]
        }

        response = requests.post(url, json=payload, headers=headers)
        responses.append(response.json())
        print("SendPulse API Response:", response.status_code, response.json())  # Debugging

    return responses


def send_message_to_Whatsapp(contact_id, message):
    """
    Send a message back to the user via SendPulse, ensuring it does not exceed 512 characters
    while keeping sentences intact.
    """
    access_token = get_valid_sendpulse_token()
    if not access_token:
        print("Failed to retrieve valid access token.")
        return

    url = "https://api.sendpulse.com/whatsapp/contacts/send"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Split the message smartly without cutting sentences
    message_chunks = split_message_smartly(message, max_length=512)

    responses = []
    for chunk in message_chunks:
        payload = {
            "contact_id": contact_id,
            "message": {  # Changed from a list to an object
                "type": "text",
                "text": {
                    "body": chunk
                }
            }
        }

        response = requests.post(url, json=payload, headers=headers)
        responses.append(response.json())
        print("SendPulse API Response:", response.status_code, response.json())  # Debugging

    return responses


def send_message_to_messenger(contact_id, message):
    """
    Send a message back to the user via SendPulse, ensuring it does not exceed 512 characters
    while keeping sentences intact.
    """
    access_token = get_valid_sendpulse_token()
    if not access_token:
        print("Failed to retrieve valid access token.")
        return

    url = "https://api.sendpulse.com/messenger/contacts/send"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Split the message smartly without cutting sentences
    message_chunks = split_message_smartly(message, max_length=512)

    responses = []
    for chunk in message_chunks:
        payload = {
            "contact_id": contact_id,
            "message": {
                "type": "RESPONSE",
                "tag": "CUSTOMER_FEEDBACK",
                "content_type": "message",
                "text": chunk
            }
        }
        response = requests.post(url, json=payload, headers=headers)
        responses.append(response.json())
        print("SendPulse API Response:", response.status_code, response.json())  # Debugging


    return responses
 

sendpulse_token = {"access_token": None, "expires_at": 0}

def get_valid_sendpulse_token():
    """
    Retrieve or renew a valid SendPulse access token.
    """
    global sendpulse_token
    if datetime.datetime.now().timestamp() < sendpulse_token["expires_at"]:
        return sendpulse_token["access_token"]

    # Generate a new token
    client_id = "964abf92b13b8e53d71809b975ab6396"  # Replace with actual client ID
    client_secret = "566f3af518b5d06391ca6e08fd64862b"  # Replace with actual client secret

    url = "https://api.sendpulse.com/oauth/access_token"
    payload = {
        "grant_type": "client_credentials",
        "client_id": client_id,
        "client_secret": client_secret
    }
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            token_data = response.json()
            sendpulse_token["access_token"] = token_data["access_token"]
            sendpulse_token["expires_at"] = datetime.datetime.now().timestamp() + token_data["expires_in"]
            # print(sendpulse_token["access_token"],"acess token TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT")
            return token_data["access_token"]
        else:
            print("Failed to generate access token:", response.json())
            return None
    except Exception as e:
        print(f"Error generating SendPulse access token: {str(e)}")
        return None



# Import routes after initializing the app and db
from routes.user import add_user, get_users, login
from routes.bot import docs_logs, docs_chat
from routes.view_data import view_data
app.register_blueprint(add_user)
app.register_blueprint(get_users)
app.register_blueprint(login)
app.register_blueprint(docs_logs)
app.register_blueprint(docs_chat)
app.register_blueprint(view_data)





@app.route('/test', methods=["GET"])
def test():
    return "API is Working"


    
with app.app_context():
    #inspector = inspect(db.engine)
    #print("Tables before create:", inspector.get_table_names())  # Updated to use 'inspect'
    from Models.UserModel import User
    db.create_all()
    
    
    



    
    # Check again after creating the tables
    #print("Tables after create:", inspector.get_table_names())


# # # Run the Flask application
# if __name__ == '__main__':
#     app.run(debug=True)


