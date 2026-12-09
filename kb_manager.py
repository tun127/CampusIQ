import os
import json
import tempfile

try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

from langchain_community.vectorstores import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document

from config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    EMBEDDING_MODEL_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    DOCUMENTS_DIR,
    DASHSCOPE_API_KEY,
    EMBEDDING_MODEL,
)

META_FILE = os.path.join(CHROMA_DIR, "kb_meta.json")

_embeddings = None
_chroma_db = None
_embeddings_error = None
_embedding_provider = None


class DashScopeEmbeddings:
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or DASHSCOPE_API_KEY
        self.model = model or EMBEDDING_MODEL
        self._client = None

    def _get_client(self):
        if self._client is None:
            import dashscope
            dashscope.api_key = self.api_key
            from dashscope import TextEmbedding
            self._client = TextEmbedding
        return self._client

    def embed_documents(self, texts):
        TextEmbedding = self._get_client()
        batch_size = 25
        all_embeddings = []
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            result = TextEmbedding.call(
                model=self.model,
                input=batch,
                text_type="document"
            )
            if result.status_code == 200:
                all_embeddings.extend([item["embedding"] for item in result.output["embeddings"]])
            else:
                raise RuntimeError(f"DashScope嵌入API调用失败: {result.message}")
        return all_embeddings

    def embed_query(self, text):
        TextEmbedding = self._get_client()
        result = TextEmbedding.call(
            model=self.model,
            input=[text],
            text_type="query"
        )
        if result.status_code == 200:
            return result.output["embeddings"][0]["embedding"]
        else:
            raise RuntimeError(f"DashScope嵌入API调用失败: {result.message}")


def load_embeddings():
    global _embeddings, _embeddings_error, _embedding_provider
    if _embeddings is not None:
        return _embeddings
    if _embeddings_error is not None:
        raise RuntimeError(_embeddings_error)

    errors = []

    if DASHSCOPE_API_KEY:
        try:
            _embeddings = DashScopeEmbeddings()
            _embedding_provider = "dashscope"
            return _embeddings
        except Exception as e:
            errors.append(f"DashScope嵌入API加载失败: {str(e)[:100]}")

    try:
        model_kwargs = {"device": "cpu"}
        encode_kwargs = {"normalize_embeddings": True}
        _embeddings = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL_NAME,
            model_kwargs=model_kwargs,
            encode_kwargs=encode_kwargs,
        )
        _embedding_provider = "huggingface"
        return _embeddings
    except Exception as e:
        errors.append(f"本地嵌入模型加载失败: {str(e)[:100]}")

    _embeddings_error = "；".join(errors) if errors else "没有可用的嵌入方案"
    raise RuntimeError(f"嵌入模型加载失败：{_embeddings_error}")


def init_chroma():
    global _chroma_db
    if _chroma_db is not None:
        return _chroma_db

    os.makedirs(CHROMA_DIR, exist_ok=True)
    embeddings = load_embeddings()
    _chroma_db = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=CHROMA_DIR,
    )
    return _chroma_db


def reset_chroma():
    global _chroma_db
    _chroma_db = None
    _save_meta({"files": []})


def get_embeddings_status():
    if _embeddings is not None:
        provider_name = "本地模型" if _embedding_provider == "huggingface" else "DashScope API"
        return f"ready ({provider_name})"
    if _embeddings_error is not None:
        return f"error: {_embeddings_error}"
    return "not_loaded"


def _load_meta():
    if os.path.exists(META_FILE):
        try:
            with open(META_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"files": []}


def _save_meta(meta):
    os.makedirs(CHROMA_DIR, exist_ok=True)
    try:
        with open(META_FILE, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_uploaded_files():
    meta = _load_meta()
    return meta.get("files", [])


def _add_file_meta(filename, chunk_count):
    meta = _load_meta()
    files = meta.get("files", [])
    existing = [f for f in files if f["name"] == filename]
    if existing:
        existing[0]["chunk_count"] = chunk_count
        existing[0]["status"] = "已索引"
    else:
        from datetime import datetime
        files.append({
            "name": filename,
            "chunk_count": chunk_count,
            "upload_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "已索引",
        })
    meta["files"] = files
    _save_meta(meta)


def _remove_file_meta(filename):
    meta = _load_meta()
    files = [f for f in meta.get("files", []) if f["name"] != filename]
    meta["files"] = files
    _save_meta(meta)


def get_text_splitter():
    return RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""],
    )


