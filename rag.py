import chromadb
from sentence_transformers import SentenceTransformer
import os

# Inicializo modelin per kerkimin semantik
model = SentenceTransformer('all-MiniLM-L6-v2')

# Inicializo ChromaDB - database vektoriale lokale
chroma_client = chromadb.PersistentClient(path="chroma_db")
collection = chroma_client.get_or_create_collection(name="memlearn_docs")

def extract_text_from_pdf(pdf_path):
    """Lexon tekstin nga nje PDF"""
    try:
        import pypdf
        text = ""
        with open(pdf_path, 'rb') as f:
            reader = pypdf.PdfReader(f)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text
    except ImportError:
        print("Duke instaluar pypdf...")
        os.system("pip install pypdf")
        return extract_text_from_pdf(pdf_path)

def chunk_text(text, chunk_size=300, overlap=50):
    """Ndaje tekstin ne cope te vogla me mbivendosje"""
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i+chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def add_document(pdf_path):
    """Ngarko nje PDF ne ChromaDB"""
    print(f"Duke ngarkuar: {pdf_path}")
    
    # Ekstrakto tekstin
    text = extract_text_from_pdf(pdf_path)
    if not text.strip():
        print("Nuk u gjet tekst ne PDF!")
        return
    
    # Ndaje ne cope
    chunks = chunk_text(text)
    print(f"U krijuan {len(chunks)} seksione nga PDF-i")
    
    # Krijo embeddings dhe ruaj ne ChromaDB
    filename = os.path.basename(pdf_path)
    for i, chunk in enumerate(chunks):
        embedding = model.encode(chunk).tolist()
        doc_id = f"{filename}_chunk_{i}"
        
        # Kontrollo nese egziston
        existing = collection.get(ids=[doc_id])
        if not existing['ids']:
            collection.add(
                ids=[doc_id],
                embeddings=[embedding],
                documents=[chunk],
                metadatas=[{"source": filename, "chunk": i}]
            )
    
    print(f"PDF ngarkuar me sukses: {filename}")

def search(query, n_results=3):
    """Kerko semantikisht ne dokumentet e ngarkuara"""
    # Kontrollo nese ka dokumente
    count = collection.count()
    if count == 0:
        return []
    
    # Krijo embedding per pyetjen
    query_embedding = model.encode(query).tolist()
    
    # Kerko ne ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(n_results, count)
    )
    
    return results['documents'][0] if results['documents'] else []

def get_loaded_documents():
    """Shfaq dokumentet e ngarkuara"""
    count = collection.count()
    return f"{count} seksione te ngarkuara ne database"

# Test direkt kur ekzekutohet skedari
if __name__ == "__main__":
    print("Duke ngarkuar PDF-in test...")
    add_document("docs/ml_notes.pdf")
    
    print("\nDuke kerkuar: 'What is supervised learning?'")
    results = search("What is supervised learning?")
    for i, r in enumerate(results):
        print(f"\n--- Rezultati {i+1} ---")
        print(r[:300] + "...")