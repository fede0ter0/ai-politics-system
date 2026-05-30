# AI Politics System — Vía Socialista

Asistente conversacional experto en el programa político-económico de **Vía Socialista**, fundado por Eduardo Sartelli. Combina recuperación de información (RAG) sobre el documento *"Una Vía Socialista Posible"* con contribuciones jerárquicas de dirigentes y militantes del partido.

## Marco teórico

- **Stafford Beer** — Modelo de Sistema Viable (cibernética organizacional)
- **Mario Bunge** — sistemismo científico y rigor lógico-matemático
- **Eduardo Sartelli** — programa de economía mixta para Argentina

## Programa económico

El programa propone una economía mixta de tres sectores:

1. **Grandes empresas estatales** — gestionadas por instituciones del Estado
2. **Empresas mixtas** — 50% Estado federal + 50% pequeñas y medianas empresas
3. **Sector privado** — enfocado en servicios y comercio minorista

## Arquitectura

```
ai-politics-system/
├── data/programa.pdf       # "Una Vía Socialista Posible" (Sartelli)
├── chroma_db/              # vector store con 151 fragmentos del programa
├── src/
│   ├── ingest.py           # PDF → chunks → ChromaDB
│   ├── rag.py              # recuperación + llamada a Claude
│   └── app.py              # interfaz web (Gradio)
├── venv/                   # entorno virtual Python
├── requirements.txt
└── .env                    # ANTHROPIC_API_KEY (no versionado)
```

**Stack:** Python · Anthropic Claude · ChromaDB · Gradio

## Instalación

```bash
git clone <repo>
cd ai-politics-system

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Editá .env y agregá tu ANTHROPIC_API_KEY
```

## Uso

```bash
venv/bin/python src/app.py
```

Abrí **http://localhost:7860** en el navegador.

### Tabs disponibles

- **Chat** — preguntá sobre el programa, la propuesta económica, las medidas del primer mandato, el diagnóstico de Argentina, etc.
- **Agregar conocimiento** — dirigentes y militantes cargan contribuciones que el asistente incorpora como contexto. Las contribuciones de **dirigentes** tienen prioridad sobre las de militantes de base.

## Jerarquía de conocimiento

El contexto que recibe el LLM se ordena por autoridad:

1. Contribuciones de **dirigentes**
2. **Programa oficial** (documento)
3. Contribuciones de **militantes de base**

## Roadmap

- [ ] Fase 2: grafo de personas y relaciones con Neo4j + GraphQL
- [ ] Autenticación por rol (dirigente / militante)
- [ ] Interfaz de revisión y aprobación de contribuciones
- [ ] Modelo de Sistema Viable aplicado a la estructura organizativa del partido
