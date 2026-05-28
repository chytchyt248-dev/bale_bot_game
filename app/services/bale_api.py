import time
import requests

from app.config import TOKEN
from app.config import BASE_URL

session = requests.Session()

CONNECT_TIMEOUT = 10
READ_TIMEOUT = 60
MAX_RETRIES = 5


def _request(method, url, **kwargs):
    delay = 2

    for attempt in range(MAX_RETRIES):
        try:
            response = session.request(
                method,
                url,
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                **kwargs
            )
            response.raise_for_status()
            return response

        except requests.exceptions.ConnectTimeout as e:
            print(f"CONNECT TIMEOUT (attempt {attempt + 1}/{MAX_RETRIES}): {e}")

        except requests.exceptions.ReadTimeout as e:
            print(f"READ TIMEOUT (attempt {attempt + 1}/{MAX_RETRIES}): {e}")

        except requests.exceptions.RequestException as e:
            print(f"REQUEST ERROR (attempt {attempt + 1}/{MAX_RETRIES}): {e}")

        if attempt < MAX_RETRIES - 1:
            time.sleep(delay)
            delay = min(delay * 2, 30)

    return None


def get_updates(offset=0):
    url = f"{BASE_URL}/getUpdates"
    params = {
    "offset": offset,
    "timeout": 25
}

    response = _request("GET", url, params=params)

    if response is None:
        return {"ok": False, "result": []}

    try:
        return response.json()
    except Exception as e:
        print("JSON ERROR:", e)
        return {"ok": False, "result": []}


def send_message(chat_id, text, reply_markup=None):
    url = f"{BASE_URL}/sendMessage"
    
    # محدودیت طول پیام
    if len(text) > 4096:
        text = text[:4093] + "..."
    
    data = {
        "chat_id": chat_id,
        "text": text
    }
    
    if reply_markup:
        data["reply_markup"] = reply_markup
    
    response = _request("POST", url, json=data)
    
    if response is None:
        print(f"SEND ERROR: chat_id={chat_id}, text[:50]={text[:50]}")
        return None
    
    try:
        return response.json()
    except Exception as e:
        print(f"JSON PARSE ERROR: {e}")
        return None




def delete_message(chat_id, message_id):
    url = f"{BASE_URL}/deleteMessage"
    data = {
        "chat_id": int(chat_id),
        "message_id": int(message_id)
    }

    response = _request("POST", url, json=data)
    if response is None:
        print("DELETE ERROR: request failed")




def restrict_user(chat_id, user_id, until_date):

    url = BASE_URL + "restrictChatMember"

    data = {
        "chat_id": chat_id,
        "user_id": user_id,
        "permissions": {
            "can_send_messages": False
        },
        "until_date": until_date
    }

    try:
        requests.post(url, json=data)
    except:
        pass



def ban_user(chat_id, user_id):

    url = f"{BASE_URL}/banChatMember"

    data = {
        "chat_id": chat_id,
        "user_id": user_id
    }

    response = _request("POST", url, json=data)

    if response is None:
        print("BAN ERROR")


def is_user_member(channel_username, user_id):

    url = f"{BASE_URL}/getChatMember"

    data = {
        "chat_id": channel_username,
        "user_id": user_id
    }

    response = _request("POST", url, json=data)

    if response is None:
        return False

    try:
        result = response.json()

        status = result["result"]["status"]

        if status in ["member", "administrator", "creator"]:
            return True

        return False

    except:
        return False
