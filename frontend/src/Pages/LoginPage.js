import React, { useState } from 'react'
import axios from 'axios'
import { Navigate, useNavigate } from 'react-router-dom';
import Cookies from 'js-cookie'; 
function LoginPage() {


    const [email,setEmail]=useState("")
    const [password,setPassword]=useState("")
    const navigate =useNavigate("")
    function handleSubmit(e) {
        e.preventDefault(); // Prevent the default form submission
        async function login() {
            try {
                const response = await axios.post("http://localhost:5000/api/login", { email, password });
                if (response.status === 200) {
                    const { token, user } = response.data; // Destructure token and user from the response
                    const { id: userId, email: userEmail, username } = user; // Destructure required user data
                    console.log("user id:",userId,"Email:",email,"username: ",username)
                    // Store the token in localStorage
                    localStorage.setItem("userToken", token);
                    
                    // Store username and email in localStorage
                    if (username) {
                        localStorage.setItem("username", username);
                    }
                    if (userEmail) {
                        localStorage.setItem("userEmail", userEmail);
                    }
            
                    // Store the userId in a cookie
                    Cookies.set("UserId", userId, { expires: 30 });
            
                    // Log for debugging (optional)
                    console.log("User ID:", userId);
                    console.log("Email:", userEmail);
                    console.log("Username:", username);
            
                    // Navigate to the home page after successful login
                    navigate("/");
                }
            } catch (error) {
                // Handle any errors
                console.error("Error occurred:", error.response?.data?.message || error.message);
                alert(error.response?.data?.message || "An error occurred during login");
            }
            
        }
        login();
    }
    
  return (
    <div className='min-h-screen flex items-center justify-center w-ful'>
        <div className='bg-white shadow-xl rounded-lg px-8 py-6 max-w-md border-gray-200 border '>
            <h1 className='text-2xl font-bold mb-4 '>Login</h1>
            <form onSubmit={handleSubmit} >
                <div  className='mb-3 min-w-72'>
                    <p className='text-sm font-medium text-gray-700 mb-2'>Email Address</p>
                    <input value={email} onChange={(e)=>setEmail(e.target.value)} placeholder='your@example.com' type="text"  className='rounded-md w-full px-3 py-2 border border-gray-300 outline-none placeholder:text-sm' />
                </div>
                <div  className='mb-3 min-w-72'>
                    <p className='text-sm font-medium text-gray-700 mb-2'>Password</p>
                    <input value={password} onChange={(e)=>setPassword(e.target.value)} placeholder='Enter Password' type="password" className='rounded-md w-full px-3 py-2 border border-gray-300 outline-none placeholder:text-sm' />
                </div>
                <button className='w-full mt-2 py-2 px-4 rounded-md  bg-black text-white' type='submit'>Login</button>
            </form>
        </div>
    </div>
  )
}

export default LoginPage 