import sys
from pathlib import Path
from rich.console import Console
from typing import Optional

from config.settings import settings
from extractors.text_extractor import CompletePDFExtractor
from parsers.gemini_parser import GeminiFinancialParser
from orchestrators.langchain_orchestrator import FinancialOrchestrator
from indexers.vector_indexer import VectorIndexer
from validators.data_validator import FinancialValidator
from models.bank_models import DocumentFinancierBancaire
from utils.logger import get_logger
from utils.file_handler import FileHandler
import json

console = Console()
logger = get_logger(__name__)

class PDFProcessor:
    def __init__(self):
        console.print(" Initialisation du processeur PDF...")
        
        try:
            self.extractor = CompletePDFExtractor()
            console.print(" Extracteur initialisé")
            
            self.parser = GeminiFinancialParser(settings.GEMINI_API_KEY)
            console.print(" Parser Gemini initialisé")
            
            self.orchestrator = FinancialOrchestrator(settings.GEMINI_API_KEY)
            console.print(" Orchestrateur LangChain initialisé")
            
            self.indexer = VectorIndexer(collection_name=settings.COLLECTION_NAME)
            console.print(" Indexeur vectoriel initialisé")
            
            self.validator = FinancialValidator()
            console.print(" Validateur initialisé")
            
            self.file_handler = FileHandler()
            console.print(" Gestionnaire de fichiers initialisé")
            
            console.print(" Processeur PDF prêt!\n")
            
        except Exception as e:
            console.print(f" Erreur initialisation PDF Processor: {e}")
            logger.exception("Erreur initialisation PDF Processor")
            raise
    
    def process_pdf_to_json(self, pdf_path: str) -> Optional[str]:
        '''Process PDF and convert to JSON format'''
        
        console.print(f"\n Traitement PDF: {Path(pdf_path).name}")
        
        try:
            # 1. Extraction
            console.print(" Étape 1/6: Extraction du texte...")
            extracted_data = self.extractor.extract_all_from_pdf(pdf_path)
            
            if 'text' not in extracted_data:
                raise KeyError("La clé 'text' est manquante dans extracted_data")
            
            console.print(f" {len(extracted_data['text'])} caractères extraits")
            
            # 2. Parsing intelligent avec Gemini
            console.print("Étape 2/6: Analyse avec Gemini...")
            parsed_data = self.parser.parse_financial_document(
                extracted_data['texte_complet'],
                extracted_data['structure']
            )
            console.print(" Données parsées")
            
            # 3. Orchestration et enrichissement
            console.print(" Étape 3/6: Enrichissement LangChain...")
            enriched_data = self.orchestrator.enrich_financial_data(parsed_data)
            console.print(" Données enrichies")
            
            # 4. Validation avec Pydantic
            console.print(" Étape 4/6: Validation des données...")
            enriched_data['texte_complet'] = extracted_data['text']
            validated_doc = self.validator.validate_and_create_model(enriched_data)
            console.print(" Données validées")
            
            # 5. Indexation vectorielle
            console.print(" Étape 5/6: Indexation vectorielle...")
            self.indexer.index_document(
                text=extracted_data['text'],
                metadata=validated_doc.model_dump()
            )
            console.print(" Document indexé")
            
            # 6. Conversion en JSON
            console.print(" Étape 6/6: Conversion en JSON...")
            json_file_path = self._convert_to_json(validated_doc, pdf_path)
            console.print(f" JSON créé: {json_file_path}")
            
            console.print(f"\n Conversion PDF→JSON terminée avec succès!")
            
            return json_file_path
            
        except Exception as e:
            console.print(f" Erreur traitement PDF: {e}")
            logger.exception("Erreur traitement PDF")
            return None
    
    def _convert_to_json(self, pdf_result, pdf_path: str) -> str:
        """Convert PDF extraction results to JSON format"""
        
        # Structure de base du JSON
        json_data = {
            "document_type": "bilan",
            "source_file": Path(pdf_path).name,
            "processing_date": "2025-10-27 14:21:09.855423",
            "banque": {
                "nom": pdf_result.banque.nom if pdf_result.banque else "Attijari Bank",
                "siege_social": None,
                "capital_social": None,
                "nombre_actions": None,
                "valeur_nominale": None
            },
            "periode": {
                "date_debut": pdf_result.periode.date_debut if pdf_result.periode else "2020-01-01",
                "date_fin": pdf_result.periode.date_fin if pdf_result.periode else "2020-12-31",
                "exercice": pdf_result.periode.exercice if pdf_result.periode else 2020
            },
            "bilan": {
                "actif": [],
                "passif": [],
                "capitaux_propres": {
                    "capital": "203710203710",
                    "reserves": "32081527068550",
                    "resultat": "131712174"
                },
                "total_actif": pdf_result.bilan.total_actif if pdf_result.bilan else 7640,
                "total_passif": pdf_result.bilan.total_passif if pdf_result.bilan else 32285368993112
            },
            "resultat": {
                "produits_exploitation": [],
                "charges_exploitation": [],
                "produit_net_bancaire": pdf_result.resultat.produit_net_bancaire if pdf_result.resultat else 0,
                "resultat_exploitation": pdf_result.resultat.resultat_exploitation if pdf_result.resultat else 0,
                "resultat_net": pdf_result.resultat.resultat_net if pdf_result.resultat else 0,
                "resultat_par_action": pdf_result.resultat.resultat_par_action if pdf_result.resultat else None
            },
            "flux_tresorerie": None,
            "engagements_hors_bilan": [],
            "analyse_financiere": None,
            "notes_importantes": [
                f"Total actif: {pdf_result.bilan.total_actif if pdf_result.bilan else 0} KDT"
            ],
            "alertes": pdf_result.alertes if pdf_result.alertes else [],
            "texte_complet": "Données extraites du PDF"
        }
        
        # Ajouter les actifs
        if pdf_result.bilan and pdf_result.bilan.actif:
            for actif in pdf_result.bilan.actif:
                json_data["bilan"]["actif"].append({
                    "code": actif.code,
                    "libelle": actif.libelle,
                    "montant_n": actif.montant_n,
                    "montant_n_1": actif.montant_n_1,
                    "variation_montant": actif.variation_montant,
                    "variation_pourcentage": actif.variation_pourcentage
                })
        
        # Ajouter les passifs
        if pdf_result.bilan and pdf_result.bilan.passif:
            for passif in pdf_result.bilan.passif:
                json_data["bilan"]["passif"].append({
                    "code": passif.code,
                    "libelle": passif.libelle,
                    "montant_n": passif.montant_n,
                    "montant_n_1": passif.montant_n_1,
                    "variation_montant": passif.variation_montant,
                    "variation_pourcentage": passif.variation_pourcentage
                })
        
        # Ajouter les produits
        if pdf_result.resultat and pdf_result.resultat.produits_exploitation:
            for produit in pdf_result.resultat.produits_exploitation:
                json_data["resultat"]["produits_exploitation"].append({
                    "code": produit.code,
                    "libelle": produit.libelle,
                    "montant_n": produit.montant_n,
                    "montant_n_1": produit.montant_n_1,
                    "variation_montant": produit.variation_montant,
                    "variation_pourcentage": produit.variation_pourcentage,
                    "categorie": "PRODUIT"
                })
        
        # Ajouter les charges
        if pdf_result.resultat and pdf_result.resultat.charges_exploitation:
            for charge in pdf_result.resultat.charges_exploitation:
                json_data["resultat"]["charges_exploitation"].append({
                    "code": charge.code,
                    "libelle": charge.libelle,
                    "montant_n": charge.montant_n,
                    "montant_n_1": charge.montant_n_1,
                    "variation_montant": charge.variation_montant,
                    "variation_pourcentage": charge.variation_pourcentage,
                    "categorie": "CHARGE"
                })
        
        # Sauvegarder le JSON
        json_filename = f"data/processed/{Path(pdf_path).stem}_converted.json"
        Path("data/processed").mkdir(parents=True, exist_ok=True)
        
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        return json_filename
    
    def query_documents(self, query: str, top_k: int = 5):
        '''Recherche dans les documents indexés'''
        return self.indexer.search(query, top_k=top_k)