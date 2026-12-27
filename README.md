WhyWrong for C 🧠

An AI-Powered Learning Assistant That Explains Why Your C Answer Is Wrong

💡 Problem Statement

Many beginner C programmers can identify the correct output but struggle to understand why their own answer was incorrect.

WhyWrong for C helps learners understand their mistakes, identify weak concepts, and improve through personalized practice.

🚀 Key Features

1. Mistake Fingerprint – Identifies patterns in a learner's mistakes.
2. Learning Autopsy Report – Explains why an answer went wrong in simple English.
3. Adaptive Retry – Provides another practice opportunity based on the learner's topic.
4. Learning Intelligence Dashboard – Tracks attempts, accuracy, topic-wise progress, and learning history.
5. Smart Adaptive Question Generator – Selects new practice questions based on topic and difficulty.

Additional Capabilities

- Executes C programs using GCC to check actual output.
- Uses local AI to explain programming mistakes.
- Confidence-gap feedback to highlight possible misunderstandings.
- Topic-wise tracking for Division, Data Types, Operators, Loops, and Arrays.

🛠️ Technologies Used

- Python
- Streamlit
- GCC Compiler
- Ollama
- Qwen3:4b

⚙️ How to Run Locally

Prerequisites

- Python
- GCC compiler
- Ollama
- Qwen3:4b model

Installation

1. Clone this repository:
   
   "git clone https://github.com/lismarose2356-ai/whywrong-for-c.git"

2. Open the project folder:
   
   "cd whywrong-for-c"

3. Install dependencies:
   
   "pip install -r requirements.txt"

4. Download the AI model:
   
   "ollama pull qwen3:4b"

5. Start Ollama and run:
   
   "python -m streamlit run app.py"

🔒 Safety and Limitations

- This is a local learning prototype.
- C programs are compiled and executed locally.
- Code execution is not sandboxed. Run only trusted C programs.
- Learning history and dashboard progress are session-based.

🎯 Vision

To make learning C programming more understandable by focusing not only on the correct answer, but also on the reasoning behind mistakes.

WhyWrong for C – Understand why your answer went wrong, not just whether it is wrong.
