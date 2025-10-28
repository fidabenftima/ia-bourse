import json
import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional
import sqlalchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import from the correct location
from database.models import Base, Banque, Periode, Actif, Passif, CapitauxPropres, ProduitExploitation, ChargeExploitation, Resultat, Alerte

class JSONDataCleaner:
    def __init__(self, json_file_path: str = None):
        self.json_file_path = json_file_path
        self.data = None
        self.cleaned_data = {}
    
    def load_json_data(self) -> bool:
        """Load JSON data from file"""
        try:
            with open(self.json_file_path, 'r', encoding='utf-8') as file:
                self.data = json.load(file)
            print("[SUCCESS] JSON data loaded successfully")
            return True
        except Exception as e:
            print(f"[ERROR] Error loading JSON: {e}")
            return False
    
    def clean_numeric_value(self, value) -> Optional[float]:
        """Clean and convert numeric values"""
        if value is None:
            return None
        try:
            if isinstance(value, str):
                # Remove spaces and handle thousands separators
                cleaned = value.replace(' ', '').replace(',', '.')
                return float(cleaned)
            return float(value)
        except (ValueError, TypeError):
            return None
    
    def extract_banque_info(self):
        """Extract and clean banque information"""
        banque_data = self.data.get('banque', {})
        self.cleaned_data['banque'] = {
            'nom': banque_data.get('nom'),
            'siege_social': banque_data.get('siege_social'),
            'capital_social': self.clean_numeric_value(banque_data.get('capital_social')),
            'nombre_actions': self.clean_numeric_value(banque_data.get('nombre_actions')),
            'valeur_nominale': self.clean_numeric_value(banque_data.get('valeur_nominale'))
        }
    
    def extract_periode_info(self):
        """Extract and clean periode information"""
        periode_data = self.data.get('periode', {})
        self.cleaned_data['periode'] = {
            'date_debut': periode_data.get('date_debut'),
            'date_fin': periode_data.get('date_fin'),
            'exercice': periode_data.get('exercice')
        }
    
    def extract_actif_data(self):
        """Extract and clean actif data"""
        bilan_data = self.data.get('bilan', {})
        actifs = bilan_data.get('actif', [])
        
        cleaned_actifs = []
        for actif in actifs:
            cleaned_actif = {
                'code': actif.get('code'),
                'libelle': actif.get('libelle'),
                'montant_n': self.clean_numeric_value(actif.get('montant_n')),
                'montant_n_1': self.clean_numeric_value(actif.get('montant_n_1')),
                'variation_montant': self.clean_numeric_value(actif.get('variation_montant')),
                'variation_pourcentage': self.clean_numeric_value(actif.get('variation_pourcentage'))
            }
            cleaned_actifs.append(cleaned_actif)
        
        self.cleaned_data['actifs'] = cleaned_actifs
        self.cleaned_data['total_actif'] = self.clean_numeric_value(bilan_data.get('total_actif'))
    
    def extract_passif_data(self):
        """Extract and clean passif data"""
        bilan_data = self.data.get('bilan', {})
        passifs = bilan_data.get('passif', [])
        
        cleaned_passifs = []
        for passif in passifs:
            cleaned_passif = {
                'code': passif.get('code'),
                'libelle': passif.get('libelle'),
                'montant_n': self.clean_numeric_value(passif.get('montant_n')),
                'montant_n_1': self.clean_numeric_value(passif.get('montant_n_1')),
                'variation_montant': self.clean_numeric_value(passif.get('variation_montant')),
                'variation_pourcentage': self.clean_numeric_value(passif.get('variation_pourcentage'))
            }
            cleaned_passifs.append(cleaned_passif)
        
        self.cleaned_data['passifs'] = cleaned_passifs
        self.cleaned_data['total_passif'] = self.clean_numeric_value(bilan_data.get('total_passif'))
    
    def extract_capitaux_propres(self):
        """Extract and clean capitaux propres data"""
        bilan_data = self.data.get('bilan', {})
        capitaux_data = bilan_data.get('capitaux_propres', {})
        
        self.cleaned_data['capitaux_propres'] = {
            'capital': self.clean_numeric_value(capitaux_data.get('capital')),
            'reserves': self.clean_numeric_value(capitaux_data.get('reserves')),
            'resultat': self.clean_numeric_value(capitaux_data.get('resultat'))
        }
    
    def extract_resultat_data(self):
        """Extract and clean resultat data"""
        resultat_data = self.data.get('resultat', {})
        
        # Extract produits d'exploitation
        produits = resultat_data.get('produits_exploitation', [])
        cleaned_produits = []
        for produit in produits:
            cleaned_produit = {
                'code': produit.get('code'),
                'libelle': produit.get('libelle'),
                'montant_n': self.clean_numeric_value(produit.get('montant_n')),
                'montant_n_1': self.clean_numeric_value(produit.get('montant_n_1')),
                'variation_montant': self.clean_numeric_value(produit.get('variation_montant')),
                'variation_pourcentage': self.clean_numeric_value(produit.get('variation_pourcentage')),
                'categorie': produit.get('categorie')
            }
            cleaned_produits.append(cleaned_produit)
        
        # Extract charges d'exploitation
        charges = resultat_data.get('charges_exploitation', [])
        cleaned_charges = []
        for charge in charges:
            cleaned_charge = {
                'code': charge.get('code'),
                'libelle': charge.get('libelle'),
                'montant_n': self.clean_numeric_value(charge.get('montant_n')),
                'montant_n_1': self.clean_numeric_value(charge.get('montant_n_1')),
                'variation_montant': self.clean_numeric_value(charge.get('variation_montant')),
                'variation_pourcentage': self.clean_numeric_value(charge.get('variation_pourcentage')),
                'categorie': charge.get('categorie')
            }
            cleaned_charges.append(cleaned_charge)
        
        self.cleaned_data['produits_exploitation'] = cleaned_produits
        self.cleaned_data['charges_exploitation'] = cleaned_charges
        self.cleaned_data['resultat'] = {
            'produit_net_bancaire': self.clean_numeric_value(resultat_data.get('produit_net_bancaire')),
            'resultat_exploitation': self.clean_numeric_value(resultat_data.get('resultat_exploitation')),
            'resultat_net': self.clean_numeric_value(resultat_data.get('resultat_net')),
            'resultat_par_action': self.clean_numeric_value(resultat_data.get('resultat_par_action'))
        }
    
    def extract_alertes(self):
        """Extract and clean alertes"""
        alertes = self.data.get('alertes', [])
        self.cleaned_data['alertes'] = [{'message': alerte} for alerte in alertes]
    
    def clean_all_data(self) -> Dict:
        """Clean all data components"""
        print("[PROCESS] Starting data cleaning process...")
        
        self.extract_banque_info()
        self.extract_periode_info()
        self.extract_actif_data()
        self.extract_passif_data()
        self.extract_capitaux_propres()
        self.extract_resultat_data()
        self.extract_alertes()
        
        print("[SUCCESS] All data cleaned successfully")
        return self.cleaned_data
    
    def export_to_csv(self, output_dir: str = './output'):
        """Export cleaned data to CSV files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Export actifs
        if self.cleaned_data.get('actifs'):
            actifs_df = pd.DataFrame(self.cleaned_data['actifs'])
            actifs_df.to_csv(f'{output_dir}/actifs.csv', index=False, encoding='utf-8')
        
        # Export passifs
        if self.cleaned_data.get('passifs'):
            passifs_df = pd.DataFrame(self.cleaned_data['passifs'])
            passifs_df.to_csv(f'{output_dir}/passifs.csv', index=False, encoding='utf-8')
        
        # Export produits exploitation
        if self.cleaned_data.get('produits_exploitation'):
            produits_df = pd.DataFrame(self.cleaned_data['produits_exploitation'])
            produits_df.to_csv(f'{output_dir}/produits_exploitation.csv', index=False, encoding='utf-8')
        
        # Export charges exploitation
        if self.cleaned_data.get('charges_exploitation'):
            charges_df = pd.DataFrame(self.cleaned_data['charges_exploitation'])
            charges_df.to_csv(f'{output_dir}/charges_exploitation.csv', index=False, encoding='utf-8')
        
        print(f"[SUCCESS] Data exported to CSV files in {output_dir}")
    
    def save_to_database(self, db_connection_string: str):
        """Save cleaned data to database"""
        try:
            engine = create_engine(db_connection_string)
            Base.metadata.create_all(engine)
            Session = sessionmaker(bind=engine)
            session = Session()
            
            # Create periode first
            periode_data = self.cleaned_data['periode']
            periode = Periode(
                date_debut=datetime.strptime(periode_data['date_debut'], '%Y-%m-%d'),
                date_fin=datetime.strptime(periode_data['date_fin'], '%Y-%m-%d'),
                exercice=periode_data['exercice']
            )
            session.add(periode)
            session.flush()  # Get the ID
            
            # Save actifs
            for actif_data in self.cleaned_data.get('actifs', []):
                actif = Actif(
                    code=actif_data['code'],
                    libelle=actif_data['libelle'],
                    montant_n=actif_data['montant_n'],
                    montant_n_1=actif_data['montant_n_1'],
                    variation_montant=actif_data['variation_montant'],
                    variation_pourcentage=actif_data['variation_pourcentage'],
                    periode_id=periode.id
                )
                session.add(actif)
            
            # Save passifs
            for passif_data in self.cleaned_data.get('passifs', []):
                passif = Passif(
                    code=passif_data['code'],
                    libelle=passif_data['libelle'],
                    montant_n=passif_data['montant_n'],
                    montant_n_1=passif_data['montant_n_1'],
                    variation_montant=passif_data['variation_montant'],
                    variation_pourcentage=passif_data['variation_pourcentage'],
                    periode_id=periode.id
                )
                session.add(passif)
            
            # Save capitaux propres
            cp_data = self.cleaned_data.get('capitaux_propres', {})
            if cp_data:
                capitaux_propres = CapitauxPropres(
                    capital=cp_data.get('capital'),
                    reserves=cp_data.get('reserves'),
                    resultat=cp_data.get('resultat'),
                    periode_id=periode.id
                )
                session.add(capitaux_propres)
            
            # Save produits exploitation
            for produit_data in self.cleaned_data.get('produits_exploitation', []):
                produit = ProduitExploitation(
                    code=produit_data['code'],
                    libelle=produit_data['libelle'],
                    montant_n=produit_data['montant_n'],
                    montant_n_1=produit_data['montant_n_1'],
                    variation_montant=produit_data['variation_montant'],
                    variation_pourcentage=produit_data['variation_pourcentage'],
                    categorie=produit_data['categorie'],
                    periode_id=periode.id
                )
                session.add(produit)
            
            # Save charges exploitation
            for charge_data in self.cleaned_data.get('charges_exploitation', []):
                charge = ChargeExploitation(
                    code=charge_data['code'],
                    libelle=charge_data['libelle'],
                    montant_n=charge_data['montant_n'],
                    montant_n_1=charge_data['montant_n_1'],
                    variation_montant=charge_data['variation_montant'],
                    variation_pourcentage=charge_data['variation_pourcentage'],
                    categorie=charge_data['categorie'],
                    periode_id=periode.id
                )
                session.add(charge)
            
            # Save resultat
            resultat_data = self.cleaned_data.get('resultat', {})
            if resultat_data:
                resultat = Resultat(
                    produit_net_bancaire=resultat_data.get('produit_net_bancaire'),
                    resultat_exploitation=resultat_data.get('resultat_exploitation'),
                    resultat_net=resultat_data.get('resultat_net'),
                    resultat_par_action=resultat_data.get('resultat_par_action'),
                    periode_id=periode.id
                )
                session.add(resultat)
            
            # Save alertes
            for alerte_data in self.cleaned_data.get('alertes', []):
                alerte = Alerte(
                    message=alerte_data['message'],
                    type='warning',
                    periode_id=periode.id
                )
                session.add(alerte)
            
            session.commit()
            print("[SUCCESS] Data saved to database successfully")
            session.close()
            
        except Exception as e:
            print(f"[ERROR] Error saving to database: {e}")
            raise