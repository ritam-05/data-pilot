# DataPilot

> **AI-Powered Unified Data Integration Platform**

DataPilot is an open-source, distributed data engineering platform designed to automatically ingest, profile, clean, and map heterogeneous datasets into unified enterprise schemas using AI.

Think of it as a localized, open-source blend of Databricks, Microsoft Fabric, and Informatica—supercharged by local AI models.

## 🚀 Overview

Data integration is historically manual, brittle, and time-consuming. DataPilot automates the heavy lifting of ETL by utilizing **Apache Spark** for distributed data processing and **local LLM embeddings** (via sentence-transformers and ChromaDB) to perform semantic column mapping and anomaly detection. 

**Zero Cloud Lock-in:** DataPilot runs entirely on your local infrastructure. No paid OpenAI/AWS APIs are required.

## 🏗 Architecture

DataPilot utilizes a domain-driven monorepo architecture:

- **Frontend:** Next.js, React, Tailwind CSS, shadcn/ui
- **Backend:** FastAPI, Python
- **Big Data Engine:** Apache Spark / PySpark
- **AI Engine:** BAAI/bge-small-en-v1.5 via sentence-transformers
- **Vector Store:** ChromaDB
- **Metadata & Auth:** Supabase

## 📁 Repository Structure

\`\`\`
datapilot/
├── apps/                 # Deployable applications
│   ├── api/              # FastAPI Backend 
│   └── web/              # Next.js Frontend 
├── packages/             # Domain logic and Spark pipelines
│   ├── cleaning/         
│   ├── embeddings/       
│   ├── ingestion/        
│   ├── profiling/        
│   ├── schema_mapper/    
│   └── shared/           
└── docker-compose.yml    # Infrastructure orchestration
\`\`\`

## 🛠 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose
- A free [Supabase](https://supabase.com) project

### Installation

1. **Clone the repository:**
   \`\`\`bash
   git clone https://github.com/yourusername/datapilot.git
   cd datapilot
   \`\`\`

2. **Verify dependencies and setup environment:**
   \`\`\`bash
   make setup
   \`\`\`

3. **Update Credentials:**
   Open `.env` and add your Supabase URL and keys.

4. **Start Infrastructure (ChromaDB):**
   \`\`\`bash
   make up
   \`\`\`

## 📜 License

This project is licensed under the MIT License.