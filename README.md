\# Notes Agent



!\[Python](https://img.shields.io/badge/Python-3.10%2B-blue)

!\[API](https://img.shields.io/badge/API-Groq-orange)

!\[Tools](https://img.shields.io/badge/Tools-3-brightgreen)

!\[Framework](https://img.shields.io/badge/Framework-None-8A2BE2)

!\[Last commit](https://img.shields.io/github/last-commit/smalikazainab/notes-agent)



A study assistant built from scratch in Python, without any agent framework. It uses an LLM (via the Groq API) that decides on its own which tool to call: listing notes, reading a note, or doing a calculation.



\## What's Included



\- ✅ \*\*Tool Calling\*\* - The LLM decides which tool to run and when

\- ✅ \*\*Agent Loop\*\* - Repeats until the answer is ready, with a step limit

\- ✅ \*\*Conversation Memory\*\* - The agent remembers earlier messages in a session

\- ✅ \*\*Safe Tools\*\* - Path checks and a math parser built on `ast`

\- ✅ \*\*No Framework\*\* - Only the `openai` Python package, pointed at Groq



\## How It Works



The LLM cannot open files by itself. The agent loop works like this:



1\. The user asks a question.

2\. The LLM replies with a tool request (for example `read\_file("python.md")`).

3\. The Python code runs the tool and sends the result back to the LLM.

4\. This repeats until the LLM gives a final answer, or until the step limit (`MAX\_STEPS = 6`) is reached.



\## Tools



| Tool | What it does |

|---|---|

| `list\_files` | Lists the note files in the `notes/` folder |

| `read\_file` | Reads one note (restricted to the `notes/` folder) |

| `calculator` | Evaluates math with `+ - \* /` using a safe parser (no `eval`) |



\## Safety Choices



\- `read\_file` blocks paths outside `notes/`, so the agent cannot read other files on the computer.

\- The calculator parses expressions with `ast` instead of `eval`, so it cannot run arbitrary code.

\- A step limit prevents infinite tool loops.

\- The API key is read from an environment variable and is never stored in the code.



\## Setup



```powershell

python -m venv .venv

.venv\\Scripts\\Activate.ps1

pip install openai

$env:GROQ\_API\_KEY="your-key-here"

python agent.py

```



Get a free API key at console.groq.com. Put your own `.md` files in the `notes/` folder.



\## Example



```

You: What files do I have in my notes?

&#x20; \[tool] list\_files {}

Agent: You have two note files: math.md and python.md.



You: What is the area of a rectangle 12 by 8? Use my notes and the calculator.

&#x20; \[tool] calculator {'expression': '12 \* 8'}

Agent: The area of a rectangle is length x width, so 12 x 8 = 96.

```



\## What I Learned



\- How tool calling works: the model requests a tool, the code runs it

\- How to build an agent loop with conversation memory

\- Why tools need limits (path checks, safe math, step limits)

\- Why agents must be tested on questions whose answer is not in the data



\## Next Steps



\- Add a quiz-maker tool that turns notes into practice questions

\- Add a tool to save new notes

