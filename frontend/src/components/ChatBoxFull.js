//require("dotenv").config();
import React, { useState, useEffect, useRef } from "react";

import image from "../components/image.png";
import SupportBot from '../images/supportBot.png';
import user from '../images/user.png'
import colorImage from "../components/colorkit.png";
import loaderGif from "../public/images/827.gif";
import { v4 as uuidv4 } from "uuid";
import Cookies from "js-cookie";
import { TextareaAutosize } from "@mui/base/TextareaAutosize";
import { useLocation } from "react-router-dom";
function ChatBoxFull({ logOut }) {
  const [isOpen] = useState(true); // Start with the chat box open
  const [messages, setMessages] = useState([]);
  const [newMessage, setNewMessage] = useState("");
  const chatEndRef = useRef(null);
  const [userMessage, setUserMessage] = useState("");
  const chatContainerRef = useRef(null);
  const [showChat, setShowChat] = useState(true); // Start with the chat box closed
  const inputRef = useRef(null);
  const sendButtonRef = useRef(null);
  const [isTextEmpty, setIsTextEmpty] = useState(true);
  const [isLoading, setIsLoading] = useState(false); // Add isLoading state
  const [path, setPath] = useState("/");
  const [username, setUsername] = useState("User"); // Default username
  let SessionId = "";
  const maxRows = 4;
  const formatText = (rawText) => {
    // Replace **bold** with <strong> tags
    let formattedText = rawText.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");

    // Replace \n with <br/> for line breaks
    formattedText = formattedText.replace(/\n/g, "<br/>");

    return formattedText;
  };
  const scrollToBottom = () => {
    if (chatEndRef.current) {
      chatEndRef.current.scrollIntoView({ behavior: "smooth" });
    }
  };


  useEffect(() => {
    // Scroll to the bottom whenever the messages change
    scrollToBottom();
  }, [messages]);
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
      setMessages([{ text: "Hello! I'm your AI Medical Assistant. How can I help you today?", user: "support" }]);
    }
  }, [isOpen, messages]);
  //Cookies code started here
  useEffect(() => {
    // Check if the cookie already exists
    let existingCookie = Cookies.get("SessionCookie");
    if (existingCookie) {
      SessionId = existingCookie;
    } else {
      const randomId = uuidv4();
      Cookies.set("SessionCookie", randomId, { expires: 30 });
      existingCookie = randomId;
    }
    
    // Get username from localStorage or use default
    const storedUsername = localStorage.getItem("username");
    if (storedUsername) {
      setUsername(storedUsername);
    } else {
      // Try to get from email or use default
      const userEmail = localStorage.getItem("userEmail");
      if (userEmail) {
        setUsername(userEmail.split("@")[0]);
      }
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
      setUserMessage([{ text: "Hello! I'm your AI Medical Assistant. How can I help you today?", user: "support" }]);
    }
    if (newMessage.trim() !== "") {
      setIsLoading(true);
      SessionId = Cookies.get("SessionCookie");
      // Add the user message to messages
      setMessages([...messages, { text: newMessage, user: "user" }]);
      const apiUrl = "https://docapi.estratcom.com/api/docs/chat";
      console.log("hello world")
      console.log(apiUrl)
      const requestBody = {
        question: newMessage,
        CookiesId: SessionId,
        overrides: {
          references: false
        }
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
                <div style={{}}>
                  <div
                    dangerouslySetInnerHTML={{ __html: formatText(responseData.answer) }}
                  />
                </div>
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
      // setNewMessage("");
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

  // Handle mobile keyboard visibility and viewport changes
  useEffect(() => {
    const handleViewportChange = () => {
      // Ensure send button stays visible when keyboard opens
      if (sendButtonRef.current && window.innerWidth < 768) {
        sendButtonRef.current.style.visibility = 'visible';
        sendButtonRef.current.style.opacity = isTextEmpty ? '0.4' : '1';
        sendButtonRef.current.style.display = 'flex';
      }
      
      // Adjust chat container when keyboard opens/closes
      if (chatContainerRef.current) {
        const viewportHeight = window.visualViewport?.height || window.innerHeight;
        const isKeyboardOpen = viewportHeight < window.innerHeight * 0.75;
        
        if (isKeyboardOpen && inputRef.current) {
          // Scroll chat to bottom to keep context
          setTimeout(() => {
            chatContainerRef.current.scrollTop = 
              chatContainerRef.current.scrollHeight;
          }, 100);
        }
      }
    };

    // Use visualViewport API for better mobile keyboard handling
    if (window.visualViewport) {
      window.visualViewport.addEventListener('resize', handleViewportChange);
      window.visualViewport.addEventListener('scroll', handleViewportChange);
    } else {
      // Fallback for browsers without visualViewport support
      window.addEventListener('resize', handleViewportChange);
    }

    return () => {
      if (window.visualViewport) {
        window.visualViewport.removeEventListener('resize', handleViewportChange);
        window.visualViewport.removeEventListener('scroll', handleViewportChange);
      } else {
        window.removeEventListener('resize', handleViewportChange);
      }
    };
  }, [isTextEmpty]);

  return (
    <div className={`chat-container ${isOpen ? "open" : ""}`}>
      <div className="h-screen w-full overflow-hidden" style={{ backgroundColor: '#1c2231', height: '100dvh' }}>
        {showChat && (
          <div className="fixed top-0 left-0 w-full h-full flex flex-col shadow-2xl" style={{ backgroundColor: '#1c2231', height: '100dvh' }}>

            {/* Modern Chat Header with Dark Theme */}
            <div className="text-white flex items-center justify-between p-3 sm:p-4 px-3 sm:px-6 shadow-xl border-b flex-shrink-0" style={{ backgroundColor: '#1c2231', borderColor: '#2a3441' }}>
              <div className="flex items-center min-w-0 flex-1">
                <img 
                  src="/img/image.png" 
                  alt="Medical Healthcare Logo" 
                  className="h-12 sm:h-16 md:h-20 w-auto mr-2 sm:mr-4 flex-shrink-0"
                />
                <div className="min-w-0">
                  <h1 className="text-base sm:text-lg md:text-xl font-bold tracking-tight truncate">Medical Assistant</h1>
                  <p className="text-xs text-gray-400 mt-0.5 hidden sm:block">AI-Powered Healthcare Support</p>
                </div>
              </div>
              <button onClick={() => setShowChat(!showChat)} hidden />
              <div className="ml-2 sm:ml-auto flex items-center space-x-2 sm:space-x-3 flex-shrink-0">
                <div className="flex items-center space-x-1 sm:space-x-2 bg-gray-800/50 px-2 sm:px-4 py-1.5 sm:py-2 rounded-lg">
                  <div className="h-7 w-7 sm:h-8 sm:w-8 rounded-full bg-gradient-to-br from-emerald-500 to-emerald-600 flex items-center justify-center shadow-md flex-shrink-0">
                    <svg className="w-4 h-4 sm:w-5 sm:h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                  </div>
                  <span className="text-xs sm:text-sm font-medium text-gray-200 hidden sm:inline">{username}</span>
                </div>
              </div>
            </div>

            {/* Modern Scrollable Chat Section */}
            <div className="flex-1 overflow-hidden flex flex-col min-h-0" style={{ backgroundColor: '#252b3a' }}>
              <div
                className="flex-1 w-full px-3 sm:px-6 md:px-12 lg:px-16 pt-4 sm:pt-6 md:pt-8 pb-4 flex flex-col space-y-4 sm:space-y-5 overflow-y-auto scrollbar-hide overscroll-contain"
                ref={chatContainerRef}
                style={{ WebkitOverflowScrolling: 'touch' }}
              >
                {/* Chat Messages */}
                {messages.map((message, index) => (
                  <div key={index} className="flex justify-between animate-fade-in">
                    {message.user === "user" ? (
                      <div className="text-right flex flex-col items-end ml-auto relative w-full max-w-[85%] sm:max-w-[75%] md:max-w-[70%]">
                        <div className="flex items-center gap-2 mb-1.5 sm:mb-2">
                          <p className="font-semibold text-gray-300 text-xs sm:text-sm">You</p>
                          <div className="h-8 w-8 sm:h-10 sm:w-10 rounded-full bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center shadow-lg ring-2 ring-[#252b3a] flex-shrink-0">
                            <img src={user} alt="User" className="h-6 w-6 sm:h-8 sm:w-8 rounded-full object-cover" />
                          </div>
                        </div>
                        <div className="bg-gradient-to-br from-blue-500 to-blue-600 text-white py-2 sm:py-3 px-4 sm:px-5 rounded-2xl rounded-tr-sm shadow-lg hover:shadow-xl transition-shadow duration-200">
                          <div className="text-xs sm:text-sm leading-relaxed">{message.text}</div>
                        </div>
                      </div>
                    ) : (
                      <div className="flex flex-col items-start relative w-full max-w-[85%] sm:max-w-[75%] md:max-w-[70%]">
                        <div className="flex items-center gap-2 mb-1.5 sm:mb-2">
                          <div className="h-8 w-8 sm:h-10 sm:w-10 rounded-full bg-gradient-to-br from-emerald-500 to-emerald-600 flex items-center justify-center shadow-lg ring-2 ring-[#252b3a] flex-shrink-0">
                            <img src={SupportBot} alt="AI Assistant" className="h-6 w-6 sm:h-10 sm:w-10 rounded-full object-cover" />
                          </div>
                          <p className="font-semibold text-gray-300 text-xs sm:text-sm">AI Assistant</p>
                        </div>
                        <div className="bg-gray-800 text-gray-100 p-3 sm:p-4 rounded-2xl rounded-tl-sm shadow-md hover:shadow-lg transition-all duration-200 border border-gray-700">
                          <div className="text-xs sm:text-sm leading-relaxed">{message.text}</div>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
                <div ref={chatEndRef}></div>

                {/* Modern Loader Section */}
                {isLoading && (
                  <div className="flex flex-col items-start relative w-full max-w-[85%] sm:max-w-[75%] md:max-w-[70%] animate-fade-in">
                    <div className="flex items-center gap-2 mb-1.5 sm:mb-2">
                      <div className="h-8 w-8 sm:h-10 sm:w-10 rounded-full bg-gradient-to-br from-emerald-500 to-emerald-600 flex items-center justify-center shadow-lg ring-2 ring-[#252b3a] flex-shrink-0">
                        <img src={SupportBot} alt="AI Assistant" className="h-6 w-6 sm:h-10 sm:w-10 rounded-full object-cover" />
                      </div>
                      <p className="font-semibold text-gray-300 text-xs sm:text-sm">AI Assistant</p>
                    </div>
                    <div className="p-3 sm:p-4 rounded-2xl rounded-tl-sm mb-2 break-words inline-block bg-gray-800 shadow-md border border-gray-700">
                      <div className="flex items-center space-x-2">
                        <div className="flex space-x-1">
                          <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                          <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                          <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Modern Input Section */}
            {isOpen && (
              <div 
                className="flex justify-center items-center p-3 sm:p-4 border-t shadow-lg flex-shrink-0 safe-area-bottom input-container" 
                style={{ 
                  backgroundColor: '#252b3a', 
                  borderColor: '#2a3441',
                  paddingBottom: 'max(12px, env(safe-area-inset-bottom))',
                  position: 'relative',
                  zIndex: 100
                }}
              >
                <div className="w-full max-w-4xl relative px-2 sm:px-0">
                  <div className="relative flex items-end">
                    <TextareaAutosize
                      ref={inputRef}
                      maxRows={maxRows}
                      className="w-full px-4 sm:px-5 py-3 sm:py-4 pr-12 sm:pr-14 border-2 border-gray-700 rounded-2xl shadow-sm resize-none focus:outline-none bg-gray-800 focus:bg-gray-800 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-500/30 transition-all duration-200 text-gray-100 placeholder-gray-400 text-sm sm:text-base"
                      aria-label="Chat input"
                      placeholder="Type your message here..."
                      value={newMessage}
                      onChange={(e) => setNewMessage(e.target.value)}
                      onFocus={(e) => {
                        // Handle mobile keyboard - ensure input and button stay visible
                        const isMobile = window.innerWidth < 768;
                        
                        if (isMobile) {
                          // Ensure button is visible
                          if (sendButtonRef.current) {
                            sendButtonRef.current.style.visibility = 'visible';
                            sendButtonRef.current.style.opacity = isTextEmpty ? '0.4' : '1';
                            sendButtonRef.current.style.display = 'flex';
                          }
                          
                          // Scroll chat to bottom to keep context
                          setTimeout(() => {
                            if (chatContainerRef.current) {
                              chatContainerRef.current.scrollTop = 
                                chatContainerRef.current.scrollHeight;
                            }
                          }, 150);
                          
                          // Monitor viewport changes to keep button visible
                          const ensureButtonVisible = () => {
                            if (sendButtonRef.current) {
                              sendButtonRef.current.style.visibility = 'visible';
                              sendButtonRef.current.style.opacity = isTextEmpty ? '0.4' : '1';
                            }
                          };
                          
                          if (window.visualViewport) {
                            window.visualViewport.addEventListener('resize', ensureButtonVisible);
                            setTimeout(() => {
                              window.visualViewport?.removeEventListener('resize', ensureButtonVisible);
                            }, 2000);
                          }
                        }
                      }}
                      onBlur={() => {
                        // Clean up on blur
                        if (sendButtonRef.current && window.innerWidth < 768) {
                          sendButtonRef.current.style.visibility = 'visible';
                        }
                      }}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" && !e.shiftKey) {
                          e.preventDefault();
                          handleSendMessage();
                        }
                      }}
                    />
                    <button
                      ref={sendButtonRef}
                      onClick={!isTextEmpty ? handleSendMessage : null}
                      disabled={isTextEmpty}
                      className={`absolute right-2 sm:right-3 bottom-2 sm:bottom-3 p-1.5 sm:p-2 rounded-xl transition-all duration-200 z-20 ${
                        isTextEmpty
                          ? "cursor-not-allowed opacity-40 bg-gray-700"
                          : "cursor-pointer bg-gradient-to-br from-emerald-500 to-emerald-600 hover:from-emerald-600 hover:to-emerald-700 shadow-md hover:shadow-lg transform hover:scale-105"
                      }`}
                      style={{ 
                        position: 'absolute',
                        pointerEvents: isTextEmpty ? 'none' : 'auto',
                        visibility: 'visible',
                        opacity: isTextEmpty ? 0.4 : 1
                      }}
                    >
                      <svg
                        className="w-4 h-4 sm:w-5 sm:h-5 text-white"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
                        />
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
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

export default ChatBoxFull;
