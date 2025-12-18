from Helpers.CalendarHelper.CalendarUtils import CalendarUtils
from config.ExternalConfiguration import ExternalConfiguration
config = ExternalConfiguration()
CALENDARID  = config.CALENDARID
TIMEZONE = config.TIMEZONE
from datetime import datetime
import pytz
class GoogleCalendarHelper:

    @staticmethod
    def get_event_list():
        try:
            service = CalendarUtils.get_calendar_service_with_service_account()
            result = CalendarUtils.fetch_events_with_service_account(service)
           

            if 'error' in result:
                return {'error': result['error']}
            
            data = result.get('data', [])
            if not isinstance(data, list): 
                return {'error': 'Unexpected data format'}
            
            return {'message': 'Event List Fetched', "data": data}

        except Exception as e:
            return {'error': str(e)}
        
    @staticmethod
    def create_event(data):
        try:
            # Convert start and end times to datetime
            start_time = CalendarUtils.convert_to_datetime(data.get('start'))
            end_time = CalendarUtils.convert_to_datetime(data.get('end'))

            if not start_time or not end_time:
                return {'error': 'Invalid start or end time format. Please use "yyyy-mm-dd hh:mm AM/PM".'}

            # Check for event overlap
            service = CalendarUtils.get_calendar_service_with_service_account()
            print("----------------------before calling the check event overlap")
            overlap = GoogleCalendarHelper.check_event_overlap(service, CALENDARID, start_time.isoformat(), end_time.isoformat())
            if overlap:
                return {'message': "Event already exist in this time slot"}

            print("----------------------after calling the check event overlap")

            # Construct the event object
            event = {
                'summary': data.get('summary', 'No Title'),
                'description': data.get('description', 'No Description'),
                'start': {
                    'dateTime': start_time.isoformat(),  # Convert to ISO format
                    'timeZone': TIMEZONE,
                },
                'end': {
                    'dateTime': end_time.isoformat(),  # Convert to ISO format
                    'timeZone': TIMEZONE,
                },
            }

            calendar_id = CALENDARID

            # Insert the event
            event_result = service.events().insert(calendarId=calendar_id, body=event).execute()

            if event_result:
                return {'message': 'Event Created', 'data': event_result}
            else:
                return {'error': 'Event creation failed without an error message.'}

        except Exception as e:
            print(f"Error creating event: {str(e)}")
            return {'error': f'Failed to create event: {str(e)}'}
    
    @staticmethod
    def check_event_overlap(service, calendar_id, start_time, end_time):
        """Check if the new event overlaps with any existing events in the calendar."""
        try:
            # Ensure start_time and end_time are datetime objects
            if isinstance(start_time, str):
                start_time = datetime.fromisoformat(start_time)
            if isinstance(end_time, str):
                end_time = datetime.fromisoformat(end_time)

            # Ensure the datetime objects are timezone-aware (convert to UTC)
            start_time = start_time.astimezone(pytz.utc)
            end_time = end_time.astimezone(pytz.utc)

            # Fetch events that fall within the time range of the new event
            events_result = service.events().list(
                calendarId=calendar_id,
                timeMin=start_time.isoformat(), 
                timeMax=end_time.isoformat(),    
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            # Check for overlap
            for event in events:
                existing_start = event['start'].get('dateTime', event['start'].get('date'))
                existing_end = event['end'].get('dateTime', event['end'].get('date'))

                if isinstance(existing_start, str):
                    existing_start = datetime.fromisoformat(existing_start)
                if isinstance(existing_end, str):
                    existing_end = datetime.fromisoformat(existing_end)

                # Ensure the existing event times are timezone-aware (converted to UTC)
                existing_start = existing_start.astimezone(pytz.utc)
                existing_end = existing_end.astimezone(pytz.utc)

                # Check if the new event overlaps with an existing event
                if existing_start < end_time and existing_end > start_time:
                    return f"Event overlaps with an existing event from {existing_start} to {existing_end}." 

            return None  # No overlap

        except Exception as e:
            print(f"Error checking overlap: {str(e)}")
            return None

    @staticmethod
    def get_events_by_date_range(start_date, end_date):
        try:
            # If start_date and end_date are datetime objects, convert them to ISO format
            if isinstance(start_date, datetime):
                start_datetime = start_date.astimezone(pytz.utc)
            else:
                # If they are strings, parse them into datetime objects
                start_datetime = datetime.strptime(start_date, '%Y-%m-%dT%H:%M:%S%z').astimezone(pytz.utc)

            if isinstance(end_date, datetime):
                end_datetime = end_date.astimezone(pytz.utc)
            else:
                # If they are strings, parse them into datetime objects
                end_datetime = datetime.strptime(end_date, '%Y-%m-%dT%H:%M:%S%z').astimezone(pytz.utc)

            # Get the calendar service instance
            service = CalendarUtils.get_calendar_service_with_service_account()

            # Fetch events within the date range from Google Calendar
            events_result = service.events().list(
                calendarId=CALENDARID,
                timeMin=start_datetime.isoformat(),
                timeMax=end_datetime.isoformat(),
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            # Check if any events were returned
            if not events:
                return {'message': 'No events found for the specified date range.'}

            # Format the event data
            formatted_events = []
            for event in events:
                event_data = {
                    'summary': event.get('summary', 'No Title'),
                    'start': event['start'].get('dateTime', event['start'].get('date')),
                    'end': event['end'].get('dateTime', event['end'].get('date')),
                    'description': event.get('description', 'No Description'),
                }
                formatted_events.append(event_data)

            return {'message': 'Events fetched successfully', 'data': formatted_events}

        except Exception as e:
            print(f"Error fetching events by date range: {str(e)}")
            return {'error': f'Failed to fetch events: {str(e)}'}