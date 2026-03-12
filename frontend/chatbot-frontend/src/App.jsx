import React, { useState } from "react";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([
    { sender: "bot", text: "Hello 👋, I am your Health Assistant!" },
  ]);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;

    // Add user message
    const newMessages = [...messages, { sender: "user", text: input }];
    setMessages(newMessages);
    setInput("");

    // Show typing bubble
    setTyping(true);

    try {
      const res = await fetch("http://localhost:5005/webhooks/rest/webhook", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender: "user", message: input }),
      });

      const data = await res.json();

      setTyping(false);

      if (data && data.length > 0) {
        data.forEach((msg) => {
          if (msg.text) {
            newMessages.push({ sender: "bot", text: msg.text });
          }
        });
      } else {
        newMessages.push({ sender: "bot", text: "⚠️ No response from server." });
      }
    } catch (err) {
      setTyping(false);
      newMessages.push({ sender: "bot", text: "❌ Error: " + err.message });
    }

    setMessages([...newMessages]);
  };

  return (
    <div className="chat-container">
      <div className="chat-header">💬 Health Chatbot</div>
      <div className="chat-box">
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`chat-message ${msg.sender === "user" ? "user" : "bot"}`}
          >
            {msg.text}
          </div>
        ))}
        {typing && <div className="typing-bubble">Typing...</div>}
      </div>
      <div className="chat-input">
        <input
          type="text"
          placeholder="Type your message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && sendMessage()}
        />
        <button onClick={sendMessage}>➤</button>
      </div>
    </div>
  );
}

export default App;
