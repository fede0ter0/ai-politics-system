"""
Gradio web UI for the Vía Socialista chatbot.
Includes a chat tab and a knowledge contribution tab (directors/activists).
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")

sys.path.insert(0, str(Path(__file__).parent))

import gradio as gr
from ingest import ingest_pdf, add_knowledge_entry
from rag import chat

PDF_PATH = Path(__file__).parent.parent / "data" / "programa.pdf"

ingest_pdf(PDF_PATH)


def respond(message: str, history: list) -> str:
    anthropic_messages = []
    for entry in history:
        if isinstance(entry, dict):
            if entry.get("role") in ("user", "assistant"):
                anthropic_messages.append({"role": entry["role"], "content": entry["content"]})
        elif isinstance(entry, (list, tuple)) and len(entry) == 2:
            user_msg, bot_msg = entry
            if user_msg:
                anthropic_messages.append({"role": "user", "content": str(user_msg)})
            if bot_msg:
                anthropic_messages.append({"role": "assistant", "content": str(bot_msg)})
    return chat(anthropic_messages, message)


def add_contribution(text: str, author: str, role: str, topic: str) -> str:
    if not text.strip() or not author.strip():
        return "Por favor completá el texto y tu nombre."
    entry_id = add_knowledge_entry(text.strip(), author.strip(), role, topic.strip())
    label = "Dirigente" if role == "director" else "Militante"
    return f"Contribución registrada ({label}). ID: {entry_id}"


with gr.Blocks(title="Vía Socialista — Asistente del Programa") as demo:
    gr.Markdown(
        """# Vía Socialista — Asistente del Programa

Experto en el programa de Eduardo Sartelli. Preguntá sobre la propuesta económica,
el socialismo, el diagnóstico de Argentina y la perspectiva general.

*Basado en "Una Vía Socialista Posible" + contribuciones del partido.*"""
    )

    with gr.Tabs():
        with gr.Tab("Chat"):
            gr.ChatInterface(
                fn=respond,
                examples=[
                    "¿Qué es el socialismo según Vía Socialista?",
                    "Explicame la propuesta de economía mixta",
                    "¿Cuáles son las medidas del primer mandato?",
                    "¿Cómo se relaciona el programa con el Modelo de Sistema Viable de Beer?",
                    "¿Cuál es el diagnóstico económico de Argentina?",
                ],
            )

        with gr.Tab("Agregar conocimiento"):
            gr.Markdown(
                """### Contribuciones al programa

Los **dirigentes** tienen prioridad sobre los militantes en el contexto que recibe el asistente."""
            )
            with gr.Row():
                author_input = gr.Textbox(label="Tu nombre", placeholder="Nombre completo")
                role_input = gr.Radio(
                    choices=[("Dirigente", "director"), ("Militante de base", "activist")],
                    value="activist",
                    label="Rol",
                )
            topic_input = gr.Textbox(
                label="Tema (opcional)",
                placeholder="ej: economía mixta, primer mandato...",
            )
            text_input = gr.Textbox(
                label="Contribución",
                placeholder="Escribí tu aporte, aclaración o desarrollo del programa...",
                lines=6,
            )
            submit_btn = gr.Button("Enviar contribución", variant="primary")
            result_output = gr.Textbox(label="Resultado", interactive=False)

            submit_btn.click(
                fn=add_contribution,
                inputs=[text_input, author_input, role_input, topic_input],
                outputs=result_output,
            )

if __name__ == "__main__":
    demo.launch()
