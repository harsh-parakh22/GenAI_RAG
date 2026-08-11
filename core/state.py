class AppState:
    def __init__(self):
        self.index = None  # FAISS vectorstore, set after upload
        self.pages_loaded: int = 0
        self.chunk_count: int = 0
        self.filename: str = ""
        self.is_indexed: bool = False

    def reset(self):
        self.index = None
        self.pages_loaded = 0
        self.chunk_count = 0
        self.filename = ""
        self.is_indexed = False


rag_state = AppState()
