import sys
from pathlib import Path
from typing import List, Dict, Optional

# Use safe console and Unicode fix
from utils.safe_console import safe_console
from utils.unicode_fix import clean_data_for_display

from config.settings import settings
from cleaners.json_cleaner import JSONDataCleaner
from database.db_manager import DatabaseManager
from utils.logger import get_logger

logger = get_logger(__name__)

class JSONProcessor:
    def __init__(self):
        safe_console.print("INITIALISATION du processeur JSON...")
        
        try:
            self.json_cleaner = JSONDataCleaner()
            safe_console.print("OK: Nettoyeur JSON initialise")
            
            self.db_manager = DatabaseManager()
            safe_console.print("OK: Gestionnaire DB initialise")
            
            safe_console.print("PROCESSEUR JSON pret!")
            
        except Exception as e:
            safe_console.print(f"ERREUR initialisation JSON Processor: {e}")
            logger.exception("Erreur initialisation JSON Processor")
            raise
    
    def process_json_file(self, json_file_path: str, save_to_db: bool = True, export_csv: bool = True) -> Optional[Dict]:
        """Process a single JSON file"""
        safe_console.print("")
        safe_console.print(f"TRAITEMENT du fichier JSON: {Path(json_file_path).name}")
        
        try:
            # Initialize cleaner with specific file
            cleaner = JSONDataCleaner(json_file_path)
            
            # Load and clean data
            if cleaner.load_json_data():
                cleaned_data = cleaner.clean_all_data()
                
                # Clean data for display (remove Unicode)
                display_data = clean_data_for_display(cleaned_data)
                
                # Display sample of cleaned data
                self._display_data_sample(display_data)
                
                # Export to CSV if requested
                if export_csv:
                    safe_console.print("")
                    safe_console.print("EXPORTATION vers CSV...")
                    cleaner.export_to_csv()
                    safe_console.print("OK: Donnees exportees vers CSV")
                
                # Save to database if requested
                if save_to_db:
                    safe_console.print("")
                    safe_console.print("SAUVEGARDE en base de donnees...")
                    db_connection = settings.DATABASE_URL
                    cleaner.save_to_database(db_connection)
                    safe_console.print("OK: Donnees sauvegardees en base de donnees")
                
                # Perform financial analysis
                analysis = self._perform_financial_analysis(cleaned_data)
                self._display_financial_analysis(analysis, display_data)
                
                return {
                    "raw_data": cleaned_data,
                    "analysis": analysis
                }
            else:
                safe_console.print("ERREUR: Echec du chargement des donnees JSON")
                return None
                
        except Exception as e:
            safe_console.print(f"ERREUR traitement JSON: {e}")
            logger.exception("Erreur traitement donnees JSON")
            return None
    
    def _display_data_sample(self, cleaned_data: Dict):
        """Display sample of cleaned data"""
        safe_console.print("")
        safe_console.print("ECHANTILLON des donnees nettoyees:")
        safe_console.print(f"BANQUE: {cleaned_data['banque']['nom']}")
        safe_console.print(f"PERIODE: {cleaned_data['periode']['date_debut']} to {cleaned_data['periode']['date_fin']}")
        safe_console.print(f"TOTAL ACTIFS: {cleaned_data['total_actif']:,.0f}")
        safe_console.print(f"TOTAL PASSIFS: {cleaned_data['total_passif']:,.0f}")
        
        safe_console.print("")
        safe_console.print("ACTIFS principaux:")
        for actif in cleaned_data['actifs'][:3]:
            safe_console.print(f"  {actif['code']}: {actif['libelle']} - {actif['montant_n']:,.0f}")
        
        safe_console.print("")
        safe_console.print("PASSIFS principaux:")
        for passif in cleaned_data['passifs'][:3]:
            safe_console.print(f"  {passif['code']}: {passif['libelle']} - {passif['montant_n']:,.0f}")
    
    def _perform_financial_analysis(self, financial_data: dict) -> dict:
        """Perform comprehensive financial analysis"""
        analysis = {}
        
        # Calculate key financial ratios
        total_actif = financial_data['total_actif'] or 0
        total_passif = financial_data['total_passif'] or 0
        capitaux_propres = financial_data['capitaux_propres']
        
        # Equity ratio
        if total_actif > 0 and capitaux_propres.get('capital'):
            analysis['ratio_fonds_propres'] = (capitaux_propres['capital'] / total_actif) * 100
        
        # Calculate total assets and liabilities from detailed items
        total_actifs_detailed = sum(item['montant_n'] or 0 for item in financial_data['actifs'])
        total_passifs_detailed = sum(item['montant_n'] or 0 for item in financial_data['passifs'])
        
        analysis['total_actifs_detailed'] = total_actifs_detailed
        analysis['total_passifs_detailed'] = total_passifs_detailed
        
        # Revenue analysis
        produits = financial_data.get('produits_exploitation', [])
        charges = financial_data.get('charges_exploitation', [])
        
        total_produits = sum(item['montant_n'] or 0 for item in produits)
        total_charges = sum(item['montant_n'] or 0 for item in charges)
        
        analysis['total_produits'] = total_produits
        analysis['total_charges'] = total_charges
        analysis['marge_operationnelle'] = total_produits - total_charges
        
        # Alert analysis
        analysis['alertes'] = financial_data.get('alertes', [])
        
        return analysis
    
    def _display_financial_analysis(self, analysis: dict, financial_data: dict):
        """Display financial analysis results"""
        try:
            safe_console.print("")
            safe_console.print("=" * 70)
            safe_console.print("ANALYSE FINANCIERE DETAILLEE")
            safe_console.print("=" * 70)
            
            safe_console.print("")
            safe_console.print(f"BANQUE: {financial_data['banque']['nom']}")
            safe_console.print(f"EXERCICE: {financial_data['periode']['exercice']}")
            
            # Balance Sheet Analysis
            safe_console.print("")
            safe_console.print("ANALYSE DU BILAN")
            safe_console.print("-" * 40)
            safe_console.print(f"Total Actif: {financial_data['total_actif']:,.0f} KDT")
            safe_console.print(f"Total Passif: {financial_data['total_passif']:,.0f} KDT")
            
            if 'ratio_fonds_propres' in analysis:
                safe_console.print(f"Ratio Fonds Propres: {analysis['ratio_fonds_propres']:.2f}%")
            
            # Income Statement Analysis
            safe_console.print("")
            safe_console.print("ANALYSE DU COMPTE DE RESULTAT")
            safe_console.print("-" * 40)
            safe_console.print(f"Total Produits: {analysis.get('total_produits', 0):,.0f} KDT")
            safe_console.print(f"Total Charges: {analysis.get('total_charges', 0):,.0f} KDT")
            safe_console.print(f"Marge Operationnelle: {analysis.get('marge_operationnelle', 0):,.0f} KDT")
            
            # Alerts - Handle Unicode characters in alerts
            if analysis.get('alertes'):
                safe_console.print("")
                safe_console.print("ALERTES")
                safe_console.print("-" * 40)
                for alerte in analysis['alertes']:
                    # Clean the alert message
                    if isinstance(alerte, dict):
                        message = alerte.get('message', '')
                    else:
                        message = str(alerte)
                    
                    # Remove Unicode characters
                    clean_message = message.encode('ascii', errors='ignore').decode('ascii')
                    safe_console.print(f"* {clean_message}")
            
            safe_console.print("")
            safe_console.print("ANALYSE TERMINEE!")
            
        except Exception as e:
            safe_console.print(f"ERREUR lors de l'affichage de l'analyse: {e}")