def add_document(uploaded_file) -> dict:
    filename = uploaded_file.name
    file_ext = os.path.splitext(filename)[1].lower()

    existing_files = get_uploaded_files()
    if any(f["name"] == filename for f in existing_files):
        return {"status": "error", "message": f"文件 {filename} 已存在，请勿重复上传"}

    with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
        tmp_file.write(uploaded_file.getbuffer())
        tmp_path = tmp_file.name

    try:
        if file_ext == ".pdf":
            loader = PyPDFLoader(tmp_path)
        elif file_ext in (".txt", ".md"):
            loader = TextLoader(tmp_path, encoding="utf-8")
        else:
            return {"status": "error", "message": f"不支持的文件格式: {file_ext}"}

        documents = loader.load()
        if not documents or all(not doc.page_content.strip() for doc in documents):
            return {"status": "error", "message": "文档内容为空，无法提取有效文本"}

        text_splitter = get_text_splitter()
        chunks = text_splitter.split_documents(documents)

        if not chunks:
            return {"status": "error", "message": "文档切分失败，没有生成有效的知识切片"}

        for chunk in chunks:
            chunk.metadata["source"] = filename

        chroma_db = init_chroma()
        batch_size = 20
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            chroma_db.add_documents(batch)

        _add_file_meta(filename, len(chunks))

        return {
            "status": "success",
            "doc_count": len(get_uploaded_files()),
            "chunk_count": len(chunks),
            "filename": filename,
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


def remove_document(filename: str) -> bool:
    try:
        chroma_db = init_chroma()
        chroma_db.delete(where={"source": filename})
        _remove_file_meta(filename)
        return True
    except Exception:
        return False


def rebuild_knowledge_base():
    global _chroma_db
    import shutil

    try:
        if _chroma_db is not None:
            try:
                _chroma_db.delete_collection()
            except Exception:
                pass
            _chroma_db = None

        if os.path.exists(CHROMA_DIR):
            shutil.rmtree(CHROMA_DIR, ignore_errors=True)

        os.makedirs(CHROMA_DIR, exist_ok=True)
        _save_meta({"files": []})
        return True
    except Exception:
        return False


def get_retriever(k: int = 4):
    chroma_db = init_chroma()
    return chroma_db.as_retriever(search_kwargs={"k": k})


def get_kb_stats(force_init=False) -> dict:
    total_chunks = 0
    if force_init:
        try:
            chroma_db = init_chroma()
            collection = chroma_db._collection
            total_chunks = collection.count()
        except Exception:
            total_chunks = 0

    files = get_uploaded_files()
    doc_count = len(files)

    return {
        "docs": doc_count,
        "chunks": total_chunks if force_init else sum(f.get("chunk_count", 0) for f in files),
        "embeddings_status": get_embeddings_status(),
        "files": files,
    }


def check_kb_empty():
    try:
        chroma_db = init_chroma()
        collection = chroma_db._collection
        return collection.count() == 0
    except Exception:
        return True


def preload_documents_from_dir():
    if not os.path.exists(DOCUMENTS_DIR):
        return 0

    loaded_count = 0
    existing_files = {f["name"] for f in get_uploaded_files()}

    for fname in os.listdir(DOCUMENTS_DIR):
        if fname in existing_files:
            continue
        fpath = os.path.join(DOCUMENTS_DIR, fname)
        if not os.path.isfile(fpath):
            continue

        ext = os.path.splitext(fname)[1].lower()
        if ext not in (".txt", ".md", ".pdf"):
            continue

        try:
            if ext == ".pdf":
                loader = PyPDFLoader(fpath)
            else:
                loader = TextLoader(fpath, encoding="utf-8")

            documents = loader.load()
            if not documents:
                continue

            text_splitter = get_text_splitter()
            chunks = text_splitter.split_documents(documents)
            if not chunks:
                continue

            for chunk in chunks:
                chunk.metadata["source"] = fname

            chroma_db = init_chroma()
            batch_size = 20
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i + batch_size]
                chroma_db.add_documents(batch)
            _add_file_meta(fname, len(chunks))
            loaded_count += 1
        except Exception:
            continue

    return loaded_count
