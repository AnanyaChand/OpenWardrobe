#SEARCH
import os
from dotenv import load_dotenv
#to convert the search query into a vector before searching 
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_pinecone import PineconeVectorStore
load_dotenv()

#same model to search and for embedding(*imp-use same model,else embedding wont work)
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2-preview",
    output_dimensionality=768
)

vectorstore = PineconeVectorStore(
    index_name=os.getenv("PINECONE_INDEX"),
    embedding=embeddings
)
#as_retriever(k=4) means — when searching, return the 4 most relevant chunks.
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

#builds a search query from the user's inputs. 
#for example: "female trendy outfit rules for college fest"

def get_fashion_rules(occasion, vibe, gender):
    query = f"{gender} {vibe} outfit rules for {occasion}"
#searches Pinecone with that query. gets back 4 most relevant chunks from your fashion_rules.txt. joins them into one big string and returns it.
    docs = retriever.invoke(query)
    return "\n".join([d.page_content for d in docs])