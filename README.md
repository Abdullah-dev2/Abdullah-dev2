<p>
  <a href="https://abdullahhussien.me">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/network-hero-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/network-hero-light.svg" />
      <img alt="Abdullah Hussien — AI Engineer. Five-layer neural pipeline from Data to Production." src="./assets/network-hero-dark.svg" width="100%" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://abdullahhussien.me"><strong>abdullahhussien.me</strong> ↗</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://abdullahhussien.me/resume.pdf"><strong>Résumé (PDF)</strong> ↓</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://www.linkedin.com/in/abdullah-hussein-0a7334258">LinkedIn ↗</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="https://huggingface.co/Orsted0">Hugging Face ↗</a>
  &nbsp;&nbsp;·&nbsp;&nbsp;
  <a href="mailto:abdullahhussien200377@gmail.com">abdullahhussien200377@gmail.com</a>
</p>

<p>
  <a href="https://abdullahhussien.me/#chapter-data">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/pipeline-chapters-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/pipeline-chapters-light.svg" />
      <img alt="Pipeline chapters: Embeddings 37x faster retrains, SeaZera 93.6% mAP and 0.858 Dice, Evaluation 4.1x lower LLM cost and ~2,000 tests, Production 50x faster p50 serving at 214 req/s." src="./assets/pipeline-chapters-dark.svg" width="100%" />
    </picture>
  </a>
</p>

### Now — AI Engineer · Adwat (AI & Data team, Cairo)

Shipping Python ML services behind REST and gRPC with Docker and CI, measured against baselines before anything goes live. Open to remote, hybrid, or relocation.

- **Recommendation engine rewrite** — Co-led splitting inference and training across FastAPI, gRPC, Redis Streams, MLflow, and Docker. Cut p50 latency **50×** (230 → 4.6 ms), raised peak throughput to **214 req/s**, moved search from TF-IDF to multilingual Gemini embeddings (AR + EN, **37×** faster warm retrains), and expanded coverage to **~2,000 tests** (95%).
- **LLM Council v2** — Multi-model ranking, PDF RAG, and parallel cited web research streamed to React (Claude, GPT, Gemini, LangSmith). Benchmarked a single chairman matching council quality at **3.6–4.1×** lower cost; prompt caching cut session spend ~22% and long-PDF reports \$0.83 → \$0.50 (800+ tests).
- **NEO — Arabic LLM evaluation** — Built the Qwen evaluation suite across **18** Saudi-dialect slices, Arabic MMLU, XNLI, and HumanEval `pass@1` with PEFT/LoRA on `lm-evaluation-harness`.
- **AI agents & platform UI** — Shipped 3 e-commerce LLM agents (price monitoring, Gemini image/watermark audit, aftercare recommendations) and the React 19 / TypeScript AI platform frontend (RTL, model registry, rollback, 660 unit + 135 E2E tests).

### Selected Work

| Project | What it does | Stack | Links |
| :--- | :--- | :--- | :--- |
| **SeaZera** | 3-stage aquaculture CV pipeline: YOLO finds the fish (**93.6%** mAP@0.5), ResNet50 classifies disease (**84%**), U&#8209;Net segments lesions (**0.858** Dice). | PyTorch · YOLO · ResNet50 · U&#8209;Net · OpenCV | [Interactive chapter ↗](https://abdullahhussien.me/#chapter-models) |
| **AniBot** | 3-step LangGraph conversational recommender turning free-text mood into live Jikan catalog search with offline fallback. | FastAPI · LangGraph · React · Docker | [Live demo ↗](https://huggingface.co/spaces/Orsted0/Anime-recommender) · [Source ↗](https://github.com/Abdullah-dev2/Anime-Recommendation-System) |
| **Medical RAG Assistant** | Answers medical questions from indexed PDF literature instead of model memory, containerized on AWS. | LangChain · Pinecone · Flask · AWS | [Source ↗](https://github.com/Abdullah-dev2/Medical-Chatbot) |
| **Hand Gesture Control** | Published YOLOv5 computer-vision research mapping 10 real-time webcam gestures to desktop controls. | PyTorch · YOLOv5 · OpenCV | [Source ↗](https://github.com/Abdullah-dev2/YOLO_MODEL) |

**Stack** — Python · PyTorch · FastAPI · gRPC · LangGraph · LangChain · PEFT/LoRA · lm-evaluation-harness · MLflow · Pinecone · Redis · Docker · AWS · TypeScript · React

**Background** — Taught **400+** students Python and computer vision (iSchool, Hash Plus) · B.Sc. Artificial Intelligence, Kafr El-Sheikh University (2021–2025) · **7th Place ECPC** · **Best Head 2025 (MLSA)** · **Top Achiever Nationwide (DEPI)**

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/signal-footer-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/signal-footer-light.svg" />
    <img alt="Public GitHub activity pulse" src="./assets/signal-footer-dark.svg" width="100%" />
  </picture>
</p>
