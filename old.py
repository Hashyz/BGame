import io
import pandas as pd
import certifi
from pymongo import MongoClient
from datetime import datetime, timedelta
import pytz
import uuid
import requests
import random
import json

ca = certifi.where()


class MonGo:

    def __init__(self):
        self.mongoDb = "mongodb+srv://dollarsproj:121219@dollar.kzpd4ey.mongodb.net/?retryWrites=true&w=majority"
        self.connectDB()

    def connectDB(self):
        client = MongoClient(self.mongoDb, tlsCAFile=ca)
        if client.admin.command('ping')["ok"] != 1:
            print("Db Error")
            return 0
        else:
            self.mydb = client["Bspin"]
            self.mycolPosition = self.mydb["Users"]
            return 1

    def insert_if_not_exists(self, df):
        for index, row in df.iterrows():
            user_id = row['User_ID']
            if self.mycolPosition.count_documents({"User_ID": user_id}) == 0:
                user_data = row.to_dict()
                self.mycolPosition.insert_one(user_data)
                print(f"Inserted User_ID: {user_id}")
            else:
                print(f"User_ID {user_id} already exists")

    def delete_user_by_id(self, user_id):
        result = self.mycolPosition.delete_one({"User_ID": user_id})
        if result.deleted_count == 1:
            print(f"User_ID {user_id} deleted successfully.")
        else:
            print(f"User_ID {user_id} not found.")


mon = MonGo()


def transform_proxy_string(proxy_string):
    try:
        ip, port, username, password = proxy_string.split(':')
        # ip, port = ip_port.split('.', 3)  # Split into 4 parts at most, preserving remaining dots in IP
        # ip = f"{ip}.{'.'.join(port[:-1])}" # Rejoin remaining parts for full IP address
        # port = port[-1]
        port = 12323

        proxy = f'http://{username}:{password}@{ip}:{port}'
        proxies = {'http': proxy, 'https': proxy}
        return proxies
    except ValueError:
        return None


def get_formatted_datetime():
    # Define the time zone
    time_zone = pytz.timezone(
        "Asia/Yangon")  # Myanmar time zone which is +06:30
    # Get the current time in the specified time zone
    now = datetime.now(time_zone)
    # Format the datetime string
    formatted_datetime = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " +06:30"
    return formatted_datetime


def generate_added_seconds(seconds_to_add=100):
    # Define the time zone
    time_zone = pytz.timezone(
        "Asia/Yangon")  # Myanmar time zone which is +06:30
    # Get the current time in the specified time zone
    now = datetime.now(time_zone)
    # Add the specified number of seconds to the current time
    future_time = now + timedelta(seconds=seconds_to_add)
    # Format the datetime string
    formatted_datetime = future_time.strftime(
        "%Y-%m-%d %H:%M:%S.%f")[:-3] + " +06:30"
    # Include the event UUID in the output string
    return formatted_datetime


def extract_session_id(input_string):
    try:
        data = json.loads(input_string)

        if isinstance(data, dict) and "eventList" in data and isinstance(
                data["eventList"], list):
            for event in data["eventList"]:
                if isinstance(event, dict) and "sessionID" in event:
                    return event["sessionID"]
            else:
                return None  # No sessionID found in eventList

        elif isinstance(data, dict) and "sessionID" in data:
            return data["sessionID"]
        else:
            return None  # Invalid JSON format

    except json.JSONDecodeError:
        return input_string  # Treat as a plain string if JSON parsing fails


user_df = mon.mycolPosition.find_one({"User_ID": input("User ID : ")})
if user_df is not None:
    print(user_df)
else:
    print("User not found.")

User_ID = user_df["User_ID"]  #User265988
User_Mail = user_df["Mail"]
User_Password = user_df["Password"]
Player_ID = user_df["Player_ID"]  #rOp3cGiKuVraGuCV4tU3PaL7bmK7
User_Agent = user_df["User_Agent"]
Proxy = user_df["Proxy"]

inGameUser_id = user_df["inGameUser_id"]

# proxy = 'http://hyz:12121999@geo.iproyal.com:12321'
proxies = transform_proxy_string(Proxy)
# {'http':  proxy,
#           'https': proxy}

