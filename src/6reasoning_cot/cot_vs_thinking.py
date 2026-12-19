import os 
import re
from google import genai
from google.genai import types
from pydantic import BaseModel, Field



client = genai.Client(
    vertexai=True, project=os.environ["PROJECT_ID"], location="global"
)

class AnswerOnly (BaseModel):
    answer : str | None = Field(description="Only the final answer, with no units or words, e.g. 85 or 14:35")
    
class WithReasoning (BaseModel):
    reasoning: str = Field(description="Work Through the problame step by step.")
    answer: str = Field(description="Only the final answer, with no units or word, e.g. 85 or 14:56.")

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

ONLY = "Return only the final answer, with no units or words."
COT = ("Work through the problem step by step. Then put only the final answer, "
       "with no units.")

MODES = {
    "A direct":     (ONLY, types.ThinkingLevel.MINIMAL, AnswerOnly),
    "B manual CoT": (COT, types.ThinkingLevel.MINIMAL, WithReasoning),
    "C thinking":   (ONLY, types.ThinkingLevel.HIGH, AnswerOnly),
}


RUNS = 3

for name, (instruction, level, schema) in MODES.items():
    good = out_tokens = thought_tokens = 0
    config = types.GenerateContentConfig(
        system_instruction=instruction,
        response_schema=schema.model_json_schema(),
        response_mime_type="application/json",
        thinking_config=types.ThinkingConfig(thinking_level=level),
    )
    for question, expected in QUESTIONS:
        for _ in range(RUNS):
            r = client.models.generate_content(
                model="gemini-3.5-flash-lite", contents=question, config=config
            )
            u = r.usage_metadata
            if u is not None:
                out_tokens += u.candidates_token_count or 0
                thought_tokens += u.thoughts_token_count or 0
            parsed = schema.model_validate_json(r.text or "")
            raw = parsed.answer or ""
            answer = re.sub(r"\.0+$", "", re.sub(r"[^0-9:.]", "", raw))
            if answer == expected:
                good += 1
            else:
                print(f"  {name}: got {answer!r}, expected {expected}")
    n = len(QUESTIONS) * RUNS
    print(f"{name}: {good}/{n}, avg output {out_tokens // n}, avg thinking {thought_tokens // n}\n")