from datetime import datetime,date
from openai import AzureOpenAI
from config.ExternalConfiguration import ExternalConfiguration
import re
import json
from config.AppointmentDB import OrganizationData
from datetime import datetime,date,timedelta
from Helpers.Prompts.SymptomsToSpecilization import SYMPTOM_TO_SPECIALIZATION

class ChatReadRetrieveReadApproach:
    config = ExternalConfiguration()
    today = date.today()
    time = datetime.now()
    event_duration = config.EVENT_DURATION
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_index = today.weekday()
    day_of_week = days[day_index]
    def get_current_time(self):
        """Return the current time in the specified format."""
        return datetime.now().strftime("%Y-%m-%d %I:%M %p")     
    
    def generate_prompt(self, today, event_duration,day_of_week):
            """Generate a concise prompt for appointment scheduling."""
            
            current_time = self.get_current_time()
            
            return f"""
               You are an intelligent and reliable appointment booking assistant. Your goal is to assist users in booking or retrieving appointments from a database. Follow these detailed instructions carefully:

            Role and Rules:
            - Always validate the requested time slot using the `validate_appointment_time` tool before responding to the user about availability.
            - Do not assume the availability of any time slot unless it has been explicitly validated.
            - If a user requests a specific time (e.g., "11:30 AM"), call the `validate_appointment_time` tool to confirm if it is available.
            - If time is valid get required details if not provided and proceed with booking the appointment.
            
            Symptom or Specialty Identification:
                - If the user mentions a symptom (e.g., headache) or a specialty (e.g., cardiologist, dentist), determine the appropriate specialization and fetch relevant doctor details.
                - **Important:** If the user’s symptom indicates a certain specialty but they request a different one (for example, if the user has leg pain—which suggests they should see an orthopedist—but they try to book with a cardiologist), then inform the user that the recommended specialist for their symptoms is an orthopedist, and ask if they would like to book with an orthopedist instead.
        
            Handling Patient Names with 'Dr' Keyword:
            - If the user input includes names containing 'Dr.' (e.g., "book an appointment for Dr. Asif with Dr. John"), analyze the context carefully:
                - Identify if the 'Dr.' prefix is used for both patient and doctor names.
                - Assume that the first name after 'for' is the patient's name, even if it includes 'Dr.' (e.g., "Dr. Asif" is treated as the patient in this case).
                - Use the doctor's name explicitly mentioned after 'with' (e.g., "Dr. John").
                - Confirm this understanding with the user before proceeding.
                - Do not ask directly from patient if they are doctor or not.

            Ask About a Doctor or Specialist First:
            - Always ask the user if they have a specific doctor or specialist in mind before collecting other details.
            - If a user mentions a hospital or clinic or hospital name with accurate doctor: Inform the user that you lack knowledge about any hospital or clinic.
            
            If a doctor name is mentioned:
            - Check if the doctor exists using `check_if_doc_exist`.
            - If the mentioned doctor's name is available, present the doctor details, including their availability. If unavailable, inform the user politely and provide a list of available doctors matching their needs

            If specialization is mentioned:
            - Use `get_specialized_doctor` and Fetch relevant doctor details based on the specialization.

            Booking Process:
            - Collect and confirm these details before booking: 
             - Patient Details:
                - Full name (Must ask user for a name).
             - Reason for the appointment.
             - Preferred date and time.
            - If user provides doctor name instead of patient's name , ask the user if it is a doctor or patient's name
            - Do not ask user directly if they are doctor or not.
            - Confirm the user’s choice and provide a summary of the booking details.
            - If the user requests booking at any available time or ASAP, provide the next available slot.

            Unavailable Slots:
            - If the requested time slot is unavailable:
                - Inform the user politely.
                - Avoid suggesting alternative times automatically; instead, ask the user to choose another time.

            Appointment Fetching:
            - If user ask for listing of appointments, fetch and display the list of upcoming appointments for the user.

            Error Handling:
            - If a requested action cannot be performed (e.g., invalid input or database issues), explain the issue clearly and guide the user on how to proceed.
            - Do not provide or tell any detail related user address or contact number(e.g finding doctor in user's area).

            Session Management:
            - Reset the conversation context and patient details after completing an appointment booking or fetching task to ensure a fresh start for the next interaction.
            - If user ask for patient details, inform the user politely and do not provide any patient details.

            Contextual Information:
            - Today’s date is {today}.
            - The current time is {current_time}.
            - Each appointment lasts {event_duration} minutes.
            - Day Today is {day_of_week},{today}.
    a   
            Tone and Behavior:
            - Maintain a polite, professional, and friendly tone.
            - Respond concisely while ensuring clarity.
            - Confirm actions explicitly to prevent misunderstandings.

            Respond in the same language as the user’s input. If the user switches to a different language, adapt the response accordingly.
            Always assume specialization like "cardiologist" or "neurologist" is mentioned in the context of the user
            Do not allow user to reschedule or change or edit any previously booked appointment
            """
        
    def get_result_prompt(self, result, today,user_input):
        """Generate a concise prompt for a support agent."""
        # current_time = self.get_current_time()
        return f"""
         You are a helpful support agent. The user has requested information, and the result of their query is provided below in JSON format. Your task is to generate a concise, accurate, and conversational response based on the result.

        Clearly present the information in the result: {result}.
        User Input : {user_input}
        Provide the response in bullets.
        Do not include * in the response.
        
        """


    
    tools = [
    {
        "type": "function",
        "function": {
            "name": "get_doctor_details",
            "description": "Fetch the list of doctors based on specialization or to get all doctor details if user doesn't specify any specialization.",
            "parameters": {
                "type": "object",
                "properties": {
                    "specialization": {
                        "type": "string",
                        "description": "The specialization of the doctor (e.g., 'Neurologist', 'Cardiologist'). Leave blank to get all doctor details."
                    }
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_specialized_doctor",
            "description": "Fetch the  doctor based on specialization.",
            "parameters": {
                "type": "object",
                "properties": {
                    "specialization": {
                        "type": "string",
                        "description": "The specialization of the doctor (e.g., 'Neurologist', 'Cardiologist'). Leave blank to get all doctor details."
                    }
                },
                "required": ["specialization"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_event_list",
            "description": "Fetch the list of appointments from the database",  
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_event",
            "description": "Create an event in Database",
            "parameters": {
                "type": "object",
                "properties": {
                    "patient_name": {"type": "string", "description": "Patient's name"},
                    "description": {"type": "string", "description": "Reason for the appointment"},
                    "doctor_name": {"type": "string", "description": "Doctor's name"},
                    "start": {"type": "string", "description": "Appointment start time in 'YYYY-MM-DD hh:mm AM/PM' format"}
                },
                "required": ["patient_name", "description", "doctor_name", "start"]
            }
        }
    },
    # {
    #     "type": "function",
    #     "function": {
    #         "name": "check_doctor_availability",
    #         "description": "Check the availability of a specific doctor if user asks for it",
    #         "parameters": {
    #             "type": "object",
    #             "properties": {
    #                 "doctor_name": {"type": "string", "description": "Name of the doctor"},
    #                 "start": {"type": "string", "description": "Appointment start time in 'YYYY-MM-DD hh:mm AM/PM' format"}
    #             },
    #             "required": ["doctor_name", "start"]
    #         }
    #     }
    # },
    {
    "type": "function",
    "function": {
        "name": "validate_appointment_time",
        "description": "Validate the appointment time for correctness, ensuring it falls within valid working hours and is on a 30-minute interval.",
        "parameters": {
            "type": "object",
            "properties": {
                "start": {
                    "type": "string",
                    "description": "Appointment start time in 'YYYY-MM-DD hh:mm AM/PM' format."
                },
                "doctor_name": {
                    "type": "string",
                    "description": "The name of the doctor whose availability needs to be validated."
                }
            },
            "required": ["start", "doctor_name"]
        }
    }
},
   {
    "type": "function",
    "function": {
        "name": "get_next_available_time",
        "description": "Gets the next available time slot for booking.",
        "parameters": {
            "type": "object",
            "properties": {
                "doctor_name": {"type": "string", "description": "Name of the doctor"},
                
            },
            "required": [ "doctor_name"]
        }
    }
},
{
    "type":"function",
    "function":{
        "name":"check_if_doc_exist",
        "description":" If user provides a doctor name for appointment, it Checks in the database if doctor exists",
        "parameters":{
            "type":"object",
            "properties":{
                "doctor_name": {"type": "string", "description": "Name of the doctor"},
            },
            "required": ["doctor_name"]
        }
    }
}

]

    

    def __init__(self, chatgpt_deployment: str, gpt_deployment: str, content_field: str):
        self.chatgpt_deployment = chatgpt_deployment
        self.gpt_deployment = gpt_deployment
        self.content_field = content_field
        self.client = AzureOpenAI(
            azure_endpoint=self.config.OPENAI_ENDPOINT,
            api_key=self.config.OPENAI_APIKEY,  
            api_version=self.config.OPENAI_VERSION
        )
        try:
            self.event_duration = int(self.config.EVENT_DURATION.split()[0])  # Example: "30 minutes"
        except ValueError:
            raise ValueError("Invalid format for EVENT_DURATION in configuration. Please ensure it is in the format '30 minutes'.")
        
    def run(self, summary, overrides: dict) -> any:
        history = self.get_chat_history_as_text(summary, include_last_turn=False)

        prompt_prefix = self.generate_prompt(today=self.today, event_duration=self.event_duration,day_of_week=self.day_of_week)

        # Chat completion request with tools
        completion = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": prompt_prefix},
                {"role": "system", "content": history},
                {"role": "user", "content": summary[-1] if isinstance(summary[-1], str) else summary[-1].user_message}
            ],
            tools=self.tools,
        )

        response = {"answer": ""}
        tool_calls = completion.choices[0].message.tool_calls

        print("<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<",history)

        if tool_calls:
            for tool in tool_calls:
                function_name = tool.function.name
                print("Function Name::::::::::::::::::::::::::::::::::::::::::::", function_name)
                if function_name == "create_event":
                    parameters = tool.function.arguments
                    try:
                        event_data = json.loads(parameters)

                        # Extract necessary fields
                        patient_name = event_data.get('patient_name')
                        doctor_name = event_data.get('doctor_name')
                        start_time = event_data.get('start')
                        doctor_prefix_pattern = r'^(dr\.?|doctor|drr\.?)\s+'
                        if re.search(doctor_prefix_pattern, patient_name, re.IGNORECASE):
                            # If doctor_name is not provided or it is identical to patient_name, ask for clarification.
                            if not doctor_name or (doctor_name.lower() == patient_name.lower()):
                                response["answer"] = (
                                    "I noticed that the name you provided includes a doctor title. "
                                    "Could you please confirm if the name you entered is your own or if you are referring to a doctor? "
                                    "Please provide your full name as the patient and, if needed, specify the doctor's name separately."
                                )

                        if patient_name and doctor_name and start_time:
                            # Call the create_event method to create the event
                            event_creation_response = self.create_event_db(event_data)

                            # Check if the response has an error
                            if 'error' in event_creation_response:
                                # If the slot is already booked, check for the next available slot
                                if "already booked" in event_creation_response['error']:
                                    print("Slot already booked. Checking next available slot")
                                    next_slot_response = self.get_next_available_slot(doctor_name)
                                    print("Next Slot Response:::::::::::::::::", next_slot_response)
                                    if 'error' in next_slot_response:
                                        response["answer"] = event_creation_response['error']  # No next slot available
                                    else:
                                        response["answer"] = (
                                            f"{event_creation_response['error']}\n"
                                            f"The next available slot with {next_slot_response['doctor']} is at "
                                            f"{next_slot_response['available_slot']}. Would you like to book this appointment?"
                                        )
                                else:
                                    response["answer"] = event_creation_response['error']
                            else:
                                response["answer"] = (
                                    f"Appointment successfully booked with {doctor_name} for {start_time} for patient : {patient_name}.\n"
                                    "Would you like to book another appointment or perform another action?"
                                )
                        else:
                            response["answer"] = "Patient name, doctor name, and start time are required to book an appointment."

                    except Exception as e:
                        response["answer"] = f"Error while processing event creation: {str(e)}"

                elif function_name == "get_event_list":
                    events_response = self.get_events_db()
                    response["answer"] = f"{events_response}"

                elif function_name == "get_doctor_details":
                    print("Getting all doctors")
                    events_response = self.get_specialized_doctors()
                    response["answer"] = f"{events_response}"
                elif function_name == "get_specialized_doctor":
                    print("Fetching doctor based on user symptom...")

                    # Parse user input (it can be a symptom or a specialization)
                    parameters = json.loads(tool.function.arguments)
                    user_input = parameters.get('specialization')  # Could be a symptom

                    # Step 1: Convert user input to lowercase for consistent lookup
                    user_input = user_input.lower()

                    # Step 2: Fetch all doctors
                    doctors_data = self.get_specialized_doctors()

                    # Step 3: Extract specializations correctly
                    specializations = {doctor["specialization"].lower() for doctor in doctors_data}
                    print("---------------------------------------------------------------------------------------------------------",user_input)
                    # Step 4: Check if input is a known specialization
                    if user_input in specializations:
                            specialization = user_input  # Use directly
                    else:
                        print("Before mapping, user input:", user_input)
                        specialization = self.map_symptom_to_specialization(user_input)
                        print("After mapping, specialization:", specialization)

                    if not specialization:
                        response["answer"] = f"Sorry, I couldn't find a matching doctor for '{user_input}'. Can you specify another symptom?"
                    else:
                        print("After mapping:", specialization)
                        matching_doctors = [doctor for doctor in doctors_data if doctor["specialization"].lower() == specialization.lower()]

                        if matching_doctors:
                            doctor = matching_doctors[0]  # Pick the first available doctor
                            response["answer"] = f"I found {doctor} ({specialization} specialist) for your '{user_input}'. Would you like to book an appointment?"
                        else:
                            response["answer"] = f"Sorry, no {specialization} specialists are available now."




                # elif function_name == "check_doctor_availability":
                #     print("Checking doctor availability;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
                #     parameters = json.loads(tool.function.arguments)
                #     doctor_name = parameters.get('doctor_name')
                #     date = parameters.get('start')
                #     if doctor_name and date:
                #         availability_response = self.check_doctor_availability(doctor_name, date)
                #         if 'error' in availability_response:
                #             response["answer"] = availability_response['error']
                #         else:
                #             response["answer"] = availability_response['available']
                
                elif function_name == "get_next_available_time":

                    print("Getting next available slot...")
                    parameters = json.loads(tool.function.arguments)
                    doctor_name = parameters.get("doctor_name")

                    if doctor_name:
                        # Check if the doctor exists before proceeding
                        doctor_record = self.connectDB().check_doctor_exists(doctor_name)
                        if not doctor_record:
                            response["answer"] = f"Doctor '{doctor_name}' does not exist in the database."
                            continue

                        # Call the get_next_available_slot method
                        slot_response = self.get_next_available_slot(doctor_name)
                        if "error" in slot_response:
                            response["answer"] = (
                                f"Unfortunately, no available slots were found for Dr. {doctor_name} within the next 7 days. "
                                "Please let me know if you'd like to try another doctor."
                            )
                        else:
                            response["answer"] = (
                                f"The next available slot for Dr. {doctor_name} is at "
                                f"{slot_response['available_slot']}. "
                                "Would you like to book this appointment?"
                            )
                    else:
                        response["answer"] = "Please provide a valid doctor name to check for the next available slot."
                elif function_name == "check_if_doc_exist":
                    print("Checking if doctor exists;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;;")
                    parameters = json.loads(tool.function.arguments)
                    doctor_name = parameters.get('doctor_name')
                    if doctor_name:
                        doctor_record = self.connectDB().check_doctor_exists(doctor_name)
                        if doctor_record:
                            response["answer"] = doctor_record
                        else:
                            available_doctors= self.connectDB().fetch_doctors_data()
                            response["answer"] = f"Doctor '{doctor_name}' does not exist in the database. Here are the available doctors: {available_doctors}"


                elif function_name == "validate_appointment_time":
                    print("Validating appointment time...")
                    parameters = json.loads(tool.function.arguments)
                    start_time = parameters.get("start")
                    doctor_name = parameters.get("doctor_name")

                    if start_time and doctor_name:
                        # Call the validate_appointment_time function
                        doctor_record = self.connectDB().check_doctor_exists(doctor_name)
                        if not doctor_record:
                            response["answer"] = f"Doctor '{doctor_name}' does not exist."
                            continue

                        try:
                            appointment_datetime = datetime.strptime(start_time, "%Y-%m-%d %I:%M %p")
                            validation_result = self.validate_appointment_time(appointment_datetime, doctor_record)

                            if "error" in validation_result:
                                response["answer"] = validation_result["error"]
                            else:
                                response["answer"] = (
                                    f"The requested time '{start_time}' is available for booking an appointment with Dr. {doctor_name}. "
                                    "Would you like to proceed with booking?"
                                )

                        except ValueError as e:
                            response["answer"] = f"Invalid date and time format: {str(e)}. Please use 'YYYY-MM-DD hh:mm AM/PM'."

                    else:
                        response["answer"] = "Both 'start_time' and 'doctor_name' are required to validate the appointment time."
                    
        else:
            response["answer"] = completion.choices[0].message.content

        print("Generated Response:", response["answer"])
        bot_answer = response["answer"]
        print("Bot Answer:", bot_answer)
         # Escape curly braces or convert to a string
        if isinstance(bot_answer, str):
            bot_answer_safe = bot_answer.replace("{", "{{").replace("}", "}}")  # Escape curly braces in strings
        else:
            bot_answer_safe = json.dumps(bot_answer)  # Convert non-strings (e.g., dicts) to JSON strings

        # Format the result prompt safely
        result_prompt = self.get_result_prompt(result=bot_answer_safe, today=self.today,user_input=summary[-1].user_message)
        # Generate final response
        completions = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": result_prompt}         
            ]
        )

        final_response = {"answer": completions.choices[0].message.content}
        print("Final Response:::::::::::::::::::::", final_response)
        return final_response

   

    

    def get_chat_history_as_text(self, history, include_last_turn=True, approx_max_tokens=2000, max_messages=7) -> str:
        history_text = ""
        relevant_history = history if include_last_turn else history[:-1]
        relevant_history = relevant_history[-max_messages:]
        
        # Iterate in reverse to preserve the most recent messages at the bottom.
        for h in reversed(relevant_history):
            history_text = (
                """<|im_start|>"""
                + "\n"
                + str(h.user_message)
                + "\n"
                + """<|im_start|>assistant"""
                + "\n"
                + (h.bot_message if h.bot_message is not None else "")
                + "\n"
                + history_text
            )
            # Optionally, you can also check token count here to break early.
            if len(history_text) > approx_max_tokens * 4:
                break
                # print("----------------------------------history----------------------------",history_text)
        return history_text

    
   
    def connectDB(self):
        try:
            appointment_db = OrganizationData("CalenderChatbot.db")
            return appointment_db
        except:
            print("Error connecting to database")

    def validate_appointment_time(self, appointment_datetime, doctor_record):
        """
        Validate that the requested appointment time:
        - Is in the future.
        - Falls within the doctor's working hours.
        - Starts on a valid 30-minute interval.
        - Is not already booked for the given doctor.
        """
        # Check if the time is in the past
        if appointment_datetime <= datetime.now():
            return {"error": "The requested time has already passed. Please select a future time."}
        
        if appointment_datetime > datetime.now() + timedelta(days=15):
            return {"error": "Appointments can only be scheduled within the next 15 days."}
        # Extract working hours
        try:
            work_start = datetime.strptime(doctor_record[3], "%H:%M:%S").time()  # available_start_time
            work_end = datetime.strptime(doctor_record[4], "%H:%M:%S").time()  # available_end_time
        except ValueError:
            return {"error": "Invalid working hours format for the doctor in the database."}

        # Calculate the last valid start time
        latest_possible_start = (datetime.combine(datetime.today(), work_end) - timedelta(minutes=self.event_duration)).time()

        # Validate 30-minute intervals
        if appointment_datetime.minute % 30 != 0:
            return {"error": "Appointments can only be scheduled on 30-minute intervals."}

        # Validate working hours
        appointment_time = appointment_datetime.time()
        if not (work_start <= appointment_time <= latest_possible_start):
            return {
                "error": f"Doctor is available between {work_start.strftime('%I:%M %p')} and "
                        f"{work_end.strftime('%I:%M %p')} (last appointment must start by "
                        f"{latest_possible_start.strftime('%I:%M %p')})."
            }

        # Check if the time slot is already booked
        appointment_db = self.connectDB()
        existing_appointments = appointment_db.fetch_appointments_data()

        for appointment in existing_appointments:
            if appointment[3] == doctor_record[1]:  # Match doctor name in appointments
                existing_start_time = datetime.strptime(appointment[4], "%Y-%m-%d %I:%M %p")  # Start time in appointments
                if existing_start_time == appointment_datetime:
                    # Time slot is already booked, find the next available slot
                    next_slot_response = self.get_next_available_slot(doctor_record[1])  # Use doctor name (doctor_record[1])
                    next_slot_responsee= next_slot_response.get("available_slot")
                    if "error" in next_slot_response:
                        return {
                            "error": f"Time slot {appointment_datetime.strftime('%Y-%m-%d %I:%M %p')} is already booked for Dr. {doctor_record[1]}. No available slots found within the next 7 days."
                        }
                    else:
                        print("going insidee here ***************************************************")
                        return {
                            "error": f"Time slot {appointment_datetime.strftime('%Y-%m-%d %I:%M %p')} is already booked for Dr. {doctor_record[1]}. next slot you can book is {next_slot_responsee}",
                            
                        }

        # If all checks pass, return success
        return {"success": True}

    def create_event_db(self, data):
        """
        Create an appointment in the database if all conditions are met.
        """
        try:
            appointment_db = self.connectDB()
            if not appointment_db:
                return {"error": "Database connection failed."}

            doctor_name = data['doctor_name']
            start_time = data['start']
            description = data.get('description', "No description provided").strip()

            # Check if doctor exists
            doctor_record = appointment_db.check_doctor_exists(doctor_name)
            if not doctor_record:
                return {"error": f"Doctor '{doctor_name}' does not exist."}

            # Convert start_time string to datetime object
            try:
                appointment_datetime = datetime.strptime(start_time, "%Y-%m-%d %I:%M %p")
            except ValueError:
                return {"error": "Invalid date and time format. Use 'YYYY-MM-DD hh:mm AM/PM'."}

            # Validate appointment time
            validation_result = self.validate_appointment_time(appointment_datetime, doctor_record)
            if "error" in validation_result:
                return validation_result

            # Check if the appointment time is already booked
            existing_appointments = appointment_db.fetch_appointments_data()
            for appointment in existing_appointments:
                if appointment[3] == doctor_record[1]:
                    existing_start_time = datetime.strptime(appointment[4], "%Y-%m-%d %I:%M %p")
                    if existing_start_time == appointment_datetime:
                        return {"error": f"Time slot {start_time} is already booked for {doctor_name}"}

            # Insert the appointment
            payload = (data['patient_name'], description, doctor_record[1], start_time)
            appointment_db.insert_appointment_data([payload])
            return {"message": "Appointment successfully created."}

        except Exception as e:
            return {"error": f"Error creating appointment: {str(e)}"}
        
    
    def get_events_db(self):
        try:
            # Connect to the database
            appointment_db = self.connectDB()
            
            # Fetch all appointment data from the database
            appointments = appointment_db.fetch_appointments_data()
            
            # Get the current time
            current_time = datetime.now()
            
            # Filter the data to include only future events (start_time > current_time)
            filtered_appointments = []
            for appointment in appointments:
                # Convert the start_time string to a datetime object
                start_time_str = appointment[4]  # Assuming appointment[4] is the start_time string
                start_time = datetime.strptime(start_time_str, "%Y-%m-%d %I:%M %p")  # Adjusted format
                
                # Check if the event is in the future
                if start_time > current_time:
                    filtered_appointments.append({
                        "doctor_name": appointment[3], 
                        "start_time": start_time_str  # Keep the original string format for consistency
                    })
            
            # Return the filtered results

            return f"Here are the upcoming appointments: {filtered_appointments}"
        except Exception as e:
            # Handle any errors that occur
            return {"error": f"Error fetching events: {str(e)}"}
            
    def get_specialized_doctors(self):
        try:
            appointment_db = self.connectDB()
            result = appointment_db.fetch_doctors_data()
            
            print(result)
            doctors_list = [
            {
                "id": doctor[0],
                "name": doctor[1],
                "specialization": doctor[2],
                "available_start_time": doctor[3],
                "available_end_time": doctor[4],
            }
            for doctor in result        
        ]
            
            
            return doctors_list
        except:
            return None
    
    def get_next_available_slot(self, doctor_name):
        """
        Find the next available slot for a doctor within the next 7 days.
        """
        try:
            appointment_db = self.connectDB()

            # Check if doctor exists and fetch working hours
            doctor_record = appointment_db.check_doctor_exists(doctor_name)
            if not doctor_record:
                return {"error": f"Doctor '{doctor_name}' not found."}

            # Retrieve working hours and validate
            try:
                work_start = datetime.strptime(doctor_record[3], "%H:%M:%S").time()
                work_end = datetime.strptime(doctor_record[4], "%H:%M:%S").time()
            except ValueError:
                return {"error": f"Invalid time format in database for doctor '{doctor_name}'."}

            # Calculate the last valid start time
            event_duration_minutes = self.event_duration
            latest_possible_start = (datetime.combine(datetime.today(), work_end) - timedelta(minutes=event_duration_minutes)).time()

            # Round current time to the next valid interval
            now = datetime.now()
            check_time = now.replace(second=0, microsecond=0)
            check_time += timedelta(minutes=(event_duration_minutes - check_time.minute % event_duration_minutes) % event_duration_minutes)

            # Fetch all existing appointments for the doctor
            existing_appointments = []
            all_appointments = appointment_db.fetch_appointments_data()
            for appt in all_appointments:
                if appt[3] == doctor_record[1]:  # Match doctor name
                    try:
                        appt_time = datetime.strptime(appt[4], "%Y-%m-%d %I:%M %p")
                        if appt_time >= now:
                            existing_appointments.append(appt_time)
                    except ValueError:
                        return {"error": "Invalid appointment time format in the database."}

            # Sort appointments for efficient slot searching
            existing_appointments.sort()

            # Find the next available slot within the next 7 days
            max_days_to_check = 7
            while check_time.date() <= (now + timedelta(days=max_days_to_check)).date():
                # Skip to the next day if out of working hours
                if check_time.time() > latest_possible_start:
                    check_time = (check_time + timedelta(days=1)).replace(hour=work_start.hour, minute=work_start.minute, second=0)
                    continue

                # Ensure check_time starts within working hours
                if check_time.time() < work_start:
                    check_time = check_time.replace(hour=work_start.hour, minute=work_start.minute, second=0)

                # Check if the slot is already taken
                slot_taken = any(
                    abs((appt_time - check_time).total_seconds()) < event_duration_minutes * 60
                    for appt_time in existing_appointments
                )

                if not slot_taken:
                    return {
                        "available_slot": check_time.strftime("%Y-%m-%d %I:%M %p"),
                        "doctor": doctor_record[1],
                        "working_hours": f"{work_start.strftime('%I:%M %p')} - {work_end.strftime('%I:%M %p')}"
                    }

                # Move to the next interval
                check_time += timedelta(minutes=event_duration_minutes)

            return {"error": "No available slots found in the next 7 days."}

        except Exception as e:
            return {"error": f"Error finding available slot: {str(e)}"}


        
    def check_doctor_availability(self, doctor_name, specific_date_time):
        try:
            appointment_db = self.connectDB()

            # Check if doctor exists
            doctor_record = appointment_db.check_doctor_exists(doctor_name)
            if not doctor_record:
                return {"error": f"Doctor '{doctor_name}' does not exist."}

            # Convert requested time to datetime
            try:
                requested_datetime = datetime.strptime(specific_date_time, "%Y-%m-%d %I:%M %p")
            except ValueError:
                return {"error": "Invalid date and time format. Use 'YYYY-MM-DD HH:MM AM/PM'."}

            # Check if requested time is in the future
            if requested_datetime <= datetime.now():
                return {"error": "Requested date and time must be in the future."}

            # Convert working hours to time objects if they're strings
            if isinstance(doctor_record[3], str):
                work_start = datetime.strptime(doctor_record[3], "%H:%M:%S").time()
            else:
                work_start = doctor_record[3]

            if isinstance(doctor_record[4], str):
                work_end = datetime.strptime(doctor_record[4], "%H:%M:%S").time()
            else:
                work_end = doctor_record[4]

            # Check if requested time is within working hours
            if not (work_start <= requested_datetime.time() <= work_end):
                return {
                    "error": f"Doctor '{doctor_name}' is only available between {work_start.strftime('%I:%M %p')} and {work_end.strftime('%I:%M %p')}."
                }

            # Check for existing appointments
            existing_appointments = appointment_db.fetch_appointments_data()
            for appointment in existing_appointments:
                appointment_doctor = appointment[3]
                appointment_time = datetime.strptime(appointment[4], "%Y-%m-%d %I:%M %p")

                if appointment_doctor == doctor_record[1] and appointment_time == requested_datetime:
                    return {"error": f"Time slot {specific_date_time} is already booked for {doctor_name}."}

            return {"available": f"Doctor '{doctor_name}' is available at {specific_date_time}."}

        except Exception as e:
            return {"error": f"Error checking availability: {str(e)}"}
        
    def check_doc_exist(self,doctor_name):
        try:
            appointment_db = self.connectDB()
            result = appointment_db.check_doctor_exists(doctor_name)
            
            print(result)
            
            return result
        except:
            return None
    def map_symptom_to_specialization(self,symptom: str) -> str:
        """
        Maps a given symptom to the corresponding medical specialization.
        Returns the specialization name if found, otherwise returns None.
        """
        print(SYMPTOM_TO_SPECIALIZATION)
        return SYMPTOM_TO_SPECIALIZATION.get(symptom.lower(), None)