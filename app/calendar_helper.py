import os
import datetime

# if google breaks just show this so the app doesnt crash
FALLBACK = "Calendar unavailable. Please manually schedule a time."

# only need to read the calendar not change anything
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_service():
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build

    creds = None

    # logged in before? just reuse it
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    # no login yet or it expired
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())  # just refresh dont log in again
        else:
            # first time it opens a browser to log into google
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)

        # save it so i dont have to do this everytime
        with open("token.json", "w") as f:
            f.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)


def check_availability(days=7):
    try:
        service = get_service()

        now = datetime.datetime.utcnow()
        later = now + datetime.timedelta(days=days)

        # ask google when im busy from now till a week out
        body = {
            "timeMin": now.isoformat() + "Z",
            "timeMax": later.isoformat() + "Z",
            "items": [{"id": "primary"}],
        }

        result = service.freebusy().query(body=body).execute()
        busy = result["calendars"]["primary"]["busy"]
        return {"ok": True, "busy": busy}

    except Exception as e:
        print("calendar didnt work:", e)  # check terminal if somethings wrong
        return {"ok": False, "message": FALLBACK}