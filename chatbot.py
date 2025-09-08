# Simple Retrieval Chatbot - No complex dependencies required!
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import time
import nltk
from nltk.stem import WordNetLemmatizer 
import pickle
import os
import json

# Download required NLTK data
# try:
#     nltk.data.find('tokenizers/punkt')
# except nltk.downloader.DownloadError:
#     nltk.download('punkt')
# try:
#     nltk.data.find('corpora/wordnet')
# except nltk.downloader.DownloadError:
#     nltk.download('wordnet')

class LemmaTokenizer:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
    def __call__(self, text):
        # Use nltk to split text into words, then lemmatize each one
        return [self.lemmatizer.lemmatize(t) for t in nltk.word_tokenize(text)]
    
class SimpleChatbot:
    """
    A lightweight retrieval-based chatbot using TF-IDF and cosine similarity.
    Now with vector file caching for faster startup!
    """
    def __init__(self, cache_dir="vector_cache", auto_init=True):
        print("🔄 Initializing Simple Retrieval Chatbot...")
        
        # Create cache directory if it doesn't exist
        self.cache_dir = cache_dir
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        # File paths for cached data
        self.vectorizer_path = os.path.join(self.cache_dir, "vectorizer.pkl")
        self.vectors_path = os.path.join(self.cache_dir, "question_vectors.pkl")
        self.kb_path = os.path.join(self.cache_dir, "knowledge_base.json")
        
        # TF-IDF vectorizer - converts text to numerical vectors
        self.vectorizer = TfidfVectorizer(
            tokenizer=LemmaTokenizer(),
            stop_words='english',  # Remove common words
            ngram_range=(1, 2),    # Use single words and word pairs
            max_features=5000,     # Limit vocabulary size
            lowercase=True,         # Convert to lowercase
            min_df=1,
            max_df=1.0,
        )
        self.knowledge_base = []
        self.question_vectors = None

        if auto_init:
            print("✅ Simple chatbot initialized!")

    def save_vectors(self):
        """Save vectorizer, vectors, and knowledge base to files."""
        print("💾 Saving vectors to cache files...")
        
        # Save vectorizer
        with open(self.vectorizer_path, 'wb') as f:
            pickle.dump(self.vectorizer, f)
        
        # Save question vectors
        with open(self.vectors_path, 'wb') as f:
            pickle.dump(self.question_vectors, f)
        
        # Save knowledge base
        with open(self.kb_path, 'w', encoding='utf-8') as f:
            json.dump(self.knowledge_base, f, indent=2, ensure_ascii=False)
        
        print("✅ Vector cache saved successfully!")

    def load_vectors(self):
        """Load vectorizer, vectors, and knowledge base from files."""
        try:
            print("🔍 Checking for cached vectors...")
            
            if (os.path.exists(self.vectorizer_path) and 
                os.path.exists(self.vectors_path) and 
                os.path.exists(self.kb_path)):
                
                print("📁 Loading cached vectors...")
                
                # Load vectorizer
                with open(self.vectorizer_path, 'rb') as f:
                    self.vectorizer = pickle.load(f)
                
                # Load question vectors
                with open(self.vectors_path, 'rb') as f:
                    self.question_vectors = pickle.load(f)
                
                # Load knowledge base
                with open(self.kb_path, 'r', encoding='utf-8') as f:
                    self.knowledge_base = json.load(f)
                
                print(f"✅ Loaded {len(self.knowledge_base)} Q&A pairs from cache!")
                print(f"   Vector shape: {self.question_vectors.shape}")
                return True
            else:
                print("❌ No cached vectors found. Will build new index.")
                return False
                
        except Exception as e:
            print(f"⚠️ Error loading cached vectors: {e}")
            print("   Will rebuild index from scratch.")
            return False

    def build_index(self, knowledge_base: list, force_rebuild=False):
        """Creates a TF-IDF index from Q&A pairs or loads from cache."""
        
        # Check if we should load from cache
        if not force_rebuild and self.load_vectors():
            # Verify that the loaded knowledge base matches the current one
            if len(self.knowledge_base) == len(knowledge_base):
                print("🚀 Using cached vectors - startup complete!")
                return
            else:
                print("⚠️ Knowledge base size changed. Rebuilding index...")
        
        # Build new index
        self.knowledge_base = knowledge_base
        print(f"\n📚 Building TF-IDF index from {len(self.knowledge_base)} Q&A pairs...")

        # Extract all questions
        questions = [item['question'] for item in self.knowledge_base]
        
        # Convert questions to TF-IDF vectors
        start_time = time.time()
        self.question_vectors = self.vectorizer.fit_transform(questions)
        end_time = time.time()
        
        print(f"   - Vectorized {len(questions)} questions in {end_time - start_time:.4f} seconds.")
        print(f"✅ Index built! Vector shape: {self.question_vectors.shape}")

        # Show some vocabulary info
        feature_names = self.vectorizer.get_feature_names_out()
        print(f"   - Vocabulary size: {len(feature_names)}")
        print(f"   - Sample features: {feature_names[:10].tolist()}")
        
        # Save to cache for next time
        self.save_vectors()

    def get_answer(self, user_query: str, threshold=0.15):
        """Finds the most relevant answer using cosine similarity."""
        if self.question_vectors is None:
            return "Knowledge base not indexed yet. Call build_index() first."

        # Convert user query to TF-IDF vector
        query_vector = self.vectorizer.transform([user_query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.question_vectors).flatten()
        
        # Find best match
        best_match_idx = np.argmax(similarities)
        best_similarity = similarities[best_match_idx]

        # Return answer if similarity is above threshold
        if best_similarity >= threshold:
            matched_question = self.knowledge_base[best_match_idx]['question']
            answer = self.knowledge_base[best_match_idx]['answer']
            print(f"   (Matched: '{matched_question}')")
            return answer
        else:
            return f"Sorry, I couldn't find a relevant answer. (Similarity: {best_similarity:.3f})"

    def clear_cache(self):
        """Clear all cached vector files."""
        print("🗑️ Clearing vector cache...")
        try:
            if os.path.exists(self.vectorizer_path):
                os.remove(self.vectorizer_path)
            if os.path.exists(self.vectors_path):
                os.remove(self.vectors_path)
            if os.path.exists(self.kb_path):
                os.remove(self.kb_path)
            print("✅ Cache cleared successfully!")
        except Exception as e:
            print(f"⚠️ Error clearing cache: {e}")

    def force_rebuild(self, knowledge_base: list):
        """Force rebuild the index even if cache exists."""
        print("🔄 Forcing index rebuild...")
        self.build_index(knowledge_base, force_rebuild=True)