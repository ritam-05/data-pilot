# DataPilot

> AI-powered unified data integration platform.

DataPilot is an open-source data engineering platform for ingesting, profiling, cleaning, and mapping heterogeneous datasets into unified enterprise schemas. It uses Apache Spark for distributed processing and local AI models for semantic column mapping and anomaly detection.

DataPilot runs on local infrastructure; no paid cloud AI APIs are required.

## Architecture

- Frontend: Next.js, React, Tailwind CSS, and shadcn/ui
- Backend: FastAPI and Python
- Data engine: Apache Spark / PySpark
- AI engine: `BAAI/bge-small-en-v1.5` through sentence-transformers
- Vector store: ChromaDB
- Metadata and auth: Supabase

## Repository structure

```
datapilot/
├── apps/                 # Deployable applications
│   ├── api/              # FastAPI backend
│   └── web/              # Next.js frontend
├── packages/             # Domain logic and Spark pipelines
│   ├── cleaning/
│   ├── embeddings/
│   ├── ingestion/
│   ├── profiling/
│   ├── schema_mapper/
│   └── shared/
└── docker-compose.yml    # Infrastructure orchestration
```

## Quick start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker with Docker Compose
- A Supabase project (optional until Supabase-backed features are implemented)

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/yourusername/datapilot.git
   cd datapilot
   ```

2. Create a virtual environment and install the Python dependencies:

   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate  # Windows PowerShell
   # source .venv/bin/activate  # macOS/Linux
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

3. Copy the environment template and enter real credentials where needed:

   ```bash
   cp .env.example .env
   ```

4. Start ChromaDB:

   ```bash
   docker compose up -d
   ```

`make setup` provides the same environment-file setup on Unix-like systems.

## Contributing

Do not commit `.env` files, virtual environments, generated datasets, or local service storage. Run a local syntax check before opening a pull request:

```bash
python -m compileall -q apps packages test_shared.py
```

## License

This project is licensed under the [MIT License](LICENSE).
