import React, { useState, useEffect } from "react";
import axios from "axios";

function ViewData() {
  const [doctors, setDoctors] = useState([]);
  const [appointments, setAppointments] = useState([]);

  const getData = async () => {
    try {
      const response = await axios.get("http://localhost:5000/api/view_data");
      const { doctors, appointments } = response.data;
      
      // Update state with fetched data
      setDoctors(doctors);
      setAppointments(appointments);
      console.log("working")
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };
  useEffect(() => {
    getData();

  
    const interval = setInterval(() => {
      getData();
      console.log("Data refreshed");
    }, 10000);

    return () => clearInterval(interval);
  }, []);


  return (
    <div className="flex flex-col gap-4 p-4 justify-center items-center">
      {/* Doctors Table */}
      <div className="bg-white w-[80%] shadow-md rounded-md p-4">
        <h2 className="text-lg font-semibold text-center mb-4">Doctors</h2>
        <table className="table-auto w-full border-collapse border border-gray-300">
          <thead>
            <tr className="bg-gray-100">
              <th className="border border-gray-300 px-4 py-2 text-left">Doctor Name</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Specialization</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Available Start</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Available End</th>
            </tr>
          </thead>
          <tbody>
            {doctors.map((doctor) => (
              <tr key={doctor.id} className="even:bg-gray-50">
                <td className="border border-gray-300 px-4 py-2">{doctor.name}</td>
                <td className="border border-gray-300 px-4 py-2">{doctor.specialization}</td>
                <td className="border border-gray-300 px-4 py-2">{doctor.available_start_time}</td>
                <td className="border border-gray-300 px-4 py-2">{doctor.available_end_time}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Appointments Table */}
      <div className="bg-white shadow-md rounded-md w-[80%] p-4">
        <h2 className="text-lg font-semibold text-center mb-4">Appointments</h2>
        <table className="table-auto w-full border-collapse border border-gray-300">
          <thead>
            <tr className="bg-gray-100">
              <th className="border border-gray-300 px-4 py-2 text-left">Patient Name</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Reason</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Doctor Name</th>
              <th className="border border-gray-300 px-4 py-2 text-left">Appointment Time</th>
            </tr>
          </thead>
          <tbody>
            {appointments.map((appointment) => (
              <tr key={appointment.id} className="even:bg-gray-50">
                <td className="border border-gray-300 px-4 py-2">{appointment.patient_name}</td>
                <td className="border border-gray-300 px-4 py-2">{appointment.description}</td>
                <td className="border border-gray-300 px-4 py-2">{appointment.doctor_name}</td>
                <td className="border border-gray-300 px-4 py-2">{appointment.start_time}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default ViewData;
