# Multi-Agent AutoML Framework

An AI-powered AutoML platform that uses Google ADK and Gemini to automate data analysis, feature engineering, model training, evaluation, and deployment.

## Overview

The framework brings together three AI agents that collaborate throughout the machine learning lifecycle.

- **Analyst Agent** — Explores datasets and identifies patterns, missing values, and potential issues.
- **Engineer Agent** — Creates features, trains models, and proposes improvements.
- **Skeptic Agent** — Reviews features and models for leakage, bias, and weaknesses.

Users can review important decisions before promoting a model to production.

## Architecture

```text
                  CSV Dataset
                       |
                 Analyst Agent
                       |
                Engineer Agent
                       |
                 Skeptic Agent
                       |
                  Human Review
                       |
              Feature Engineering
                       |
                 Model Training
                       |
                Model Evaluation
                       |
                 Model Registry
                       |
                  Prediction API
```

## Features

- Multi-agent collaboration
- Automated exploratory data analysis
- Feature engineering and review
- Model training and comparison
- Independent model evaluation
- Fairness and data leakage checks
- Human approval workflows
- Feature store and model registry
- Interactive dashboard
- REST API for predictions
- Run history and activity tracking
- Docker support

## Technology Stack

| Component | Technology |
|---|---|
| AI Agents | Google ADK |
| LLM | Gemini |
| Backend | Python, FastAPI |
| Machine Learning | Scikit-learn, Pandas, NumPy |
| Frontend | Next.js, React, TypeScript |
| Configuration | YAML |
| Environment | uv |
| Containers | Docker |
| Cloud | Google Cloud |
| Infrastructure | Terraform |
| CI/CD | GitHub Actions |

## Project Structure

```text
Multi-Agent-AutoML-Framework/
├── app/
│   ├── agent.py
│   ├── agents.py
│   ├── pipeline.py
│   ├── settings.py
│   ├── fast_api_app.py
│   ├── harness/
│   └── ui/
├── config/
│   └── config.yml
├── data/
│   └── lending-loan/
├── frontend/
├── tests/
├── scripts/
├── deployment/
├── docs/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── uv.lock
```

## Getting Started

### Prerequisites

- Python 3.12
- Node.js
- Git
- uv
- Gemini API key
- Docker Desktop (optional)

### 1. Clone the Repository

```powershell
git clone https://github.com/DipanshuC12/Multi-Agent-AutoML-Framework.git
cd Multi-Agent-AutoML-Framework
```

### 2. Create the Python Environment

```powershell
uv sync
```

### 3. Configure Environment Variables

```powershell
Copy-Item .env.example .env
```

For Google AI Studio, configure `.env` as follows.

```dotenv
GOOGLE_GENAI_USE_VERTEXAI=false
GEMINI_API_KEY=your_api_key_here
```

Get your API key from [Google AI Studio](https://aistudio.google.com/apikey).

### 4. Start the Backend

```powershell
uv run uvicorn app.fast_api_app:app --reload --port 8000
```

### 5. Start the Frontend

Open another terminal from the project root.

```powershell
cd frontend
npm ci
npm run dev
```

### 6. Open the Dashboard

| Service | URL |
|---|---|
| Dashboard | http://localhost:3000 |
| Backend | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |

## Using Your Own Dataset

1. Create a folder inside `data/`.
2. Add your training and test CSV files.
3. Update `config/config.yml`.
4. Set your prediction goal and target column.
5. Start a new pipeline run from the dashboard.

## Testing

```powershell
uv run pytest tests/unit
uv run ruff check app tests
```

Frontend checks

```powershell
cd frontend
npm run typecheck
npm run build
```

## Security

- Keep API keys in `.env`.
- Never commit credentials to GitHub.
- Review agent-generated code before executing it.
- Use human approval for model promotion.
- Avoid uploading sensitive datasets.

## Roadmap

- [ ] Expand dataset support
- [ ] Add more ML algorithms
- [ ] Improve agent collaboration
- [ ] Add advanced explainability
- [ ] Improve dashboard visualizations
- [ ] Expand cloud deployment support
- [ ] Add more integration tests

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Push your branch.
5. Open a pull request.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).

## Acknowledgments

Built using Google ADK, Gemini, and open-source machine learning tools.

## Author

**Dipanshu**

[GitHub](https://github.com/DipanshuC12)