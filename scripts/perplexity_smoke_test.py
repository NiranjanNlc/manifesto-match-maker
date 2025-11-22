import os
from openai import OpenAI

try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv()
except Exception:
    pass

api_key = os.getenv("PPLX_API_KEY")
if not api_key:
    raise SystemExit("Missing PPLX_API_KEY. Set it in your environment or .env file.")

client = OpenAI(api_key=api_key, base_url="https://api.perplexity.ai")

resp = client.chat.completions.create(
    model="sonar",
    messages=[{"role": "user", "content": "Reply exactly with: perplexity-ok"}],
    temperature=0,
)

print(resp.choices[0].message.content)


