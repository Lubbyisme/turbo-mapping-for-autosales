from typing import List, Dict, Optional, Tuple
import numpy as np
from app.core.config import settings
import os


class EmbeddingService:
    def __init__(self):
        self.model = None
        self.chroma_client = None
        self.collection = None
        self.initialized = False

    def initialize(self):
        if self.initialized:
            return

        # 懒加载重依赖：仅在真正需要向量检索时才导入 sentence-transformers / chromadb
        from sentence_transformers import SentenceTransformer
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        print("🔄 正在加载Embedding模型 (m3e-base)...")
        try:
            self.model = SentenceTransformer(settings.EMBEDDING_MODEL, device=settings.EMBEDDING_DEVICE)
            print("✅ Embedding模型加载成功")
        except Exception as e:
            print(f"⚠️ 模型加载失败，使用默认模型: {e}")
            self.model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2", device=settings.EMBEDDING_DEVICE)

        print("🔄 正在初始化向量数据库...")
        self.chroma_client = chromadb.Client(ChromaSettings(
            persist_directory=settings.CHROMA_DB_PATH,
            anonymized_telemetry=False
        ))

        try:
            self.collection = self.chroma_client.get_collection("candidates")
        except:
            self.collection = self.chroma_client.create_collection("candidates")

        self.initialized = True
        print("✅ 向量数据库初始化成功")

    def encode(self, texts: List[str]) -> np.ndarray:
        if not self.initialized:
            self.initialize()
        return self.model.encode(texts, batch_size=settings.EMBEDDING_BATCH_SIZE)

    def encode_single(self, text: str) -> np.ndarray:
        if not self.initialized:
            self.initialize()
        return self.model.encode([text])[0]

    def add_to_collection(self, id: str, text: str, metadata: Dict):
        if not self.initialized:
            self.initialize()

        embedding = self.encode_single(text)
        self.collection.add(
            ids=[id],
            embeddings=[embedding.tolist()],
            documents=[text],
            metadatas=[metadata]
        )

    def search(self, query: str, limit: int = 10, filters: Dict = None) -> List[Dict]:
        if not self.initialized:
            self.initialize()

        query_embedding = self.encode_single(query)

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=limit,
            where=filters
        )

        search_results = []
        if results and results["ids"]:
            for i, doc_id in enumerate(results["ids"][0]):
                search_results.append({
                    "id": doc_id,
                    "document": results["documents"][0][i] if results["documents"] else None,
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else None,
                    "distance": results["distances"][0][i] if results["distances"] else None
                })

        return search_results

    def delete(self, id: str):
        if not self.initialized:
            self.initialize()
        self.collection.delete(ids=[id])

    def count(self) -> int:
        if not self.initialized:
            self.initialize()
        return self.collection.count()


embedding_service = EmbeddingService()