ScoreRangeMin = 2100  #int(input("ScoreRangeMin : "))
ScoreRangeMax = 3500  #int(input("ScoreRangeMax : "))
needScore = random.randint(ScoreRangeMin, ScoreRangeMax)
print(f"Randomly Score : {needScore}")
# Authorization = f"Bearer {input('In Game Cookies Token : ')}"
user_input = input('In Game Cookies Token : ')
if not user_input.lower().startswith("bearer "):
    Authorization = f"Bearer {user_input}"
else:
    Authorization = user_input

sessionID = extract_session_id(input("Analytics Session id (String or Json): ")
                               )  #"18d65a55-2e28-4d2e-aa68-7d9c29fe31e7"

# Print all variables (corrected from previous response)
print(f"ScoreRangeMin: {ScoreRangeMin}")
print(f"ScoreRangeMax: {ScoreRangeMax}")
print(f"needScore: {needScore}")
print(f"Authorization: {Authorization}")
print(f"sessionID: {sessionID}")

s = requests.session()
User_Agent = User_Agent  #"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
playerID = Player_ID  #"diuOnU1YPTTfVUOxF8YNr5sraHJC"

projectID = "0b108d7c-cc16-4442-861e-3c12c416a24b"

burp0_url = f"https://leaderboards.services.api.unity.com:443/v1/projects/{projectID}/leaderboards/high-score/scores/players/{playerID}"
burp0_headers = {
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "Sec-Ch-Ua":
    "\"Not/A)Brand\";v=\"8\", \"Chromium\";v=\"126\", \"Google Chrome\";v=\"126\"",
    "Unity-Client-Version": "2022.3.18f1",
    "Sec-Ch-Ua-Mobile": "?0",
    "Authorization":
    "Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InB1YmxpYzo2NzQ2QjA5NC0zODNCLTRFMDYtQjA0OS04OUU4MTU1NjdBOUQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOlsiaWRkOmI0N2ZiMDU1LTFkOTgtNGJhOC1iZTBiLWU1YzRhMjc4YTg5ZCIsImVudk5hbWU6cHJvZHVjdGlvbiIsImVudklkOjk4N2U3YWJiLTNkYjYtNGFlMy05MjY2LTMxZDAyZWQ3YmY5YiIsInVwaWQ6MGIxMDhkN2MtY2MxNi00NDQyLTg2MWUtM2MxMmM0MTZhMjRiIl0sImV4cCI6MTcxOTE0MzgzNiwiaWF0IjoxNzE5MTQwMjM2LCJpZGQiOiJiNDdmYjA1NS0xZDk4LTRiYTgtYmUwYi1lNWM0YTI3OGE4OWQiLCJpc3MiOiJodHRwczovL3BsYXllci1hdXRoLnNlcnZpY2VzLmFwaS51bml0eS5jb20iLCJqdGkiOiJkMDM0YmY0ZC05MTU4LTQwZGItYmUzYi04MGI3MzY5ODRmZmYiLCJuYmYiOjE3MTkxNDAyMzYsInByb2plY3RfaWQiOiIwYjEwOGQ3Yy1jYzE2LTQ0NDItODYxZS0zYzEyYzQxNmEyNGIiLCJzaWduX2luX3Byb3ZpZGVyIjoiY3VzdG9tIiwic3ViIjoiSHRrVmNIVGs0MHFvckI5U3diQVVWUUQ5Sk83QyIsInRva2VuX3R5cGUiOiJhdXRoZW50aWNhdGlvbiIsInZlcnNpb24iOiIxIn0.pi-fRc5TSFIOnMO_Sbo4uSBazcy32OKFx25I1Qsv-6qTjrapE8I7nRk23csr_v8lkK335gC0UCULiCfxXhFXs0H2wB2NmGZ6aUiRcdX0gn1h3eXqnc2T8JwYOwK9FXjGwjn4_IGk2Bf1XdAuMCVoIc-vJuBB6NpVRAlNbT8ymB4Vgerkz41-4rmsn7ecWQz7s3ITpnlj7mvUwZCtVq528_A9YNG-m4f5wn52zfgr74aYBeVPtOvTroMlig0_rW-CG-3EYioVtAZ_iWnkijU4Rhot0yuGV01mREDSNI2AcJZOYxQQ1KUJ5miy5oJYNl1mbpzAQoAKGfVCOzgMRa9xhQ",
    "User-Agent":
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "Unity-Client-Mode": "play",
    "Sec-Ch-Ua-Platform": "\"macOS\"",
    "Origin": "https://bspin.s3.eu-central-1.amazonaws.com",
    "Sec-Fetch-Site": "cross-site",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://bspin.s3.eu-central-1.amazonaws.com/",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9,my;q=0.8,id;q=0.7",
    "Priority": "u=1, i"
}
burp0_headers["Authorization"] = Authorization
burp0_headers["User-Agent"] = User_Agent

