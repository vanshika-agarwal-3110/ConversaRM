import { useState } from "react";
import "./App.css";

function App() {
  const [name, setName] = useState("");
  const [phone, setPhone] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [inputMessage, setInputMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [insight, setInsight] = useState(null);
  const [isTyping, setIsTyping] = useState(false);
  const startVoiceInput = () => {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    alert("Voice input is not supported in this browser.");
    return;
  }

  const recognition = new SpeechRecognition();

  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.continuous = false;

  recognition.onresult = (event) => {
    const voiceText = event.results[0][0].transcript;
    setInputMessage(voiceText);
  };

  recognition.onerror = (event) => {
    console.error("Voice error:", event.error);
  };

  recognition.start();
};

  const startCall = async () => {
    if (!name.trim()) return;

    setSubmitted(true);
    setIsTyping(true);

    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
      lead_id: phone || name || "lead_1",
      lead_name: name || "User",
      message: "Hello, I want to know about Rupeezy partner program",
      }),
    });

    const data = await response.json();

    setTimeout(() => {
      setMessages([{ sender: "RM", text: data.reply }]);
      setInsight(data);
      setIsTyping(false);
    }, 700);
  };

  const sendMessage = async () => {
    if (!inputMessage.trim()) return;

    const finalMessage = inputMessage;

    setMessages((prev) => [...prev, { sender: "You", text: finalMessage }]);
    setInputMessage("");
    setIsTyping(true);

    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
     body: JSON.stringify({
    lead_id: phone || name || "lead_1",
    lead_name: name || "User",
    message: finalMessage,  
      }),
    });

    const data = await response.json();

    setTimeout(() => {
      setMessages((prev) => [...prev, { sender: "RM", text: data.reply }]);
      setInsight(data);
      setIsTyping(false);
    }, 700);
  };

  return (
    <div className="page">
      <header className="top-header">
        <div className="header-content">
          <h1>ConversaRM</h1>
          <p>AI Voice Agent for Partner Lead Conversion</p>
        </div>
      </header>

      <div className="dashboard-row">
        <div className="metric-card">
          <h3>Total Leads</h3>
          <p>{insight?.funnel?.total_leads || 0}</p>
        </div>
        <div className="metric-card">
          <h3>Contacted</h3>
          <p>{insight?.funnel?.contacted || 0}</p>
        </div>
        <div className="metric-card hot">
          <h3>Hot</h3>
          <p>{insight?.funnel?.hot || 0}</p>
        </div>
        <div className="metric-card warm">
          <h3>Warm</h3>
          <p>{insight?.funnel?.warm || 0}</p>
        </div>
        <div className="metric-card cold">
          <h3>Cold</h3>
          <p>{insight?.funnel?.cold || 0}</p>
        </div>
      </div>

      <div className="main-container">
        <section className="chat-section">
          <div className="section-title">
            <h2>Lead Conversation</h2>
          </div>

          {!submitted && (
            <div className="lead-form">
              <input
                className="name-input"
                placeholder="Lead Name"
                value={name}
                onChange={(e) => setName(e.target.value)}
              />

              <input
                className="name-input"
                placeholder="Phone Number"
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
              />

              <button className="start-btn" onClick={startCall}>
                Submit Lead & Start AI Call
              </button>
            </div>
          )}

          <div className="chat-box">
            {messages.length === 0 ? (
              <div className="empty-state">
                <h3>Lead Form Waiting</h3>
                <p>Submit lead details to let AI RM contact the lead first.</p>
              </div>
            ) : (
              messages.map((msg, index) => (
                <div
                  key={index}
                  className={`chat-row ${
                    msg.sender === "You" ? "chat-right" : "chat-left"
                  }`}
                >
                  <div
                    className={`chat-bubble ${
                      msg.sender === "You" ? "user-bubble" : "rm-bubble"
                    }`}
                  >
                    <span className="sender">{msg.sender}</span>
                    <p>{msg.text}</p>
                  </div>
                </div>
              ))
            )}

            {isTyping && (
              <div className="chat-row chat-left">
                <div className="chat-bubble rm-bubble typing">
                  RM is typing<span>.</span><span>.</span><span>.</span>
                </div>
              </div>
            )}
          </div>

          <div className="input-row">
            <input
              className="message-input"
              placeholder="Lead replies here..."
              value={inputMessage}
              disabled={!submitted}
              onChange={(e) => setInputMessage(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") sendMessage();
              }}
            />
            <button onClick={startVoiceInput}>
  🎙️
</button>

<button onClick={sendMessage} disabled={!submitted}>
  Send
</button>
            
            
          </div>
        </section>

        <section className="insight-section">
          <div className="section-title">
            <h2>Lead Insights</h2>
          </div>

          {!insight ? (
            <div className="empty-insight">No lead data available yet</div>
          ) : (
            <>
              <div className="insight-grid">
                <div className="insight-card">
                  <span>Language</span>
                  <h4>{insight.language}</h4>
                </div>

                <div className="insight-card">
                  <span>Persona</span>
                  <h4>{insight.persona}</h4>
                </div>

                <div className="insight-card">
                  <span>Lead Type</span>
                  <h4>{insight.lead_type}</h4>
                </div>

                <div className="insight-card">
                  <span>Score</span>
                  <h4>{insight.score}</h4>
                </div>
              </div>

              <div className="panel-card">
                <h3>Objection Handling</h3>
                <div className="info-row">
                  <span>Objection</span>
                  <b>{insight.objection}</b>
                </div>
                <div className="info-row">
                  <span>Status</span>
                  <b>{insight.objection_status}</b>
                </div>
                <div className="info-row">
                  <span>Confidence</span>
                  <b>{insight.confidence}</b>
                </div>
              </div>

              <div className="panel-card score-panel">
                <h3>Real-Time Score Breakdown</h3>
                <div className="score-row">
                  <span>Interest</span>
                  <b>+{insight.score_breakdown.interest}</b>
                </div>
                <div className="score-row">
                  <span>Readiness</span>
                  <b>+{insight.score_breakdown.readiness}</b>
                </div>
                <div className="score-row">
                  <span>Persona Fit</span>
                  <b>+{insight.score_breakdown.persona_fit}</b>
                </div>
                <div className="score-row">
                  <span>Friction</span>
                  <b>{insight.score_breakdown.friction}</b>
                </div>
                <div className="score-total">
                  Total: {insight.score_breakdown.total}
                </div>
              </div>

              <div className="panel-card rm-panel">
                <h3>RM Handoff Card</h3>
                <div className="info-row">
                  <span>Name</span>
                  <b>{insight.rm_card.name}</b>
                </div>
                <div className="info-row">
                  <span>Persona</span>
                  <b>{insight.rm_card.persona}</b>
                </div>
                <div className="info-row">
                  <span>Language</span>
                  <b>{insight.rm_card.language}</b>
                </div>
                <div className="info-row">
                  <span>Action</span>
                  <b>{insight.rm_card.recommended_action}</b>
                </div>
              </div>

              {insight.whatsapp && (
                <div className="panel-card whatsapp-panel">
                  <h3>WhatsApp Follow-up</h3>
                  <pre>{insight.whatsapp}</pre>
                </div>
              )}

              <div className="panel-card summary-panel">
                <h3>Post-Call Summary</h3>
                <div className="info-row">
                  <span>Call Duration</span>
                  <b>{insight.post_call_summary.call_duration}</b>
                </div>
                <div className="info-row">
                  <span>Exchanges</span>
                  <b>{insight.post_call_summary.total_exchanges}</b>
                </div>
                <div className="info-row">
                  <span>Objections</span>
                  <b>{insight.post_call_summary.objections_count}</b>
                </div>
                <div className="info-row">
                  <span>Next Action</span>
                  <b>{insight.post_call_summary.next_action}</b>
                </div>
              </div>
            </>
          )}
        </section>
      </div>
    </div>
  );
}

export default App;