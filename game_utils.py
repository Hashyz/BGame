import requests
import random
import uuid
import json
import time
from datetime import datetime, timedelta
import pytz


def transform_proxy_string(proxy_string, use_socks5=True):
    """Convert proxy string to requests-compatible format
    
    Args:
        proxy_string: Format ip:port or ip:port:username:password
        use_socks5: If True, use socks5 protocol (default). If False, use http.
    """
    if not proxy_string:
        return None
    try:
        parts = proxy_string.split(':')
        protocol = 'socks5' if use_socks5 else 'http'

        if len(parts) == 4:
            ip, port, username, password = parts
            proxy = f'{protocol}://{username}:{password}@{ip}:{port}'
            proxies = {'http': proxy, 'https': proxy}
            return proxies
        elif len(parts) == 2:
            ip, port = parts
            proxy = f'{protocol}://{ip}:{port}'
            proxies = {'http': proxy, 'https': proxy}
            return proxies
        return None
    except ValueError:
        return None


def get_formatted_datetime():
    """Get current time in Myanmar timezone formatted"""
    time_zone = pytz.timezone("Asia/Yangon")
    now = datetime.now(time_zone)
    formatted_datetime = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3] + " +06:30"
    return formatted_datetime


def generate_added_seconds(seconds_to_add=100):
    """Generate future time with added seconds"""
    time_zone = pytz.timezone("Asia/Yangon")
    now = datetime.now(time_zone)
    future_time = now + timedelta(seconds=seconds_to_add)
    formatted_datetime = future_time.strftime(
        "%Y-%m-%d %H:%M:%S.%f")[:-3] + " +06:30"
    return formatted_datetime


def extract_session_id(input_string):
    """Extract session ID from string or JSON"""
    if not input_string:
        return None
    try:
        data = json.loads(input_string)
        if isinstance(data, dict) and "eventList" in data and isinstance(
                data["eventList"], list):
            for event in data["eventList"]:
                if isinstance(event, dict) and "sessionID" in event:
                    return event["sessionID"]
            return None
        elif isinstance(data, dict) and "sessionID" in data:
            return data["sessionID"]
        else:
            return None
    except json.JSONDecodeError:
        return input_string.strip()


def test_proxy(proxy_string, timeout=10):
    """Test if a proxy is working by making a request to a test endpoint"""
    if not proxy_string:
        return False, "No proxy provided", None

    proxies = transform_proxy_string(proxy_string)
    if not proxies:
        return False, "Invalid proxy format", None

    try:
        start_time = time.time()
        response = requests.get("https://httpbin.org/ip",
                                proxies=proxies,
                                timeout=timeout)
        elapsed = round(time.time() - start_time, 2)

        if response.status_code == 200:
            data = response.json()
            ip = data.get("origin", "Unknown")
            return True, f"Working (IP: {ip})", elapsed
        else:
            return False, f"Failed with status {response.status_code}", elapsed
    except requests.exceptions.Timeout:
        return False, "Connection timeout", None
    except requests.exceptions.ProxyError as e:
        return False, f"Proxy error: {str(e)[:50]}", None
    except requests.exceptions.ConnectionError as e:
        return False, f"Connection failed: {str(e)[:50]}", None
    except Exception as e:
        return False, f"Error: {str(e)[:50]}", None


