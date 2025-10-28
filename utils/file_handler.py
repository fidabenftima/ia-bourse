import json
from pathlib import Path
from typing import Any
from datetime import datetime
from models.bank_models import DocumentFinancierBancaire

class FileHandler:
    """Gestion des fichiers"""
    
    def __init__(self, output_dir: str = "data/output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_results(
        self, 
        document: DocumentFinancierBancaire,
        base_name: str
    ) -> str:
        """Sauvegarde les résultats en JSON"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{base_name}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(
                document.dict(),
                f,
                indent=2,
                ensure_ascii=False,
                default=str
            )
        
        return str(filepath)
    
    def load_results(self, filepath: str) -> dict:
        """Charge un fichier de résultats"""
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

print(" Tous les fichiers du projet créés avec succès!")
print("\n Installation:")
print("pip install -r requirements.txt")
print("\n Lancement:")
print("python main.py")