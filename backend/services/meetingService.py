import os
from datetime import datetime


async def generate_meeting_link(demo_request: dict) -> dict:
    """
    Generate meeting link for demo
    Placeholder for Google Meet/Zoom API integration
    """
    meeting_id = f"{demo_request['id']}-{int(datetime.now().timestamp())}"
    provider = os.getenv("MEETING_PROVIDER", "google_meet")
    
    if provider == "google_meet":
        meeting_link = f"https://meet.google.com/{meeting_id}"
    elif provider == "zoom":
        meeting_link = f"https://zoom.us/meeting/{meeting_id}"
    else:
        meeting_link = f"https://meet.google.com/{meeting_id}"
    
    return {
        "meeting_link": meeting_link,
        "provider": provider,
        "external_meeting_id": meeting_id,
    }


async def send_meeting_invitation(email: str, demo_request: dict, meeting_link: str):
    """
    Send meeting invitation email
    TODO: Implement email service integration (SendGrid, SMTP, etc.)
    """
    print(f"Sending meeting invitation to {email} for {demo_request.get('product_name')}")
    print(f"Meeting Link: {meeting_link}")


async def reschedule_meeting(old_meeting_link: str, new_datetime: str):
    """
    Reschedule meeting with new date/time
    TODO: Update meeting in Google Meet / Zoom
    """
    print(f"Rescheduling meeting {old_meeting_link} to {new_datetime}")
