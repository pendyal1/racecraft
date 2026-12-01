"""Read-only live access probe. No credentials are printed or written."""
import os
from google import genai
from google.genai import types
client=genai.Client(enterprise=True,project=os.getenv('GOOGLE_CLOUD_PROJECT','ieor-4570-f26-ap4839'),location='global',http_options=types.HttpOptions(api_version='v1',timeout=20000))
response=client.models.generate_content(model=os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite'),contents='Return only the word READY.',config=types.GenerateContentConfig(max_output_tokens=20,temperature=0))
print(response.text)
client.close()
