
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import "./App.css";

function App() {
  const [messages, setMessages] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!query.trim() || loading) return;

    const userMessage = query.trim();

    setMessages((prev) => [
      ...prev,
      { role: "user", content: userMessage }
    ]);

    setQuery("");
    setLoading(true);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ query: userMessage })
      });

      if (!response.ok) {
        throw new Error("Failed to get response from server");
      }

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer }
      ]);

    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Something went wrong. Please check whether the backend is running."
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="app">

      <aside className="sidebar">
        <h2>Sahakar Sahayak</h2>

        <button
          className="new-chat"
          onClick={() => setMessages([])}
        >
          + New chat
        </button>

        <div className="sidebar-bottom">
          <p>Multilingual Cooperative Assistant</p>
        </div>
      </aside>

      <main className="main">

        <header className="navbar">
          <h3>Sahakar Sahayak AI</h3>
        </header>

        <section className="chat-area">

          {messages.length === 0 ? (
            <div className="welcome">
              <h1>How can I help you?</h1>
              <p>
                Ask anything about cooperative societies,
                government schemes and cooperative laws.
              </p>
            </div>
          ) : (
            <div className="messages">
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`message ${message.role}`}
                >
                  {message.role === "assistant" ? (
                    <ReactMarkdown>
                      {message.content}
                    </ReactMarkdown>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>
              ))}

              {loading && (
                <div className="message assistant loading">
                  Thinking...
                </div>
              )}
            </div>
          )}

        </section>

        <div className="input-container">
          <div className="input-box">
            <textarea
              placeholder="Ask Sahakar Sahayak anything..."
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={handleKeyDown}
              rows="1"
            />

            <button
              onClick={sendMessage}
              disabled={!query.trim() || loading}
              aria-label="Send message"
            >
              ↑
            </button>
          </div>

          <p className="disclaimer">
            Sahakar Sahayak AI can make mistakes. Verify important information.
          </p>
        </div>

      </main>
    </div>
  );
}

export default App;
