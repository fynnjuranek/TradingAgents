import chromadb
from chromadb.config import Settings
import os

# --- Embedding Provider Imports ---
# Keep OpenAI for original functionality
from openai import OpenAI
# Import the Google embedding model for our new provider
from langchain_google_genai.embeddings import GoogleGenerativeAIEmbeddings


class FinancialSituationMemory:
    def __init__(self, name, config):
        self.config = config
        self.embedding_model = None

        # --- Embedding Model Setup based on Configuration ---
        provider = self.config.get("llm_provider", "openai").lower()

        if provider == "google":
            print("INFO: Initializing memory with GoogleGenerativeAIEmbeddings.")
            google_api_key = os.getenv("GOOGLE_API_KEY")
            if not google_api_key:
                raise ValueError("GOOGLE_API_KEY not found in environment variables. It's required for Google embeddings.")
            
            # Instantiate the Google embedding model
            self.embedding_model = GoogleGenerativeAIEmbeddings(
                model="models/embedding-001",  # A standard, powerful embedding model from Google
                google_api_key=google_api_key
            )
        else:
            print(f"INFO: Initializing memory with OpenAI-compatible embeddings (Provider: {provider}).")
            if config.get("backend_url") == "http://localhost:11434/v1":
                embedding_name = "nomic-embed-text"
            else:
                embedding_name = "text-embedding-3-small"
            
            openai_client = OpenAI(base_url=config.get("backend_url"))

            # We create a small wrapper class to make the OpenAI client behave
            # exactly like the LangChain embedding models, simplifying the rest of the code.
            class OpenAIEmbeddingsWrapper:
                def __init__(self, client, model_name):
                    self.client = client
                    self.model_name = model_name
                
                def embed_query(self, text: str):
                    """Embeds a single piece of text."""
                    return self.client.embeddings.create(model=self.model_name, input=text).data[0].embedding
                
                def embed_documents(self, texts: list[str]):
                    """Embeds a list of texts in a single API call."""
                    response = self.client.embeddings.create(model=self.model_name, input=texts)
                    return [data.embedding for data in response.data]

            self.embedding_model = OpenAIEmbeddingsWrapper(openai_client, embedding_name)

        # Initialize the vector database
        self.chroma_client = chromadb.Client(Settings(allow_reset=True))
        self.situation_collection = self.chroma_client.create_collection(name=name)

    def get_embedding(self, text: str) -> list[float]:
        """Get embedding for a single text using the configured model."""
        if not self.embedding_model:
            raise ValueError("Embedding model not initialized.")
        return self.embedding_model.embed_query(text)

    def add_situations(self, situations_and_advice: list[tuple[str, str]]):
        """Add financial situations and their corresponding advice."""
        if not situations_and_advice:
            return

        situations = [item[0] for item in situations_and_advice]
        advice = [item[1] for item in situations_and_advice]
        
        offset = self.situation_collection.count()
        ids = [str(offset + i) for i in range(len(situations))]

        # Get embeddings for all situations in one batch for efficiency
        embeddings = self.embedding_model.embed_documents(situations)

        self.situation_collection.add(
            documents=situations,
            metadatas=[{"recommendation": rec} for rec in advice],
            embeddings=embeddings,
            ids=ids,
        )

    def get_memories(self, current_situation: str, n_matches: int = 1) -> list[dict]:
        """Find matching recommendations using the configured embedding model."""
        query_embedding = self.get_embedding(current_situation)

        results = self.situation_collection.query(
            query_embeddings=[query_embedding],
            n_results=n_matches,
            include=["metadatas", "documents", "distances"],
        )

        # Handle cases where no results are found
        if not results or not results.get("documents") or not results["documents"][0]:
            return []

        matched_results = []
        for i in range(len(results["documents"][0])):
            matched_results.append(
                {
                    "matched_situation": results["documents"][0][i],
                    "recommendation": results["metadatas"][0][i]["recommendation"],
                    "similarity_score": 1 - results["distances"][0][i],
                }
            )

        return matched_results


if __name__ == "__main__":
    # Example usage requires a config dictionary and a .env file for the API key
    print("Running memory.py example...")
    
    # Mock config for testing
    mock_config = {
        "llm_provider": "google", # or "openai"
        "backend_url": None,
    }

    # Make sure to have a .env file with GOOGLE_API_KEY or OPENAI_API_KEY
    from dotenv import load_dotenv
    load_dotenv(dotenv_path="../../.env") # Assumes .env is in the 'dadp' root

    memory = FinancialSituationMemory(name="test_memory", config=mock_config)

    example_data = [
        ("High inflation with rising interest rates", "Consider defensive stocks."),
        ("Tech sector shows high volatility", "Reduce exposure to high-growth tech."),
    ]
    memory.add_situations(example_data)

    current_situation = "Market is volatile in the tech industry"
    try:
        recommendations = memory.get_memories(current_situation, n_matches=1)
        for rec in recommendations:
            print(f"\nMatch found:")
            print(f"  Similarity: {rec['similarity_score']:.2f}")
            print(f"  Matched Situation: {rec['matched_situation']}")
            print(f"  Recommendation: {rec['recommendation']}")
    except Exception as e:
        print(f"An error occurred: {e}")

    # Clean up the test collection
    memory.chroma_client.delete_collection(name="test_memory")
    print("\nExample finished.")
