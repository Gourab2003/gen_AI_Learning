import os
import re
from collections import Counter
from google.genai import types, Client
from pydantic import BaseModel, Field


client = Client(
    vertexai=True,
    project=os.environ["PROJECT_ID"],
    location="global"
)

class AnswerOnly (BaseModel):
    answer : str | None = Field(description="Only the final answer, with no units or words, e.g. 85 or 14:35")
    
QUESTIONS = [
    ("At loading, a tanker weighs 42,380 kg gross and 14,960 kg empty. At unloading, it weighs "
     "42,310 kg gross and 14,975 kg empty. What is the shortage in kg?", "85"),
    ("A site has 12 gateways. Each serves 18 sensors, except 3 gateways that serve only 10 each. "
     "How many sensors are there?", "192"),
    ("Input costs ₹0.40 per 1,000 tokens and output costs ₹1.60 per 1,000 tokens. A job makes "
     "2,500 calls, each with 800 input and 150 output tokens. What is the total cost in rupees?", "1400"),
    ("4 cameras each record 6 hours a day at 1.5 GB per hour. Storage holds 1,000 GB. "
     "How many full days until storage is full?", "27"),
    ("A sensor sends a reading every 15 minutes, starting at 00:00. How many readings arrive "
     "from 00:00 to 06:00, counting both ends?", "25"),
    ("A truck leaves at 09:40, drives 162 km at 54 km/h, waits 35 minutes at a check post, then "
     "drives 48 km at 36 km/h. At what time does it arrive? Answer as HH:MM.", "14:35"),
]   
 
CONFIG = types.GenerateContentConfig(
    system_instruction="Return only the final answer without any units or words",
    response_mime_type="application/json",
    response_schema=AnswerOnly,
    thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.LOW)
)

def solve(questions: str)->str:
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=questions,
        config=CONFIG
    )
    
    raw = AnswerOnly.model_validate_json(r.text or "")
    return re.sub(r"\.0+$", "", re.sub(r"[^0-9:.]", "", raw.answer or ""))


def mejority(question: str, n: int = 5 )-> tuple[str, float, list[str]]:
    answer = [solve(question) for _ in range(n)]
    best, count = Counter(answer).most_common(1)[0]
    
    return best, count / n, answer


good = 0 

for question, expected in QUESTIONS:
    best, agreement, answers = mejority(question)
    ok = best == expected
    good+= ok
    flag = "  <- review" if agreement < 0.8 else ""
    print(f"{'PASS' if ok else 'FAIL'} {best!r} (expected {expected}) "
          f"agreement {agreement:.0%} {answers}{flag}")


print(f"\nVoting: {good}/{len(QUESTIONS)} using {len(QUESTIONS) * 5} calls")