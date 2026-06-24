from langchain_community.document_loaders  import WebBaseLoader
url="https://www.apple.com/in/macbook-air/?afid=p240%7Cgo~cmp-11116556120~adg-109516736379~ad-799103666860_kwd-10778630~dev-c~ext-336661757615~prd-~mca-~nt-search&cid=aos-in-kwgo-txt-brand-brand--"

docs= WebBaseLoader(url).load()
print(docs[0].page_content)