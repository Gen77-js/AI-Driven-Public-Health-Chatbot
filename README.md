<h1 align="center">🩺 AI-Driven Public Health Chatbot</h1>

<p align="center">
Multilingual AI chatbot for disease awareness, vaccination guidance, and early epidemic detection.
</p>

<p align="center">
🚀 Built with Rasa • FastAPI • HuggingFace • AI Monitoring
</p>

<p align="center">
<img src="https://img.shields.io/badge/AI-Rasa-blue">
<img src="https://img.shields.io/badge/Backend-FastAPI-green">
<img src="https://img.shields.io/badge/LLM-HuggingFace-orange">
<img src="https://img.shields.io/badge/Language-Multilingual-red">
<img src="https://img.shields.io/badge/License-MIT-purple">
</p>

✨ Features
🏗 Architecture
⚙ Installation
🚀 Usage
💬 Example Conversation
📊 Proactive Monitoring
🔮 Future Work


## 🚨 Innovation

The system introduces a **Proactive Disease Monitoring Engine**.

By analyzing user health queries from different regions, the chatbot can detect unusual disease patterns and generate **early outbreak alerts**.

This helps:

• Detect epidemics earlier  
• Assist public health authorities  
• Prevent disease spread in rural areas


## 🏗 System Architecture

```mermaid
flowchart TD

User[User Query] --> UI[Web Chat Interface]

UI --> Rasa[Rasa Chatbot Engine]

Rasa --> NLU[NLU Intent Detection]
NLU --> Core[Dialogue Manager]

Core --> Actions[Custom Actions.py]

Actions --> KB[Trusted Knowledge Base]
Actions --> LLM[HuggingFace LLM Fallback]

Actions --> FastAPI[FastAPI Backend]

FastAPI --> Logs[Query Logging]
FastAPI --> Monitor[Proactive Disease Monitoring]

Monitor --> Alerts[Outbreak Alert System]

Alerts --> Dashboard[Health Authority Dashboard]
```

## ⚙️ Installation Flow

```mermaid
flowchart TD

A[Clone Repository] --> B[Install Dependencies]

B --> C[Install Rasa]
B --> D[Install FastAPI]

C --> E[Train Chatbot]
D --> E

E --> F[Run Action Server]

F --> G[Run Rasa API Server]

G --> H[Start FastAPI Backend]

H --> I[Chatbot System Ready]
```
## 💬 Chatbot Query Flow

```mermaid
sequenceDiagram

participant User
participant ChatUI
participant Rasa
participant Action
participant KB
participant LLM

User->>ChatUI: Mere sir me dard ho raha hai
ChatUI->>Rasa: Send user query

Rasa->>Action: Detect intent + language

Action->>KB: Check trusted knowledge base

alt Answer found
KB-->>Action: Return verified answer
else No answer
Action->>LLM: Query Falcon model
LLM-->>Action: Generate response
end

Action-->>Rasa: Final response
Rasa-->>ChatUI: Send reply

ChatUI-->>User: Headache advice
```

## 🔔 Proactive Disease Monitoring

```mermaid
flowchart TD

A[User Queries] --> B[FastAPI Logging]

B --> C[Query Database]

C --> D[Disease Pattern Analysis]

D --> E{Same Disease Queries Increasing?}

E -->|Yes| F[Generate Alert]

F --> G[Add to Alert Dashboard]

G --> H[Notify Health Authorities]

E -->|No| I[Continue Monitoring]
```
