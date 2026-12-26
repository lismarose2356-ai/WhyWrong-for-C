WhyWrong for C

An AI Tutor That Finds Why a C Student Got an Answer Wrong

Problem Statement

Beginners often see the correct answer but do not understand why their own answer was wrong. WhyWrong helps students identify their misunderstandings.

Features

- GCC checks the actual output of C programs.
- Local AI (Ollama with qwen3:4b) explains mistakes in simple English.
- Understood / Not Understood learning loop.
- Generates a new question on the same concept.
- Confidence check to identify possible deep misunderstandings.
- Mistake Map to track topic-wise progress.

Technologies Used

- Python
- Streamlit
- GCC
- Ollama
- Qwen3:4b

Installation Requirements

Install Python, GCC and Ollama.

Pull the AI model:

"ollama pull qwen3:4b"

Install Python packages:

"pip install -r requirements.txt"

Run the Application

"python -m streamlit run app.py --server.address localhost"

Limitations

AI explanations may occasionally be incorrect and should be checked. The current application executes typed C code without a sandbox. It is intended only for local use with trusted code.

AI Assistance

Built during ForgeHacks with coding assistance from Claude.