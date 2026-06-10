from app.file_loader import load_files
from app.chunking import chunk_file



def main():
    input_path = "sample_docs"
    files = load_files(input_path)
    
    print(f"Loaded {len(files)} files from '{input_path}'.\n")
    
    for file in files:
        print(f"Chunking file: {file['file_name']}")
        chunks = chunk_file(file, chunk_size=100, overlap=20)
        print(f"Created {len(chunks)} chunks from '{file['file_name']}'.\n")
        
        
        for chunk in chunks:
            print(f"Chunk ID: {chunk['id']}")
            print(f"Chunk Text:\n{chunk['text']}\n")
            print("-" * 40)
        
        
if __name__ == "__main__":
    main()