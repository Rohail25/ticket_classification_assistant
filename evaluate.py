from pathlib import Path
import json
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from baseline import CATEGORIES, keyword_predict, tfidf_predict
from service import analyze_ticket

BASE = Path(__file__).resolve().parent
df = pd.read_csv(BASE / "data" / "tickets.csv")
eval_df = df[df["split"] == "eval"].copy()
assert len(eval_df) >= 20, "Evaluation set must contain at least 20 tickets."
assert set(eval_df["split"]) == {"eval"}

predictions = []
for _, row in eval_df.iterrows():
    ticket, expected = row["ticket"], row["expected_category"]
    p_kw = keyword_predict(ticket)
    p_tfidf = tfidf_predict(ticket, df)
    p_v1 = analyze_ticket(ticket, "v1").category
    result_v2 = analyze_ticket(ticket, "v2")
    p_v2 = result_v2.category
    predictions.append({
        "id": row["id"], "ticket": ticket, "expected_category": expected,
        "keyword_prediction": p_kw, "tfidf_prediction": p_tfidf,
        "prompt_v1_mock_prediction": p_v1, "prompt_v2_mock_prediction": p_v2,
        "prompt_v2_mock_summary": result_v2.summary,
        "keyword_correct": p_kw == expected, "tfidf_correct": p_tfidf == expected,
        "prompt_v1_mock_correct": p_v1 == expected, "prompt_v2_mock_correct": p_v2 == expected
    })

out = pd.DataFrame(predictions)
(BASE / "reports").mkdir(exist_ok=True)
out.to_csv(BASE / "reports" / "evaluation_results.csv", index=False)
metrics = {}
for col, label in [
    ("keyword_prediction", "keyword_baseline"),
    ("tfidf_prediction", "tfidf_cosine_similarity"),
    ("prompt_v1_mock_prediction", "prompt_v1_mock_fixture"),
    ("prompt_v2_mock_prediction", "prompt_v2_mock_fixture"),
]:
    metrics[label] = float(accuracy_score(out["expected_category"], out[col]))
    print(f"{label}: accuracy={metrics[label]:.3f}")
    if col == "prompt_v2_mock_prediction":
        cm = confusion_matrix(out["expected_category"], out[col], labels=CATEGORIES)
        pd.DataFrame(cm, index=CATEGORIES, columns=CATEGORIES).to_csv(BASE / "reports" / "confusion_matrix_prompt_v2.csv")
        print("\nPrompt v2 mock classification report:")
        print(classification_report(out["expected_category"], out[col], labels=CATEGORIES, zero_division=0))
(BASE / "reports" / "accuracy.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
print(f"\nSaved {len(out)} fixed evaluation cases to reports/evaluation_results.csv")
print("Reminder: v1/v2 are deterministic mock fixtures, not real LLM performance.")
print("\nCases to inspect (any incorrect baseline or prompt prediction):")
wrong = out[(~out["keyword_correct"]) | (~out["tfidf_correct"]) | (~out["prompt_v2_mock_correct"])]
print(wrong[["id","expected_category","keyword_prediction","tfidf_prediction","prompt_v2_mock_prediction"]].to_string(index=False))
