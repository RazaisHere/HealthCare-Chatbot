import React, { useState,useEffect } from "react";
import ChatBox from "./components/ChatBox";
import {  Routes, Route, Navigate, useNavigate } from "react-router-dom";
import LoginPage from "./Pages/LoginPage";
import "./App.css";
import ChatBoxFull from "./components/ChatBoxFull";
import Cookies from 'js-cookie'; 
import ViewData from "./components/ViewData";
function App() {
  const [showChat, setShowChat] = useState(false); // Start with the chat box closed
  const [token, setToken] = useState(localStorage.getItem("userToken")); // Start with no token
  console.log("this is my state", showChat);
  const navigate = useNavigate("")
  const width = "100%";
  const logOut = () => {
    localStorage.removeItem("userToken");
    Cookies.remove("UserId") // removing the Cookie from CookieStorage
    setToken(null); // Update the token state to null
  };
  useEffect(()=>{
    const userId=Cookies.get("UserId")
    setToken(localStorage.getItem("userToken"));
    if(userId){
      console.log("Retrieved userId:",userId)
    }
  },)

  return (
    <div className="App min-h-screen" style={{ backgroundColor: '#1c2231' }}>
      <Routes>
        {/* If no token, only show login page
        {!token ? (
          <Route path="/login" element={<LoginPage />} />
        ) : (
          // If token exists, render the chat routes */}
          <>
            <Route path="/" element={<ChatBoxFull logOut={logOut} />} />
            <Route path="/chat" element={<ChatBox  logOut={logOut} />} />
            <Route path="/view_data" element={<ViewData/>}/>
          </>
        {/* )}
        {/* Default route for unknown paths */}
        {/* <Route path="*" element={<Navigate to={token ? "/" : "/login"} />} /> } */}
      </Routes>
    </div>
  );
}

export default App;

{
  /* <h1>Professional Chat Box</h1>
      {showChat && <ChatBox chat={showChat} setChat={setShowChat} />}
      <div>
        <button
          className={`chat-button ${showChat ? "open" : ""}`}
          onClick={() => setShowChat(!showChat)}
        >
          {showChat ? (
            <i className="fas fa-times"></i>  
          ) : (
            <i className="fas fa-comment"></i>  
          )}
        </button>
      </div> */
}
