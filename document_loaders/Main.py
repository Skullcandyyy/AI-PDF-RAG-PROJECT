import os  # ✅ Add this import
from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

# ✅ Fix: Build path relative to THIS script's location, not the terminal's CWD
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
pdf_path = os.path.join(BASE_DIR, "deeplearning.pdf")

data = PyPDFLoader(pdf_path).load()
docs = data
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
chunks = splitter.split_documents(docs)

template = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a AI that summarises the following text"),
        ("human", "{data}")
    ]
)

model = ChatMistralAI(model="mistral-small-latest", temperature=0.7)

summaries = []
for chunk in chunks:
    prompt = template.format_prompt(data=chunk.page_content)
    result = model.invoke(prompt)
    summaries.append(result.content)

print("\n\n".join(summaries))