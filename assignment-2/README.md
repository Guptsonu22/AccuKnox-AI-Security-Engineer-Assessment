# Assignment 2: AI, Machine Learning, and Large Language Models (LLM)

This directory contains the three core deliverables for **Assignment 2**:
- **Question 1 (Below):** Evidence-based self-assessment across LLM, Deep Learning, AI, and Machine Learning, including level expectations and practical verification questions.
- **Question 2:** [`llm_chatbot_architecture.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/llm_chatbot_architecture.md) — Production LLM Chatbot & RAG architecture, Mermaid workflows, scalability/limitations, and 9 AI security risks with mitigations.
- **Question 3:** [`vector_databases.md`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/vector_databases.md) — Beginner-to-intermediate guide to vectors, embeddings, similarity metrics, HNSW, 6-engine comparison, and enterprise RAG database selection.
- **Standalone Diagrams:** [`diagrams/`](file:///c:/Users/Sonu/OneDrive/Desktop/AccuKnox/AccuKnox-AI-Security-Engineer-Assessment/assignment-2/diagrams)

---

## Question 1: Honest Self-Assessment

### Capability Scale Definition
- **`A` — Can code independently:** Can design, implement, debug, test, and secure production-quality code from requirements without step-by-step guidance.
- **`B` — Can code under supervision:** Understands core concepts and can implement working modules using documentation/examples, but needs architectural review, debugging support, or validation on edge cases.
- **`C` — Little or no understanding:** Primarily theoretical awareness or minimal hands-on coding experience; requires structured mentorship and foundational practice before owning production code.

---

### Expected Skills by Category & Level

| Domain | `A` (Independent) | `B` (Under Supervision) | `C` (Foundational / Limited) |
| :--- | :--- | :--- | :--- |
| **Large Language Models (LLM)** | Builds resilient LLM apps with provider abstractions, structured JSON outputs, RAG chunking/retrieval, prompt-injection defenses, token budgets, and automated evals. | Integrates LLM REST APIs, writes system prompts, handles basic errors/retries, and follows an existing RAG template with guidance. | Sends basic chat prompts in playgrounds or scripts without validation, context management, or failure handling. |
| **Deep Learning** | Implements, trains, debugs, and tunes custom PyTorch/TensorFlow architectures (CNNs, Transformers), loss functions, optimizers, GPU batching, and regularization independently. | Runs inference with pre-trained models or adapts boilerplate training notebooks with supervision on hyperparameters and overfitting. | Understands high-level neural network concepts (layers, activation functions, backprop) without building or training models in code. |
| **Artificial Intelligence** | Designs and implements end-to-end intelligent systems combining heuristic search, deterministic verification engines, state machines, planning, and agent workflows. | Builds rule-based engines, decision workflows, and API-driven intelligent features using established design patterns and code review. | Recognizes general AI terminology (search, agents, heuristics) without implementing decision systems independently. |
| **Machine Learning** | Executes full tabular/NLP ML lifecycles: leakage-free train/val/test splits, feature engineering, baseline vs ensemble modeling, metric selection (`ROC-AUC`, `PR-AUC`, `F1`), and drift checks. | Trains standard `scikit-learn` models (regression, clustering, classification) on clean datasets and evaluates basic metrics with review. | Understands supervised vs unsupervised concepts conceptually without building validated ML pipelines in Python. |

---

### Practical Self-Test Questions (With Evaluation Checkpoints)

Before finalizing any interview claim, test your genuine mastery against these practical engineering prompts:

1. **LLM Engineering & Security:**
   - *Question:* Your RAG chatbot retrieves internal Markdown files and passes them to an LLM API expecting strict JSON (`{"answer": str, "sources": list[str]}`). How do you defend against indirect prompt injection embedded inside a retrieved document and handle malformed model output without crashing the API?
   - *What `A`-level implementation covers:* Strict untrusted-data framing/delimiters, least-privilege tool scoping, pre-retrieval ACL metadata filtering, schema validation (e.g., Pydantic `model_validate_json` with bounded retry/fallback), output encoding before UI rendering, and zero trust of LLM-generated citations unless cross-checked against retrieved chunk IDs.

2. **Deep Learning:**
   - *Question:* Write a minimal PyTorch training loop for binary classification (`BCEWithLogitsLoss`). Why do you call `optimizer.zero_grad()`, `loss.backward()`, and `model.eval()` with `torch.no_grad()` during validation, and why does `BCEWithLogitsLoss` differ from applying `Sigmoid` + `BCELoss`?
   - *What `A`/`B`-level implementation covers:* `zero_grad()` prevents gradient accumulation across batches; `model.eval()` disables dropout and switches BatchNorm to running stats; `torch.no_grad()` avoids building autograd graphs during evaluation; `BCEWithLogitsLoss` applies the log-sum-exp trick for numerical stability.

3. **Artificial Intelligence:**
   - *Question:* When designing an adaptive workflow or verification engine (like scoring job-fit or validating crawled data), when should you choose deterministic rule/state-machine logic over probabilistic LLM inference, and how do you prevent conflicting states?
   - *What `A`/`B`-level implementation covers:* Deterministic gates and explicit state transitions guarantee auditability, zero hallucinated scores, and reproducibility (`VERIFIED` only when all mandatory gates pass), reserving LLMs for unstructured synthesis bounded by deterministic guardrails.

4. **Machine Learning:**
   - *Question:* Suppose you train a classifier on an imbalanced cybersecurity alert dataset (98% benign, 2% true positive). Why is accuracy misleading, how can `StandardScaler` fit before `train_test_split` leak test information, and which metrics/validation strategy should you use?
   - *What `A`/`B`-level implementation covers:* A constant "always benign" classifier gets 98% accuracy; use Stratified K-Fold, Precision-Recall AUC / F1 / recall at fixed false-positive rate; wrap preprocessing inside a `scikit-learn` `Pipeline` fit strictly on training folds to eliminate data leakage.

---

### Realistic Final Self-Assessment (Grounded in Verified Repository Evidence)

> **Transparency Note:** Because you requested end-to-end completion without an interactive quiz round, the ratings below are calibrated strictly from the verified source code in your public GitHub repositories (`Guptsonu22`). Please review them against the self-test questions above and adjust any rating only if you can comfortably write and debug that code live in an interview.

| Category | Realistic Rating | Verified Repository Evidence | Honest Gaps / Reasoning |
| :--- | :---: | :--- | :--- |
| **Large Language Models (LLM)** | **`A`** *(Application & API Engineering)* | [`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) (`llm_provider.py` abstracting Gemini/OpenAI/Groq + deterministic `DemoProvider` fallback + `security.py` prompt-injection checks); [`medinova-ai`](https://github.com/Guptsonu22/medinova-ai) (`aiController.js` Groq `llama-3.3-70b-versatile` endpoints); [`Hiver`](https://github.com/Guptsonu22/Hiver) (LLM judge rubric & calibration scripts). | Strong independent coding for LLM API orchestration, JSON enforcement, and app-level guardrails. *(Note: Custom LLM pre-training, LoRA fine-tuning, and RLHF are `B`/`C` — be transparent about that distinction if asked.)* |
| **Artificial Intelligence** | **`B`** | [`Scholarship-Intelligence-Crawler`](https://github.com/Guptsonu22/Scholarship-Intelligence-Crawler) (deterministic 7-gate verification engine, lifecycle state transitions); [`Interview-Accelerator`](https://github.com/Guptsonu22/Interview-Accelerator) (3-level adaptive interview state machine); authored Round-2 modules in [`grochenn-ai-surveillance-system`](https://github.com/Guptsonu22/grochenn-ai-surveillance-system) (HNSW/SQ8 simulation, Bloom-filter privacy workflow). | Strong applied deterministic/workflow AI implementation; rated `B` rather than `A` because classical search/planning algorithms and probabilistic reasoning systems are less evidenced than API/rule workflows. |
| **Machine Learning** | **`B`** | [`Hiver`](https://github.com/Guptsonu22/Hiver) (TF-IDF + KMeans intent clustering taxonomy, baseline comparisons, leakage verification script `verify_leakage.py`, golden-set calibration). | Demonstrated applied NLP clustering and evaluation rigor on text datasets; rated `B` because production supervised feature engineering, tabular gradient boosting, and hyperparameter tuning pipelines need deeper hands-on reps. |
| **Deep Learning** | **`C`** | Conceptual/architectural references in [`grochenn-ai-surveillance-system`](https://github.com/Guptsonu22/grochenn-ai-surveillance-system) (`reid_face_extractor.py`, `model_compression.py`), which simulate ArcFace/OSNet embeddings and quantization formulas in pure Python rather than running/training real neural networks. | **Honest gap:** No verified PyTorch or TensorFlow model training loops, backprop debugging, or neural architecture code was observed in your inspected repositories. Rating this honestly as `C` builds high trust with AccuKnox interviewers. |