burp0_json = {"score": needScore}
res1 = requests.post(burp0_url,
                     headers=burp0_headers,
                     json=burp0_json,
                     proxies=proxies)
print(res1)
print(res1.text)

startTime = get_formatted_datetime()
event_uuid = str(uuid.uuid4())
# sessionID = "18d65a55-2e28-4d2e-aa68-7d9c29fe31e7"
userID = inGameUser_id

burp0_url = f"https://collect.analytics.unity3d.com:443/api/analytics/collect/v2/projects/{projectID}/environments/production"
burp0_headers = {
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "Sec-Ch-Ua":
    "\"Not/A)Brand\";v=\"8\", \"Chromium\";v=\"126\", \"Google Chrome\";v=\"126\"",
    "Sec-Ch-Ua-Mobile": "?0",
    "User-Agent":
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
    "Pipl_consent": "true",
    "X-Client-Id": "com.unity.services.analytics@5.0.1",
    "Pipl_export": "true",
    "Sec-Ch-Ua-Platform": "\"macOS\"",
    "Accept": "*/*",
    "Origin": "https://bspin.s3.eu-central-1.amazonaws.com",
    "Sec-Fetch-Site": "cross-site",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://bspin.s3.eu-central-1.amazonaws.com/",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9,my;q=0.8,id;q=0.7",
    "Priority": "u=1, i"
}
burp0_headers["User-Agent"] = User_Agent

burp0_json = {
    "eventList": [{
        "eventName": "run_started",
        "eventParams": {},
        "eventTimestamp": startTime,
        "eventUUID": event_uuid,
        "sessionID": sessionID,
        "userID": userID
    }]
}
res2 = requests.post(burp0_url,
                     headers=burp0_headers,
                     json=burp0_json,
                     proxies=proxies)

print(res2)
print(res2.text)

event_uuid = str(uuid.uuid4())
endTime = generate_added_seconds(needScore)

averageTime = round(needScore / 303.5 * 38.77901, 4)

burp0_url = f"https://collect.analytics.unity3d.com:443/api/analytics/collect/v2/projects/{projectID}/environments/production"
burp0_headers = {
    "Pragma": "no-cache",
    "Cache-Control": "no-cache",
    "Sec-Ch-Ua":
    "\"Not/A)Brand\";v=\"8\", \"Chromium\";v=\"126\", \"Google Chrome\";v=\"126\"",
    "Sec-Ch-Ua-Mobile": "?0",
    "User-Agent":
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
    "Pipl_consent": "true",
    "X-Client-Id": "com.unity.services.analytics@5.0.1",
    "Pipl_export": "true",
    "Sec-Ch-Ua-Platform": "\"macOS\"",
    "Accept": "*/*",
    "Origin": "https://bspin.s3.eu-central-1.amazonaws.com",
    "Sec-Fetch-Site": "cross-site",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://bspin.s3.eu-central-1.amazonaws.com/",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-US,en;q=0.9,my;q=0.8,id;q=0.7",
    "Priority": "u=1, i"
}
burp0_headers["User-Agent"] = User_Agent

burp0_json = {
    "eventList": [{
        "eventName": "run_ended",
        "eventParams": {
            "run_coins": needScore,
            "run_duration": averageTime
        },
        "eventTimestamp": endTime,
        "eventUUID": event_uuid,
        "sessionID": sessionID,
        "userID": userID
    }]
}
res3 = requests.post(burp0_url,
                     headers=burp0_headers,
                     json=burp0_json,
                     proxies=proxies)

print(res3)
print(res3.text)
