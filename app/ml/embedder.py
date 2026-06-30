from sentence_transformers import SentenceTransformer
import numpy as np

class UniversityEmbedder:
    def __init__(self):

        #we are initializing the embedding model and loading the 'all-MiniLM-L6-v2' model into our computer memory

        self.model = SentenceTransformer('all-MiniLM-L6-v2')

    
    def generate_embedding(self, text: str) -> list:

        # Now above we initilaized it but the following function will use it to conver the input data

        if not text or not text.strip():
            return [0.0] * 384
        
        raw_vector = self.model.encode(text) 

        # Now converting this vector to python standard list beacause postgre DB Drivers require lists , After the list is inside the DB pgvector treats it as a vector
        list_vector = raw_vector.tolist()

        return list_vector
    
embedder = UniversityEmbedder()