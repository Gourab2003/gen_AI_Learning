import os
from google import genai
from google.genai import types

client = genai.Client(
    vertexai=True, project=os.environ["PROJECT_ID"], location="global"
)

SYSTEM = """You extract contact details from email signatures.
Return only these four line: name, company, role, email with lebels.
If any details is missing, write null. Never guess."""

def extract(signature: str)-> str:
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=signature,
        config=types.GenerateContentConfig(system_instruction=SYSTEM)
    )
    return r.text or ""

print(extract("""Thx & Rgds,
Priya S. | Sr. Mgr - Procurement
Acme Carbon Pvt Ltd, Haldia
priya.s(at)acme-example.com"""))

print("=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=")

print(extract("Regards, Rahul\nSent from my phone"))