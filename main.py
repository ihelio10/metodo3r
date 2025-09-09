from fastapi import FastAPI
from pydantic import BaseModel
import os
import httpx

app = FastAPI()

LLM_API_KEY = os.getenv("OPENAI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")

class Brief(BaseModel):
    marca: str
    objetivo: str
    publico_alvo: str
    landing_page: str
    tom: str
    lingua: str

async def call_llm(prompt: str) -> str:
    headers = {"Authorization": f"Bearer {LLM_API_KEY}"}
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.openai.com/v1/chat/completions",
            headers=headers,
            json={
                "model": LLM_MODEL,
                "messages": [{"role": "system", "content": "Você é um criador de anúncios."},
                             {"role": "user", "content": prompt}],
            }
        )
        data = response.json()
        return data["choices"][0]["message"]["content"]

@app.post("/generate_ad")
async def generate_ad(brief: Brief):
    prompt = f"""Crie 5 variações de anúncios para {brief.marca}.
Objetivo: {brief.objetivo}.
Público-alvo: {brief.publico_alvo}.
Landing page: {brief.landing_page}.
Tom: {brief.tom}.
Idioma: {brief.lingua}.
Inclua títulos, descrições, CTA e disclaimer de saúde."""
    ads = await call_llm(prompt)
    return {"ads": ads}
