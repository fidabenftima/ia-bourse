from typing import Dict, List, Any
import chromadb
from chromadb.config import Settings
from utils.logger import get_logger
import json

logger = get_logger(__name__)

class VectorIndexer:
    '''Indexation vectorielle simplifiée avec ChromaDB'''
    
    def __init__(self, collection_name: str = "financial_docs"):
        # Configuration ChromaDB
        self.client = chromadb.Client(Settings(
            anonymized_telemetry=False,
            allow_reset=True
        ))
        
        # Créer ou récupérer collection
        try:
            self.collection = self.client.get_collection(name=collection_name)
            logger.info(f"Collection '{collection_name}' récupérée")
        except:
            self.collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": "Documents financiers bancaires"}
            )
            logger.info(f"Collection '{collection_name}' créée")
        
        self.doc_count = 0
    
    def index_document(self, text: str, metadata: Dict[str, Any]):
        '''Indexe un document financier'''
        
        try:
            # Préparer métadonnées (ChromaDB n'accepte que certains types)
            clean_metadata = self._clean_metadata(metadata)
            
            # Diviser texte en chunks
            chunks = self._split_text(text, chunk_size=1000)
            
            # Indexer chaque chunk
            ids = []
            texts = []
            metadatas = []
            
            for i, chunk in enumerate(chunks):
                doc_id = f"doc_{self.doc_count}_chunk_{i}"
                ids.append(doc_id)
                texts.append(chunk)
                metadatas.append(clean_metadata)
            
            # Ajouter à la collection
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas
            )
            
            self.doc_count += 1
            logger.info(f"[SUCCESS] Document indexé: {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur indexation: {e}")
    
    def search(self, query: str, top_k: int = 5) -> str:
        '''Recherche dans l'index'''
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )
            
            if not results['documents'] or not results['documents'][0]:
                return "Aucun résultat trouvé."
            
            # Formater les résultats
            response_parts = []
            for i, doc in enumerate(results['documents'][0][:3], 1):
                response_parts.append(f"{i}. {doc[:200]}...")
            
            return "\n\n".join(response_parts)
            
        except Exception as e:
            logger.error(f"[ERROR] Erreur recherche: {e}")
            return f"Erreur: {e}"
    
    def _clean_metadata(self, metadata: Dict) -> Dict:
        '''Nettoie les métadonnées pour ChromaDB'''
        
        clean = {}
        
        for key, value in metadata.items():
            # ChromaDB accepte: str, int, float, bool
            if isinstance(value, (str, int, float, bool)):
                clean[key] = str(value)
            elif isinstance(value, dict):
                # Aplatir les dicts imbriqués
                for k, v in value.items():
                    if isinstance(v, (str, int, float, bool)):
                        clean[f"{key}_{k}"] = str(v)
            elif isinstance(value, list):
                # Convertir listes en string
                clean[key] = str(value)[:100]  # Limiter taille
        
        return clean
    
    def _split_text(self, text: str, chunk_size: int = 1000) -> List[str]:
        '''Divise le texte en chunks'''
        
        chunks = []
        words = text.split()
        current_chunk = []
        current_size = 0
        
        for word in words:
            current_chunk.append(word)
            current_size += len(word) + 1
            
            if current_size >= chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = []
                current_size = 0
        
        if current_chunk:
            chunks.append(' '.join(current_chunk))
        
        return chunks if chunks else [text]
    
    def get_stats(self) -> Dict:
        '''Statistiques de la collection'''
        try:
            count = self.collection.count()
            return {
                "total_documents": count,
                "collection_name": self.collection.name
            }
        except:
            return {"total_documents": 0}