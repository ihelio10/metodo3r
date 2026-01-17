from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import httpx
import googlemaps
from typing import List, Dict, Any

app = FastAPI()

LLM_API_KEY = os.getenv("OPENAI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")

gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY) if GOOGLE_MAPS_API_KEY else None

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

@app.post("/search_companies")
async def search_companies(search: CompanySearch):
    if not GOOGLE_MAPS_API_KEY:
        raise HTTPException(status_code=500, detail="Google Maps API key not configured")

    try:
        # Perform text search on Google Places API
        query = f"{search.segmento} in {search.localidade}"
        places_result = gmaps.places(query=query, language='pt-BR')

        companies = []
        seen = set()  # For deduplication

        for place in places_result.get('results', []):
            # Extract relevant data
            name = place.get('name', '')
            address = place.get('formatted_address', '')
            place_id = place.get('place_id', '')

            # Skip if missing essential data
            if not name or not address or not place_id:
                continue

            # Create unique key for deduplication
            unique_key = (name.lower(), address.lower())

            if unique_key in seen:
                continue

            seen.add(unique_key)

            # Extract city from address (simplified approach)
            address_parts = address.split(',')
            city = address_parts[-2].strip() if len(address_parts) >= 2 else search.localidade

            # Construct Google Maps URL
            maps_url = f"https://www.google.com/maps/place/?q=place_id:{place_id}"

            company_data = {
                "nome": name,
                "segmento": search.segmento,
                "cidade": city,
                "endereco": address,
                "google_maps_link": maps_url
            }

            companies.append(company_data)

        total_found = len(companies)

        return {
            "total_encontradas": total_found,
            "mensagem": f"Foram encontradas {total_found} empresas do segmento '{search.segmento}' em {search.localidade}.",
            "empresas": companies
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erro na busca: {str(e)}")
