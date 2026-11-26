from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from schemas import AnalyzeRequest, TicketResult
from service import analyze_ticket, ModelUnavailableError

app = FastAPI(title="University IT Ticket Assistant", version="1.0.0")
app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=False,
    allow_methods=["*"], allow_headers=["*"]
)

@app.get("/health")
def health():
    return {"status": "ok", "mode": "mock"}

@app.post("/analyze", response_model=TicketResult)
def analyze(request: AnalyzeRequest):
    try:
        return analyze_ticket(request.ticket, request.prompt_version, request.simulate_failure)
    except ModelUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except ValidationError as exc:
        raise HTTPException(status_code=502, detail=f"Invalid model output: {exc}")
    except Exception:
        raise HTTPException(status_code=500, detail="Unexpected server error. Please try again.")
