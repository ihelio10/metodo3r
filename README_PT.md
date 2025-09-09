# Agente de IA para Anúncios - Método 3R

Este projeto cria anúncios automaticamente para Google Ads e Facebook Ads usando IA.

## 🚀 Como rodar no Render
1. Crie uma conta em [Render](https://render.com).
2. Clique em **New → Web Service**.
3. Suba este projeto a partir do GitHub ou faça upload do `.zip`.
4. Configure:
   - Runtime: Python 3.10+
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port 10000`
5. Defina variáveis de ambiente:
   - `OPENAI_API_KEY` = sua chave da OpenAI
   - `LLM_MODEL` = gpt-4o-mini (ou outro modelo disponível)

Ao finalizar o deploy, você terá uma URL pública, ex:
```
https://metodo3r-ads-agent.onrender.com
```

## 🔗 Endpoints
- `POST /generate_ad` → Gera 5 variações de anúncios

### Exemplo de requisição
```json
{
  "marca": "Método 3R - Reduzir, Restaurar e Revitalizar",
  "objetivo": "Conversão",
  "publico_alvo": "Adultos interessados em saúde preventiva e bem-estar",
  "landing_page": "https://seudominio.com/metodo-3r",
  "tom": "educativo",
  "lingua": "pt-BR"
}
```

## 📌 Integração com Make
- No Make, use um módulo **HTTP POST** para chamar o endpoint `/generate_ad` com os dados acima.
- Direcione a saída para Google Docs, Sheets, Email ou até Canva.
