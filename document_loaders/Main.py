from dotenv import load_dotenv
from langchain_mistralai import ChatMistralAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()
data=PyPDFLoader("document loaders/deeplearning.pdf").load()
docs= data.load()
splitter=RecursiveCharacterTextSplitter(
chunk_size=1000,
chunk_overlap=200
)
chunks=splitter.split_documents(docs)

chunks=splitter.split_documents(data)
template=ChatPromptTemplate.from_messages(
[
("system","You are a AI that summarises that summarises the following text"),
("human","{data}")]
)

model = ChatMistralAI(model="mistral-small-latest", temperature=0.7)
prompt=template.format_prompt(data=docs)
result =model.invoke(prompt)
print(result.content)
