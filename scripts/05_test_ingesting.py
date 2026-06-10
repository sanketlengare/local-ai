from app.ingestion import ingest_path

def main():
    count = ingest_path(input_path="sample_docs", collection_name="ingestion_test", reset=True, chunk_size=100, overlap=20)
    print(f"Ingested {count} chunks into the vector store.")
    
if __name__ == "__main__":
    main()