import ollama
from memory import init_db, save_profile, get_profile, save_message, get_history, get_all_profile
from rag import search, add_document, get_loaded_documents
import os

init_db()

def get_system_prompt():
    profile = get_all_profile()
    name    = profile.get("name", "Student")
    style   = profile.get("style", "practical examples")
    level   = profile.get("level", "intermediate")
    subject = profile.get("subject", "general")

    return f"""You are MemLearn, a friendly and helpful personal learning assistant.

Student profile:
- Name: {name}
- Preferred style: {style}
- Level: {level}
- Subject: {subject}

Rules:
1. ALWAYS respond in English only
2. Always address the student by name
3. Be concise, clear and encouraging
4. When you receive CONTEXT from study materials, always use it and mention: 'According to your notes...'
5. Adapt explanations to their level and style"""

def extract_name(message):
    msg = message.strip()
    words = msg.split()
    if len(words) == 1:
        return words[0].capitalize()
    for phrase in ["my name is", "i am", "quhem", "jam"]:
        if phrase in msg.lower():
            idx = msg.lower().find(phrase) + len(phrase)
            name = msg[idx:].strip().split()[0]
            return name.capitalize()
    return None

def chat(user_message):
    save_message("user", user_message)

    # Kerko ne PDF-et e ngarkuara
    rag_results = search(user_message, n_results=2)
    
    # Nderto kontekstin nga RAG
    rag_context = ""
    if rag_results:
        rag_context = "\n\nCONTEXT FROM STUDENT'S STUDY MATERIALS:\n"
        for i, result in enumerate(rag_results):
            rag_context += f"[Section {i+1}]: {result[:400]}\n"

    history = get_history(limit=6)

    # Shto kontekstin RAG ne mesazhin e perdoruesit
    augmented_message = user_message
    if rag_context:
        augmented_message = f"{user_message}{rag_context}"

    messages = [{"role": "system", "content": get_system_prompt()}]
    for role, msg in history[:-1]:
        messages.append({"role": role, "content": msg})
    messages.append({"role": "user", "content": augmented_message})

    response = ollama.chat(
        model="mistral",
        messages=messages
    )

    assistant_message = response['message']['content']
    save_message("assistant", assistant_message)
    return assistant_message, bool(rag_results)

def load_all_documents():
    """Ngarko te gjitha PDF-et nga folderja docs/"""
    if not os.path.exists("docs"):
        os.makedirs("docs")
        return
    
    loaded = 0
    for filename in os.listdir("docs"):
        if filename.endswith(".pdf"):
            add_document(f"docs/{filename}")
            loaded += 1
    
    if loaded == 0:
        print("  (Nuk ka PDF ne folderen docs/)")

if __name__ == "__main__":
    print("=" * 50)
    print("  MemLearn - AI Learning Assistant")
    print("=" * 50)
    
    # Ngarko dokumentet
    print("\nDuke ngarkuar materialet e studimit...")
    load_all_documents()
    print(f"  {get_loaded_documents()}")

    name = get_profile("name")

    if name:
        print(f"\nWelcome back, {name}!\n")
    else:
        print("\nHello! I'm MemLearn. What's your name?")
        while True:
            name_input = input("Your name: ").strip()
            if name_input:
                extracted = extract_name(name_input)
                if extracted:
                    save_profile("name", extracted)
                    print(f"\nNice to meet you, {extracted}! What are you studying?")
                    subject_input = input("Subject: ").strip()
                    if subject_input:
                        save_profile("subject", subject_input)
                    print(f"\nGreat! Let's start, {extracted}!\n")
                    break

    print("Type 'exit' to quit | Type 'load:filename.pdf' to add a document\n")
    print("-" * 50)

    while True:
        user_input = input("\nYou: ").strip()
        
        if user_input.lower() in ["exit", "quit", "dalje"]:
            print("Goodbye! See you next time!")
            break
        
        if user_input.lower().startswith("load:"):
            pdf_name = user_input[5:].strip()
            pdf_path = f"docs/{pdf_name}"
            if os.path.exists(pdf_path):
                add_document(pdf_path)
            else:
                print(f"  Skedari nuk u gjet: {pdf_path}")
            continue
        
        if not user_input:
            continue

        response, used_rag = chat(user_input)
        
        if used_rag:
            print(f"\nMemLearn [+notes]: {response}")
        else:
            print(f"\nMemLearn: {response}")