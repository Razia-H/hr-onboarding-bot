"""
rag_pipeline.py
---------------
Loads HR documents from /data, chunks them, embeds them into a Chroma
vector store, and exposes retrieve() + generate_answer() for agents to use.
"""

from pathlib import Path
from langchain_community.document_loaders import TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

from copilot_client import ask_copilot

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class RAGPipeline:
    def __init__(self):
        self.embeddings = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vectorstore = None

    def build(self):
        """Load all .txt files from /data, chunk, and index into Chroma."""
        docs = []
        for file in DATA_DIR.glob("*.txt"):
            loader = TextLoader(str(file), encoding="utf-8")
            docs.extend(loader.load())

        if not docs:
            raise FileNotFoundError(f"No .txt files found in {DATA_DIR}")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100,
        )
        chunks = splitter.split_documents(docs)

        self.vectorstore = Chroma.from_documents(
            chunks,
            embedding=self.embeddings,
            collection_name="hr_docs",
        )
        return len(chunks)

    def retrieve(self, query: str, k: int = 4) -> str:
        """Return top-k relevant chunks as a single string."""
        if not self.vectorstore:
            return ""
        results = self.vectorstore.similarity_search(query, k=k)
        return "\n\n---\n\n".join([r.page_content for r in results])

    def generate_answer(self, query: str, system_prompt: str = "") -> str:
        """
        Full RAG pipeline: retrieve context → build prompt → send to Groq.
        Accepts an optional system_prompt so specialist agents can keep
        their persona while still using grounded context.
        """
        context = self.retrieve(query)

        base_system = system_prompt or (
            "You are an HR onboarding assistant. "
            "Answer questions only using the provided context."
        )

        prompt = f"""{base_system}

Use ONLY the context below to answer the question.
If the answer is not in the context, say "I don't have that information in our HR documents — please contact hr@company.com."

CONTEXT:
{context}

QUESTION:
{query}

ANSWER:"""

        return ask_copilot(prompt)