def run_game(user_data,
             authorization,
             session_id,
             score_min,
             score_max,
             delay_min=3,
             delay_max=10,
             log_callback=None):
    """
    Run the game automation for a user
    Returns: (success, logs)
    """
    logs = []

    def log(msg):
        logs.append(msg)
        if log_callback:
            log_callback(msg)

    try:
        player_id = user_data.get("Player_ID")
        user_agent = user_data.get(
            "User_Agent",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        proxy_str = user_data.get("Proxy")
        in_game_user_id = user_data.get("inGameUser_id")

        if not player_id:
            log("Error: Player_ID not found for user")
            return False, logs

        if not in_game_user_id:
            log("Error: inGameUser_id not found for user")
            return False, logs

        proxies = transform_proxy_string(proxy_str)

        if not authorization.lower().startswith("bearer "):
            authorization = f"Bearer {authorization}"

        need_score = random.randint(score_min, score_max)
        log(f"Generated random score: {need_score}")

        project_id = "0b108d7c-cc16-4442-861e-3c12c416a24b"

        delay = random.uniform(delay_min, delay_max)
        log(f"Waiting {delay:.1f} seconds before starting...")
        time.sleep(delay)

        log("Step 1: Submitting score to leaderboard...")
        score_url = f"https://leaderboards.services.api.unity.com/v1/projects/{project_id}/leaderboards/high-score/scores/players/{player_id}"
        score_headers = {
            "Pragma": "no-cache",
            "Cache-Control": "no-cache",
            "Authorization": authorization,
            "User-Agent": user_agent,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Origin": "https://bspin.s3.eu-central-1.amazonaws.com",
            "Referer": "https://bspin.s3.eu-central-1.amazonaws.com/",
        }
        score_json = {"score": need_score}

        res1 = requests.post(score_url,
                             headers=score_headers,
                             json=score_json,
                             proxies=proxies,
                             timeout=30)
        log(f"Score response: {res1.status_code} - {res1.text[:200] if res1.text else 'No response'}"
            )

        if res1.status_code >= 400:
            log(f"Error: Score submission failed with status {res1.status_code}"
                )
            return False, logs

        delay = random.uniform(delay_min, delay_max)
        log(f"Waiting {delay:.1f} seconds...")
        time.sleep(delay)

        log("Step 2: Sending run_started event...")
        start_time = get_formatted_datetime()
        event_uuid = str(uuid.uuid4())

        analytics_url = f"https://collect.analytics.unity3d.com/api/analytics/collect/v2/projects/{project_id}/environments/production"
        analytics_headers = {
            "Pragma": "no-cache",
            "Cache-Control": "no-cache",
            "User-Agent": user_agent,
            "Content-Type": "application/json",
            "Pipl_consent": "true",
            "X-Client-Id": "com.unity.services.analytics@5.0.1",
            "Pipl_export": "true",
            "Accept": "*/*",
            "Origin": "https://bspin.s3.eu-central-1.amazonaws.com",
            "Referer": "https://bspin.s3.eu-central-1.amazonaws.com/",
        }

        start_json = {
            "eventList": [{
                "eventName": "run_started",
                "eventParams": {},
                "eventTimestamp": start_time,
                "eventUUID": event_uuid,
                "sessionID": session_id,
                "userID": in_game_user_id
            }]
        }

        res2 = requests.post(analytics_url,
                             headers=analytics_headers,
                             json=start_json,
                             proxies=proxies,
                             timeout=30)
        log(f"run_started response: {res2.status_code}")

        if res2.status_code >= 400:
            log(f"Error: run_started event failed with status {res2.status_code}"
                )
            return False, logs

        delay = random.uniform(delay_min, delay_max)
        log(f"Waiting {delay:.1f} seconds...")
        time.sleep(delay)

        log("Step 3: Sending run_ended event...")
        event_uuid = str(uuid.uuid4())
        end_time = generate_added_seconds(need_score)
        average_time = round(need_score / 303.5 * 38.77901, 4)

        end_json = {
            "eventList": [{
                "eventName": "run_ended",
                "eventParams": {
                    "run_coins": need_score,
                    "run_duration": average_time
                },
                "eventTimestamp": end_time,
                "eventUUID": event_uuid,
                "sessionID": session_id,
                "userID": in_game_user_id
            }]
        }

        res3 = requests.post(analytics_url,
                             headers=analytics_headers,
                             json=end_json,
                             proxies=proxies,
                             timeout=30)
        log(f"run_ended response: {res3.status_code}")

        if res3.status_code >= 400:
            log(f"Error: run_ended event failed with status {res3.status_code}"
                )
            return False, logs

        log(f"Game completed successfully! Score: {need_score}")
        return True, logs

    except requests.exceptions.ConnectionError as e:
        log(f"Connection error: Remote server disconnected. Try again or check proxy."
            )
        return False, logs
    except requests.exceptions.Timeout:
        log(f"Request timed out. Server may be slow or proxy unresponsive.")
        return False, logs
    except Exception as e:
        log(f"Error: {str(e)}")
        return False, logs
