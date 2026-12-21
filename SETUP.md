# Multi-Agent AutoML Framework — Setup

## 1. Prerequisites

- Python 3.11–3.13
- uv
- Node.js and npm
- Git
- Docker Desktop (optional)
- Gemini API key or Google Cloud access

## 2. Clone the Repository

```powershell
git clone https://github.com/DipanshuC12/Multi-Agent-AutoML-Framework.git
cd Multi-Agent-AutoML-Framework
```

## 3. Set Up Python

```powershell
uv sync
```

## 4. Configure Gemini

```powershell
Copy-Item .env.example .env
code .env
```

For Google AI Studio, configure

```dotenv
GOOGLE_GENAI_USE_VERTEXAI=false
GEMINI_API_KEY=your_api_key_here
```

Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).

Keep `.env` private.

## 5. Configure the Dataset

Open `config/config.yml`.

Review the prediction goal, dataset paths, target column, evaluation costs, fairness settings, and approval settings.

The example dataset is available in `data/lending-loan/`.

## 6. Start the Backend

From the project root

```powershell
uv run uvicorn app.fast_api_app:app --reload --port 8000
```

## 7. Start the Dashboard

Open a second PowerShell terminal from the project root

```powershell
cd frontend
npm ci
npm run dev
```

| Service | Address |
|---|---|
| Dashboard | http://localhost:3000 |
| Backend | http://localhost:8000 |
| API docs | http://localhost:8000/docs |

## 8. Run Tests

```powershell
uv run pytest tests/unit
```

Frontend checks

```powershell
cd frontend
npm run typecheck
npm run build
```

## 9. Docker Setup

With Docker Desktop running, execute from the project root

```powershell
docker compose config --quiet
docker compose up --build
```

Stop the services

```powershell
docker compose down
```

## 10. Google Cloud Deployment

Cloud deployment requires a Google Cloud project, billing, appropriate permissions, and Terraform configuration.

Before deploying, update the project settings in

- `deployment/project.env`
- `deployment/terraform/`
- `.github/workflows/deploy.yml`

Configure GitHub Actions authentication through Workload Identity Federation.

Review [Cloud Deployment](docs/gcp-deployment.md) before provisioning resources. Cloud services may incur charges.

## Security

- Never commit API keys or `.env` files.
- Keep Terraform state private.
- Review agent-generated code before execution.
- Use authorized datasets.
- Review model evaluation results before promotion.

## License

See [LICENSE](LICENSE) for the MIT license and copyright notices.