from langchain_community.document_loaders import PyMuPDFLoader

from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_openai import OpenAIEmbeddings

from langchain_community.vectorstores import FAISS

loader = PyMuPDFLoader(
    "data/서울특별시교육청 학생안전 매뉴얼(2025).pdf"
)

docs = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=150
)

chunks = splitter.split_documents(docs)

embedding = OpenAIEmbeddings()

db = FAISS.from_documents(
    chunks,
    embedding
)

db.save_local("data/faiss_index")