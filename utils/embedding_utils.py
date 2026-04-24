from pathlib import Path
from typing import Any, Dict, Optional

import faiss  # type: ignore
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
try:
    from zhipuai import ZhipuAI  # type: ignore
except Exception:  # pragma: no cover
    ZhipuAI = None  # type: ignore


def _build_openai_embedding(settings: Dict[str, Any]):
    vs_cfg = settings.get("vectorstore", {})
    api_key = vs_cfg.get("embedding_api_key") or settings.get("models", {}).get("openai", {}).get("api_key")
    base_url = vs_cfg.get("embedding_api_base") or settings.get("models", {}).get("openai", {}).get("api_base") or None
    kwargs: Dict[str, Any] = {}
    if api_key:
        kwargs["api_key"] = api_key
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAIEmbeddings(**kwargs)


def _build_glm_embedding(settings: Dict[str, Any]):
    # 为了示例简化：真实项目可以封装成 LangChain Embeddings 接口
    # 这里可以在面试中说明“如何把 GLM Embedding 封装进 LangChain”
    if ZhipuAI is None:
        raise RuntimeError("zhipuai package not installed; cannot use glm embedding.")
    client = ZhipuAI(api_key=settings.get("models", {}).get("glm", {}).get("api_key", ""))

    class GLMEmbeddingWrapper:
        def embed_query(self, text: str):
            resp = client.embeddings.create(model="embedding-2", input=text)
            return resp.data[0].embedding

        def embed_documents(self, texts):
            return [self.embed_query(t) for t in texts]

    return GLMEmbeddingWrapper()


def init_vector_store(settings: Dict[str, Any], db_conn: Optional[Any] = None) -> FAISS:
    """初始化 FAISS 向量库。

    选型理由：FAISS 在大规模相似度检索上的性能更好，工业界较常用，利于面试时展开性能优化话题。
    """
    vs_cfg = settings.get("vectorstore", {})
    provider = vs_cfg.get("embedding_provider", "openai")
    index_path = Path(vs_cfg.get("faiss_index_path", "data/faiss_index.bin"))
    index_path.parent.mkdir(parents=True, exist_ok=True)

    if provider == "openai":
        embedding = _build_openai_embedding(settings)
    elif provider == "glm":
        embedding = _build_glm_embedding(settings)
    else:
        embedding = _build_openai_embedding(settings)

    if index_path.exists():
        return FAISS.load_local(
            folder_path=str(index_path.parent),
            embeddings=embedding,
            index_name=index_path.name,
            allow_dangerous_deserialization=True,
        )

    # 新建空索引
    index = faiss.IndexFlatL2(1536)
    return FAISS(embedding_function=embedding, index=index, docstore={}, index_to_docstore_id={})

