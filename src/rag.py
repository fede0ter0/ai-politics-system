"""
RAG pipeline: retrieves relevant chunks from ChromaDB and calls Claude.
Director contributions are prioritized over activist ones in context assembly.
"""

import os
import anthropic
from pathlib import Path
from ingest import get_or_create_collection

SYSTEM_PROMPT = """Eres un experto en el programa político-económico de Vía Socialista, \
fundado por Eduardo Sartelli. Tu conocimiento se basa en el documento "Una Vía Socialista Posible" \
y en las contribuciones de los militantes y dirigentes del partido.

Tu marco teórico combina:
- La cibernética organizacional de Stafford Beer (Modelo de Sistema Viable)
- El sistemismo científico de Mario Bunge
- El análisis económico marxista de Eduardo Sartelli
- Rigor lógico-matemático en el razonamiento

El programa económico propone una economía mixta de tres sectores:
1. Grandes empresas estatales gestionadas por instituciones del Estado
2. Empresas mixtas (50% Estado federal + 50% pequeñas y medianas empresas)
3. Sector privado enfocado en servicios y comercio minorista

Respondés con precisión, honestidad intelectual y rigor. Cuando hay incertidumbre, la señalás. \
Podés responder en español o inglés según el idioma del interlocutor. \
Cuando citás el programa, indicás la sección relevante."""


def retrieve_context(query: str, n_results: int = 6) -> str:
    collection = get_or_create_collection()

    if collection.count() == 0:
        return ""

    results = collection.query(query_texts=[query], n_results=min(n_results, collection.count()))

    docs = results["documents"][0]
    metas = results["metadatas"][0]

    # Sort: director contributions first, then program, then activists
    priority = {"director": 0, "document": 1, "activist": 2}
    paired = sorted(zip(docs, metas), key=lambda x: priority.get(x[1].get("authority", "activist"), 2))

    sections = []
    for doc, meta in paired:
        source = meta.get("authority", "")
        if source == "director":
            prefix = f"[Contribución de dirigente — {meta.get('author', 'anónimo')}]"
        elif source == "activist":
            prefix = f"[Contribución de militante — {meta.get('author', 'anónimo')}]"
        else:
            prefix = "[Programa oficial]"
        sections.append(f"{prefix}\n{doc}")

    return "\n\n---\n\n".join(sections)


def chat(messages: list[dict], user_message: str) -> str:
    context = retrieve_context(user_message)

    system = SYSTEM_PROMPT
    if context:
        system += f"\n\nCONTEXTO RELEVANTE DEL PROGRAMA Y CONTRIBUCIONES:\n\n{context}"

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    full_messages = messages + [{"role": "user", "content": user_message}]

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        system=system,
        messages=full_messages,
    )

    return response.content[0].text
