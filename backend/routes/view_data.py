from flask import Blueprint,request,jsonify
from config.AppointmentDB import OrganizationData
view_data = Blueprint('view_data', __name__)
@view_data.route('/api/view_data', methods=['GET'])
def viewdata():
    try:
        db = OrganizationData("CalenderChatbot.db")
        

        doctors_data = db.fetch_doctors_data()
        appointments_data = db.fetch_appointments_data()
       
        formatted_doctors = [
                {
                    "id": doctor[0],
                    "name": doctor[1],
                    "specialization": doctor[2],
                    "available_start_time": doctor[3],
                    "available_end_time": doctor[4]
                }
                for doctor in doctors_data
            ]
        formatted_appointments = [
            {
                    "id": appointment[0],
                    "patient_name": appointment[1],
                    "description": appointment[2],
                    "doctor_name": appointment[3],
                    "start_time": appointment[4]
                }
                for appointment in appointments_data
        ]
        response = {
                "doctors": formatted_doctors,
                "appointments": formatted_appointments
            }
        db.close_connection()
        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500