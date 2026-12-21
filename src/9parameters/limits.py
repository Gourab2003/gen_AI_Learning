import os 
from google.genai import types, Client
from pydantic import BaseModel, Field, ValidationError

client = Client(vertexai=True, location="global", project=os.environ["PROJECT_ID"])

class Answer_only(BaseModel):
    answer: str | None = Field(description="Only the final answer, with no units or words, e.g. 85 or 14:35")
    
class WithReasoning(BaseModel):
    reasoning : str = Field(description="Work Through the problame step by step.")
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

question = QUESTIONS[5][0]   

def run(label: str, config:types.GenerateContentConfig, schema=None)-> None:
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=question, config=config
    )
    u = r.usage_metadata
    print(f"\n{label}")
    print("  finish_reason:", r.candidates[0].finish_reason if r.candidates else None)
    print(
        "  tokens: output",
        u.candidates_token_count if u is not None else None,
        "thinking",
        u.thoughts_token_count if u is not None else None,
    )
    print("  text:", repr(r.text))
    
    if schema :
        try:
            print("parsed:", schema.model_validate_json(r.text or ""))
        except ValidationError:
            print("  VALIDATION FAILED: the JSON was cut off")





run("1. no limit", types.GenerateContentConfig(
    response_mime_type="application/json", response_schema=WithReasoning), WithReasoning)

# 2. Same, but too small a limit
run("2. max 60 tokens", 
    types.GenerateContentConfig(
        response_mime_type="application/json", 
        response_schema=WithReasoning,
        max_output_tokens=60), 
    WithReasoning)

run("3. thinking high, max 200", types.GenerateContentConfig(
    response_mime_type="application/json", response_schema=Answer_only,
    thinking_config=types.ThinkingConfig(thinking_level=types.ThinkingLevel.HIGH),
    max_output_tokens=200), Answer_only)



run("4. stop at first line break", types.GenerateContentConfig(
    system_instruction="Work through it step by step, one step per line.",
    stop_sequences=["\n"]))