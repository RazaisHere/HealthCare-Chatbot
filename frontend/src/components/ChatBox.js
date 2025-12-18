//require("dotenv").config();
import React, { useState, useEffect, useRef } from "react";

import image from "../components/image.png";
import colorImage from "../components/color-kit.png";
import loaderGif from "../public/images/loading1.gif";
import { v4 as uuidv4 } from "uuid";
import Cookies from "js-cookie";
import { TextareaAutosize } from "@mui/base/TextareaAutosize";
import { useLocation } from "react-router-dom";
import logo from '../logo.svg';

function ChatBox({logOut}) {
  const [isOpen] = useState(true); // Start with the chat box open
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState("");
  const [userMessage, setUserMessage] = useState("");
  const chatContainerRef = useRef(null);
  const [showChat, setShowChat] = useState(true); // Start with the chat box closed
  const inputRef = useRef(null);
  const [isTextEmpty, setIsTextEmpty] = useState(true);
  const [isLoading, setIsLoading] = useState(false); // Add isLoading state
  const [path, setPath] = useState("/");
  let SessionId = "";
  const maxRows = 4;

  const location = useLocation();
  //const isChatPath = location.pathname === '/chat';

  useEffect(() => {
    // Access the pathname from the location
    const currentPath = location.pathname;
    console.log("Current route:", currentPath);
    setPath(currentPath);
    // Example: Redirect to a different route based on the current path
    if (currentPath === "/chat") {
      // Do something specific for the "/chat" route
    } else {
      // Do something specific for other routes
    }
  }, [location.pathname]);

  console.log("here is path", path);
  useEffect(() => {
    if (userMessage) {
      setMessages([...messages, ...userMessage]);
    }
  }, [userMessage]);
  useEffect(() => {
    if (isOpen && messages.length === 0) {
      // When the chat is open and messages array is empty, add the welcome message
      setMessages([{ text: "Welcome to the chat!", user: "support" }]);
    }
  }, [isOpen, messages]);
  //Cookies code started here
  useEffect(() => {
    let existingCookie = Cookies.get("UserId"); //////// Storing the user id in Session id
    // Check if the cookie already exists
    if (existingCookie) {
      SessionId = existingCookie;
      console.log("Session Id ",SessionId)
    } else {
      const randomId = uuidv4();
      Cookies.set("SessionCookie", randomId, { expires: 30 });
      existingCookie = randomId;
    }
  }, []);
  const handleTextareaInput = (e) => {
    const textarea = e.target;
    const characterCount = textarea.value.length;

    const maxCharactersPerRow = 80; // Adjust this based on your design

    const rows = Math.ceil(characterCount / maxCharactersPerRow);

    if (rows > 4) {
      textarea.rows = 4; // Limit the number of visible rows to 4
      textarea.style.overflowY = "scroll"; // Enable vertical scrolling
    } else {
      textarea.rows = rows; // Expand the textarea based on character count
      textarea.style.overflowY = "hidden"; // Disable vertical scrolling
    }

    // Update the state with the new message
    setNewMessage(textarea.value);
  };

  // Cookies code ended here
  const handleSendMessage = async () => {
    console.log(messages);
    if (messages.length === 0) {
      setUserMessage([{ text: "Welcome to the chat!", user: "support" }]);
    }
    if (newMessage.trim() !== "") {
      setIsLoading(true);
      SessionId = Cookies.get("SessionCookie");
      // Add the user message to messages
      setMessages([...messages, { text: newMessage, user: "user" }]);
      const apiUrl = process.env.REACT_APP_CHAT_BOX_API_URL;
      const requestBody = {
        question: newMessage,
        CookiesId: SessionId,
      };
      setNewMessage("");
      // Make the API call using mockApiCall
      try {
        const response = await fetch(apiUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(requestBody),
        });
        console.log(response);

        if (response.ok) {
          //const responseData = await mockApiCall(newMessage);
          const responseData = await response.json();
          // Check if the responseData contains files
          if (responseData.answer) {
            // Construct a message that includes the answer with HTML content
            const supportMessage = {
              text: (
                <div
                  dangerouslySetInnerHTML={{ __html: responseData.answer }}
                  style={{}}
                />
              ),
              user: "support",
            };

            setUserMessage([supportMessage]);
          } else {
            // If there are no files, just add the text response as a support message
            setUserMessage([{ text: responseData.answer, user: "support" }]);
          }
        } else {
          console.error("Error Response:", response);
          setUserMessage([
            {
              text: "I encountered an error while processing your request.",
              user: "support",
            },
          ]);
        }
      } catch (error) {
        console.error("Error parsing JSON:", error);
        setUserMessage([
          {
            text: "An error occurred while processing the response.",
            user: "support",
          },
        ]);
      } finally {
        setIsLoading(false);
      }
      // Clear the input field
      setNewMessage("");
    }
  };
  ///testing

  ///testing
  // Update the isTextEmpty state based on the text field value
  useEffect(() => {
    setIsTextEmpty(newMessage.trim() === "");
  }, [newMessage]);

  // Scroll to the bottom of the chat container whenever new messages are added
  useEffect(() => {
    if (chatContainerRef.current) {
      chatContainerRef.current.scrollTop =
        chatContainerRef.current.scrollHeight;
    }
  }, [messages]);

 

  return (
    <div className={`chat-container ${isOpen ? "open" : ""}`}>
      
      <div className="flex flex-col items-center justify-center">
        <div className="w-[50 %]  ">
          <h1 className="text-center">User Details</h1>
            
        </div>
          <div className="w-full flex justify-end p-5 ">

            <button onClick={logOut} className="w-[100px] rounded-md bg-black text-white px-2 py-2 ">
              Log Out
            </button>
          </div>

        {showChat && (
          <div className="fixed bottom-[80px] right-[20px] w-[350px] h-[500px] sm:w-[360px] sm:h-[560px] border border-1 border-y-gray-200 bg-[#ebf0f3] rounded-2xl shadow-md transition ease-in-out duration-300 flex flex-col">
            
            {/* Header with logo */}
            <div className="relative bg-[#74bafc] text-white flex items-center justify-between p-2 py-3 rounded-t-lg h-[100px]">
              <img
                src={logo}
                alt="Logo"
                className="absolute top-1/2 left-2 transform -translate-y-1/2 w-[157px] h-[32px]"
              />
              <div className="absolute top-[30px] right-[10px] text-[15px]">Ask me anything</div>
              <div
                className="absolute top-[4px] right-[10px] cursor-pointer"
                onClick={() => setShowChat(!showChat)}
              >
                <i className="fas fa-times"></i> {/* Close icon */}
              </div>
            </div>
  
            {/* Messages container */}
            <div className="p-[10px] flex-grow ml-2 overflow-y-auto w-[325px] h-[867px] flex flex-col" ref={chatContainerRef}>
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`p-[10px] rounded mb-[10px] max-w-[82%] inline-block break-words
                    ${message.user === "user" ? "bg-black  ml-auto mr-[5px] py-[8px] px-[17px] rounded-b-3xl rounded-l-3xl text-white  inline-block" 
                      : "bg-white rounded-b-3xl rounded-r-3xl text-[#333] mr-auto ml-[10px] px-[12px] py-[8px]  inline-block"}`}
                >
                  {message.text}
                </div>
              ))}
              {isLoading && (
                <div className="p-[10px] mb-[10px] max-w-[70%] inline-block break-words bg-white text-[#333] mr-auto ml-[10px] py-[8px] px-[12px] rounded-b-3xl rounded-r-3xl text-[16px]">
                  <img
                    src={loaderGif}
                    alt="Loading..."
                    className="w-[25px] flex"
                  />
                </div>
              )}
            </div>
  
            {/* Input area */}
            {isOpen && (
              <div className="flex p-[10px] border-t-[#ccc] border-[1px] rounded-bl-lg rounded-br-lg">
                <TextareaAutosize
                  maxRows={maxRows}
                  className="text-[16px] w-[300px] max-h-[80px] p-[5px] border-0 rounded-md overflow-y-auto outline-none resize-none whitespace-pre-wrap break-words"
                  aria-label="Demo input"
                  placeholder="Type your message..."
                  value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                />
                {isTextEmpty ? (
                  <img
                    src={image}
                    alt="Send"
                    className="h-[24px] mt-0 ml-[10px] transform -rotate-[45deg]"
                  />
                ) : (
                  <img
                    src={colorImage}
                    alt="Send"
                    className="h-[24px] mt-0 ml-[10px] transform -rotate-[45deg]"
                    onClick={handleSendMessage}
                  />
                )}
              </div>
            )}
          </div>
        )}
  
        {/* Button to open/close chat */}
        <button
          className={`fixed bottom-[10px] right-[20px] bg-black text-white border-none rounded-full w-[50px] h-[50px] flex items-center justify-center text-[20px] cursor-pointer transition-colors duration-300 ${showChat && path !== "/chat" ? "open" : ""}`}
          onClick={() => setShowChat(!showChat)}
          style={{ display: path === "/chat" ? "block" : "none" }}
        >
          {showChat && path !== "/" ? (
            <i className="fas fa-times"></i> /* Close icon */
          ) : (
            <i className="fas fa-comment"></i> /* Chat icon */
          )}
        </button>
      </div>
    </div>
  );
  
}

// function mockApiCall(newMessage) {
//   return new Promise((resolve) => {
//     setTimeout(() => {
//       resolve({
//         answer:
//           "Customize the widget  of the widget and the avatar it will use. Of course, feel free to change the styles the widget will have in the CSSCustomize the widget to match your app design! You can add both props to manage the title of the widget and the avatar it will use. Of course, feel free to change the styles the widget will have in the CSS",
//         references: [
//           {
//             filename: "UserData1.pdf",
//             Url: "http://example.com/userdata1.pdf",
//           },
//           {
//             filename: "UserData2.docx",
//             Url: "http://example.com/userdata2.docx",
//           },
//         ],
//       });
//     }, 1000); // Simulate a 1-second delay to mimic API response time
//   });
// }

export default ChatBox;
