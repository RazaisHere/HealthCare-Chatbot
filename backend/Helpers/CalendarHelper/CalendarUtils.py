from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from datetime import datetime,timedelta
import os
from config.ExternalConfiguration import ExternalConfiguration
config = ExternalConfiguration()
SCOPES = config.SCOPE
CALENDARID  = config.CALENDARID
SERVICE_ACCOUNT_KEY = config.SERVICE_ACCOUNT_KEY
# TIMEZONE=config.TIMEZONE
class CalendarUtils:
    
    @staticmethod
    def get_calendar_service_with_service_account():
        """Authenticate and return Google Calendar API service using a service account."""
        credentials = Credentials.from_service_account_file(
            os.path.join(os.path.dirname(os.path.abspath(__file__)), SERVICE_ACCOUNT_KEY),
            scopes=[SCOPES]
        )
        return build('calendar', 'v3', credentials=credentials)

    @staticmethod
    def fetch_events_with_service_account(service, calendar_id=CALENDARID, time_min=None, max_results=10):
        """Fetch upcoming calendar events using a service account for a specific calendar ID."""
        try:
            # Set default time_min and time_max
            time_min = time_min or datetime.utcnow().isoformat() + 'Z'
            time_max = (datetime.utcnow() + timedelta(weeks=1)).isoformat() + 'Z'  # One week from now

            print(f"Fetching events from {time_min} to {time_max} for calendar {calendar_id}")

            # Fetch events from the specified calendar ID
            events_result = service.events().list(
                calendarId=calendar_id,
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            # Extract events from the result
            events = events_result.get('items', [])
            event_list = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))

                # If start time is a datetime object (with timezone), convert to naive datetime (without timezone)
                if isinstance(start, str):
                    start_time = datetime.fromisoformat(start)
                else:
                    start_time = start.replace(tzinfo=None)  # Remove timezone information

                event_list.append({
                    "start": start_time.strftime('%Y-%m-%d %H:%M:%S'),  # Format the start time without timezone
                    "summary": event.get('summary', 'No Title'),
                    "description": event.get('description', 'No description available')
                })

            return {'message': 'Events fetched successfully', 'data': event_list}

        except Exception as e:
            print(f"Error fetching events: {str(e)}")
            return {'error': str(e)}

    @staticmethod
    def convert_to_datetime(date_str):
        """Convert a date string in 'YYYY-MM-DD hh:mm AM/PM' format to a datetime object."""
        try:
            print(f"Attempting to convert date: {date_str}")
            return datetime.strptime(date_str, '%Y-%m-%d %I:%M %p')
        except ValueError as e:
            print(f"Error converting date: {e}")
            return None