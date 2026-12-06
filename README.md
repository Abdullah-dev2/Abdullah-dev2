# Abdullah Hussien

<samp><a href="https://abdullahhussien.me">abdullahhussien.me</a> / <a href="https://abdullahhussien.me/resume.pdf">resume</a> / <a href="https://www.linkedin.com/in/abdullah-hussein-0a7334258">linkedin</a> / <a href="https://huggingface.co/Orsted0">huggingface</a> / <a href="mailto:abdullahhussien200377@gmail.com">email</a></samp>

AI engineer in Cairo, currently on the AI & Data team at **Adwat**. I build and optimize recommendation systems, semantic search, LLM document workflows, and Arabic LLM evaluation suites. Previously completed a B.Sc. in Artificial Intelligence at Kafr El-Sheikh University and taught Python and computer vision to 400+ students. Open to remote, hybrid, and relocation roles.

### Recent engineering work

- **Recommendation engine:** Co-led a rewrite of the recommendation service (owning the training pipeline), cutting serving p50 latency from `230 ms` to `4.6 ms` (`50x`), raising peak throughput from `16.5` to `214 req/s`, and speeding up warm retrains `37x` by skipping unchanged catalog embeddings.
- **LLM cost and quality:** Built document workflows and benchmarked commercial and open models against baselines, reducing LLM spend `3.6-4.1x` (long-PDF reports down from `$0.83` to `$0.50`, session spend down ~22%).
- **Arabic LLM evaluation:** Built an evaluation suite covering dialectal Arabic benchmarks, accuracy tracking, and fine-tuning cost planning.
- **Testing and delivery:** Expanded automated coverage to `~2,000` tests (`95%` on core ML pipelines, `800+` on LLM applications) across production Python APIs and bilingual React web apps.

<sub>Internal Adwat architectures and endpoints are omitted publicly; further scope is in my <a href="https://abdullahhussien.me/resume.pdf">resume</a> or available on request.</sub>

### Projects

| Project | What it does | Stack |
| :--- | :--- | :--- |
| **[AniBot](https://github.com/Abdullah-dev2/Anime-Recommendation-System)** ([live demo](https://huggingface.co/spaces/Orsted0/Anime-recommender)) | Conversational anime recommender built as a 3-node LangGraph workflow (preference extraction, Jikan API search with offline fallback, response synthesis) and a Dockerized React chat UI. | `Python`, `FastAPI`, `LangGraph`, `React`, `Docker` |
| **[Medical AI Chatbot](https://github.com/Abdullah-dev2/Medical-Chatbot)** | Document-grounded medical Q&A over indexed PDFs using Sentence Transformers embeddings, Pinecone vector retrieval, and Docker deployment on AWS. | `Python`, `LangChain`, `Pinecone`, `Flask`, `AWS` |
| **[Hand Gesture Recognition](https://github.com/Abdullah-dev2/YOLO_MODEL)** ([preview](https://abdullahhussien.me/#work)) | Published undergraduate research. Real-time YOLOv5 webcam pipeline mapping 10 hand gestures to workstation audio, brightness, media, voice assistant, and guarded power actions. | `Python`, `PyTorch`, `YOLOv5`, `OpenCV`, `TensorFlow` |
| **[SeaZera](https://abdullahhussien.me/#work)** *(graduation project)* | 3-stage aquaculture vision pipeline for Nile tilapia: YOLO detection (`93.6% mAP@0.5`), ResNet50 classification (`84%` test accuracy), and U-Net lesion segmentation (`0.858` Dice, `0.751` IoU). | `Python`, `PyTorch`, `TensorFlow`, `YOLO`, `U-Net` |

### Core stack

- **Languages & data:** Python, SQL, TypeScript, Pandas, NumPy, Sentence Transformers
- **LLMs & agents:** Claude, GPT & Gemini APIs, RAG, tool use, prompt caching, LangChain, LangGraph, LangSmith
- **Fine-tuning & eval:** PEFT / LoRA, lm-evaluation-harness, LightEval, quality-vs-cost benchmarking
- **ML & vision:** PyTorch, TensorFlow, scikit-learn, recommender systems, YOLO, OpenCV, U-Net, ResNet
- **Backend & MLOps:** FastAPI, gRPC, MLflow, Redis, PostgreSQL, SQLite, Pinecone, AWS, Docker, CI/CD, Linux
- **Frontend & testing:** React, Next.js, Tailwind CSS, Vitest, Playwright

### Background

- **7th place**, Egyptian Collegiate Programming Contest (ECPC)
- **400+ students mentored** in Python, AI, and computer vision (iSchool, Hash Plus)
- **Best Head 2025**, Microsoft Learn Student Ambassadors; **Top Achiever**, Digital Egypt Pioneers Initiative (DEPI)
- **B.Sc. in Artificial Intelligence**, Kafr El-Sheikh University (2021-2025)

<details>
<summary>Experience & certifications</summary>

<br />

**Experience**
- **AI Engineer, Adwat (AI & Data Team)** *(May 2026 - Present, Cairo)*  
  Recommendation pipelines, semantic matching, LLM document workflows, Arabic LLM evaluation benchmarks, production Python APIs, and bilingual React interfaces.
- **English Coding Instructor, iSchool** *(Dec 2025 - May 2026, Remote)*  
  Taught programming fundamentals and game development to 200+ students in 1-on-1 English sessions.
- **AI / Computer Vision Instructor, Hash Plus** *(Jun 2025 - Oct 2025, Egypt)*  
  Taught 200+ students to build computer vision models from scratch and mentored university ML and data science projects.

**Certifications**
- Machine Learning Specialization (Andrew Ng, Stanford Online)
- Deep Learning Specialization (Andrew Ng)
- Generative AI Track & IBM Data Science Track (DEPI)
- Huawei Artificial Intelligence Course (Huawei ICT Academy)

</details>
