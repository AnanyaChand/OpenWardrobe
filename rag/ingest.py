#RAG
#imports a tool that can read text files.TextLoader opens the text file and loads it.
from langchain_community.document_loaders import TextLoader
#imports a tool that cuts long text into smaller chunks,because Pinecone stores small pieces.
from langchain_text_splitters import RecursiveCharacterTextSplitter
#to convert text to numbers
from langchain_google_genai import GoogleGenerativeAIEmbeddings
#It takes the chunks and their corresponding vector embeddings and uploads them to your Pinecone index
from langchain_pinecone import PineconeVectorStore
#reads .env and loads all api keys into memory
from dotenv import load_dotenv
load_dotenv()

loader = TextLoader("data/fashion_rules.txt", encoding="utf-8")
docs = loader.load()
#Vector databases cannot process massive documents effectively.
#The RecursiveCharacterTextSplitter breaks the text into smaller segments ("chunks")
chunks = RecursiveCharacterTextSplitter(
    chunk_size=500, chunk_overlap=50
).split_documents(docs)

#This converts the text chunks into vector embeddings—long lists of numbers that represent the semantic meaning of the text
embeddings = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2-preview",
    output_dimensionality=768 #each chunk becomes a list of 768 numbers
)
#this sends the chunks and their corresponding embeddings to your Pinecone index
PineconeVectorStore.from_documents(
    chunks, embeddings, index_name="fashion-stylist")
print("done! fashion rules in pinecone")