import httpx
from .config import settings
from .rag import summarize

async def generate(prompt: str, context: str = "") -> tuple[str, str]:
    """Return (answer, provider). Uses an OpenAI-compatible API when configured; otherwise a clearly labelled local engine."""
    if settings.llm_api_key and settings.llm_provider != "local":
        try:
            async with httpx.AsyncClient(timeout=45) as client:
                response = await client.post(
                    f"{settings.llm_base_url.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                    json={"model": settings.llm_model, "temperature": 0.3, "messages": [
                        {"role":"system","content":"You are NEXUS AI by Vinay. Answer clearly, use supplied context, and cite uncertainty."},
                        {"role":"user","content":f"Context:\n{context[:12000]}\n\nRequest:\n{prompt}"}]})
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"], settings.llm_provider
        except Exception:
            pass
    if context:
        return (f"Based on your knowledge base:\n\n{summarize(context, 5)}\n\n"
                f"For your request — {prompt} — the most relevant evidence is shown in the sources. "
                "Configure LLM_API_KEY for full generative reasoning."), "local-rag"
    return (f"I understood your goal: {prompt}\n\nI can plan it, search your uploaded knowledge, "
            "execute approved steps and generate a report. Upload documents for grounded answers, "
            "or configure LLM_API_KEY for full generative reasoning."), "local"
