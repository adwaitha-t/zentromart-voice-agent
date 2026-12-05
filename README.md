# 🛒 ZentroMart – AI-Powered Voice Customer Support Agent

An AI-powered voice customer support system designed to automate customer interactions, resolve order-related queries, retrieve information from company policies, and generate support tickets through conversational voice interactions.

## 📌 Project Overview

ZentroMart is an intelligent voice-based customer support agent built to improve the e-commerce customer experience by reducing manual support operations.

The system integrates speech-to-text (STT), text-to-speech (TTS), and Retrieval-Augmented Generation (RAG) to enable customers to interact with an AI agent using natural language.

It supports order lookup, customer identity verification, policy-based query resolution, and automated support ticket creation.

## ✨ Key Features

- **Voice Interaction:** Enables voice-based customer conversations using speech recognition and speech synthesis.
- **Speech-to-Text (STT):** Converts customer speech into text for processing.
- **Text-to-Speech (TTS):** Generates spoken responses for conversational interactions.
- **Order Lookup:** Retrieves customer order information using order IDs.
- **Customer Verification:** Verifies customers using registered phone number digits or delivery pincode.
- **RAG-Based Knowledge Retrieval:** Retrieves relevant information from company policy documents to answer customer queries.
- **Policy-Based Assistance:** Supports cancellation and refund-related queries using a knowledge base.
- **Automated Ticket Creation:** Generates support tickets with customer details, order information, issue descriptions, priority, and status.
- **Structured Data Processing:** Works with e-commerce datasets containing customer, product, order, and support information.

## 🛠️ Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Speech Recognition | Gnani AI (STT) |
| Speech Synthesis | Gnani AI (TTS) |
| AI Architecture | Retrieval-Augmented Generation (RAG) |
| Data Processing | Pandas |
| Knowledge Base | Markdown documents |
| Data Storage | CSV files |
| Development Environment | VS Code |

## 🏗️ System Architecture

The project follows a conversational customer support workflow:

1. Customer initiates a voice interaction.
2. Speech-to-Text converts the customer's voice into text.
3. The agent identifies the customer's intent.
4. For order-related queries, the system retrieves order information and performs customer verification.
5. For policy-related queries, the RAG pipeline retrieves relevant information from the knowledge base.
6. The agent generates an appropriate response.
7. Text-to-Speech converts the response into audio.
8. If further assistance is required, the system can create a support ticket.

## 📂 Project Structure

```text
ZentroMart/
│
├── dataset/
│   ├── customers.csv
│   ├── orders.csv
│   ├── order_items.csv
│   ├── products.csv
│   ├── support_logs.csv
│   ├── holidays.csv
│   └── pincodes.csv
│
├── knowledge_base/
│   ├── pol_cancellations.md
│   └── pol_refunds.md
│
├── voice_agent.py
├── agent.py
├── llm_agent.py
├── order_lookup.py
├── validate_dataset.py
├── explore_data.py
│
├── created_tickets.csv
├── requirements.txt
└── README.md
```

*Note: Update this structure to match the final files and folders in your repository.*

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd ZentroMart
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

Configure your Gnani AI API key using environment variables.

```env
GNANI_API_KEY=your_api_key
```

Never commit API keys or other sensitive credentials to GitHub.

### 5. Run the application

Run the appropriate entry-point script after configuring the required API credentials and dependencies.

```bash
python voice_agent.py
```

*The entry point and command should be verified against the final application workflow.*

## 📊 Dataset

The project uses structured e-commerce datasets containing:

- Customer information
- Order details
- Product information
- Order item records
- Customer support logs
- Delivery pincode information
- Holiday information

The dataset is used to support order retrieval, customer verification, and customer support operations.

## 🧠 Knowledge Base and RAG

The system uses a Retrieval-Augmented Generation architecture to provide context-aware responses.

The knowledge base currently includes:

- `pol_cancellations.md` – Cancellation-related policies.
- `pol_refunds.md` – Refund-related policies.

The RAG pipeline processes policy documents into searchable chunks and retrieves relevant information to support customer queries.

## 🎯 Project Objectives

- Automate repetitive e-commerce customer support operations.
- Reduce manual effort in order tracking and query resolution.
- Improve accessibility through voice-based interactions.
- Provide policy-grounded responses using document retrieval.
- Streamline support ticket generation and issue management.

## 🚀 Future Improvements

- Develop a complete web-based customer support dashboard.
- Integrate a persistent database for customers, orders, and support tickets.
- Implement advanced intent classification.
- Add multilingual voice support.
- Integrate real-time order status updates.
- Deploy the system using cloud infrastructure.
- Add conversation history and analytics.

## 👩‍💻 Author

**Adwaitha**

Ceramic Engineering Undergraduate | AI & Data Analytics Enthusiast

