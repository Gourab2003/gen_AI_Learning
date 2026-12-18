import os
from google import genai

client = genai.Client(
    vertexai=True, project=os.environ["PROJECT_ID"], location="global"
)

signature = """Thx & Rgds,
            Manisha S. | Sr. Mgr - BioMedicale
            Acme Carbon Pvt Ltd, Howrah
            manisha.senapati143(at)gmail.com / +91 9635005440"""
            
prompt = f"Get the details from this {signature}"

for i in range(3):
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt
    )
    print(f"---run {i+1}---\n{r.text}")
    usage = r.usage_metadata
    print("in:", usage.prompt_token_count if usage else None,
          "out:", usage.candidates_token_count if usage and usage.candidates_token_count is not None else None)