from pydantic import ValidationError
from typing import Dict, Any, List
from models.bank_models import (
    DocumentFinancierBancaire,
    BankInfo,
    PeriodInfo,
    BilanData,
    BilanPosteActif,
    BilanPostePassif,
    ResultatData,
    ResultatPoste
)
from datetime import datetime, date
from decimal import Decimal
from utils.logger import get_logger

logger = get_logger(__name__)

class FinancialValidator:
    """Validation et création de modèles Pydantic améliorée"""
    
    def validate_and_create_model(
        self, 
        data: Dict[str, Any]
    ) -> DocumentFinancierBancaire:
        """Valide et crée le modèle complet"""
        
        try:
            # Préparer les données
            prepared_data = self._prepare_data(data)
            
            # Créer le modèle
            doc = DocumentFinancierBancaire(**prepared_data)
            
            logger.info(" [SUCCESS] Validation réussie")
            logger.info(f"   - Banque: {doc.banque.nom}")
            logger.info(f"   - Exercice: {doc.periode.exercice}")
            if doc.bilan:
                logger.info(f"   - Total Actif: {doc.bilan.total_actif:,.0f} KDT")
                logger.info(f"   - Postes Actif: {len(doc.bilan.actif)}")
                logger.info(f"   - Postes Passif: {len(doc.bilan.passif)}")
            if doc.resultat:
                logger.info(f"   - Résultat Net: {doc.resultat.resultat_net:,.0f} KDT")
            
            return doc
            
        except ValidationError as e:
            logger.error(f" [ERROR] Erreur validation: {e}")
            # Tentative de correction automatique
            return self._auto_fix_and_retry(data, e)
    
    def _prepare_data(self, data: Dict) -> Dict:
        """Prépare les données pour validation"""
        
        metadata = data.get('metadata', {})
        
        prepared = {
            'document_type': self._detect_document_type(data),
            'banque': self._prepare_bank_info(metadata),
            'periode': self._prepare_period_info(metadata),
            'bilan': self._prepare_bilan(data.get('bilan')),
            'resultat': self._prepare_resultat(data.get('resultat')),
            'flux_tresorerie': None,
            'notes_importantes': data.get('analyses', {}).get('points_cles', []),
            'alertes': data.get('analyses', {}).get('alertes', []),
            'texte_complet': data.get('texte_complet', '')
        }
        
        return prepared
    
    def _prepare_bank_info(self, metadata: Dict) -> Dict:
        """Prépare BankInfo"""
        capital = metadata.get('capital_social', 0)
        
        return {
            'nom': metadata.get('nom_banque', 'Banque Inconnue'),
            'capital_social': self._to_decimal(capital) if capital else None
        }
    
    def _prepare_period_info(self, metadata: Dict) -> Dict:
        """Prépare PeriodInfo"""
        exercice = int(metadata.get('exercice', datetime.now().year))
        date_fin_str = metadata.get('date_cloture')
        
        # Parser la date de fin
        date_fin = self._parse_date(date_fin_str)
        if not date_fin:
            date_fin = date(exercice, 12, 31)
        
        return {
            'date_debut': date(exercice, 1, 1),
            'date_fin': date_fin,
            'exercice': exercice
        }
    
    def _prepare_bilan(self, bilan_data: Dict) -> Dict:
        """Prépare BilanData avec validation des postes"""
        if not bilan_data:
            return None
        
        # Préparer les postes d'actif
        actif_postes = []
        for poste in bilan_data.get('actif', []):
            actif_postes.append({
                'code': str(poste.get('code', '')),
                'libelle': str(poste.get('libelle', '')),
                'montant_n': self._to_decimal(poste.get('montant_n', 0)),
                'montant_n_1': self._to_decimal(poste.get('montant_n_1', 0))
            })
        
        # Préparer les postes de passif
        passif_postes = []
        for poste in bilan_data.get('passif', []):
            passif_postes.append({
                'code': str(poste.get('code', '')),
                'libelle': str(poste.get('libelle', '')),
                'montant_n': self._to_decimal(poste.get('montant_n', 0)),
                'montant_n_1': self._to_decimal(poste.get('montant_n_1', 0))
            })
        
        # Préparer capitaux propres
        cp_data = bilan_data.get('capitaux_propres', {})
        capitaux_propres = {}
        for key, value in cp_data.items():
            if value is not None:
                capitaux_propres[key] = self._to_decimal(value)
        
        # Calculer les totaux si manquants
        total_actif = self._to_decimal(bilan_data.get('total_actif', 0))
        total_passif = self._to_decimal(bilan_data.get('total_passif', 0))
        
        if total_actif == 0 and actif_postes:
            total_actif = sum(p['montant_n'] for p in actif_postes)
            logger.warning(f"Total actif recalculé: {total_actif}")
        
        if total_passif == 0 and passif_postes:
            total_passif = sum(p['montant_n'] for p in passif_postes)
            # Ajouter les capitaux propres
            for value in capitaux_propres.values():
                total_passif += value
            logger.warning(f"Total passif recalculé: {total_passif}")
        
        return {
            'actif': actif_postes,
            'passif': passif_postes,
            'capitaux_propres': capitaux_propres,
            'total_actif': total_actif,
            'total_passif': total_passif
        }
    
    def _prepare_resultat(self, resultat_data: Dict) -> Dict:
        """Prépare ResultatData avec correction automatique"""
        if not resultat_data:
            return None
        
        # Préparer les produits d'exploitation
        produits = []
        for produit in resultat_data.get('produits_exploitation', []):
            produit_clean = {
                'code': str(produit.get('code', '')),
                'libelle': str(produit.get('libelle', '')),
                'montant_n': self._to_decimal(produit.get('montant_n', 0)),
                'montant_n_1': self._to_decimal(produit.get('montant_n_1', 0)),
                'categorie': 'PRODUIT'
            }
            produits.append(produit_clean)
        
        # Préparer les charges d'exploitation
        charges = []
        for charge in resultat_data.get('charges_exploitation', []):
            charge_clean = {
                'code': str(charge.get('code', '')),
                'libelle': str(charge.get('libelle', '')),
                'montant_n': self._to_decimal(charge.get('montant_n', 0)),
                'montant_n_1': self._to_decimal(charge.get('montant_n_1', 0)),
                'categorie': 'CHARGE'
            }
            charges.append(charge_clean)
        
        return {
            'produits_exploitation': produits,
            'charges_exploitation': charges,
            'produit_net_bancaire': self._to_decimal(
                resultat_data.get('produit_net_bancaire', 0)
            ),
            'resultat_exploitation': self._to_decimal(
                resultat_data.get('resultat_exploitation', 0)
            ),
            'resultat_net': self._to_decimal(
                resultat_data.get('resultat_net', 0)
            ),
            'resultat_par_action': self._to_decimal(
                resultat_data.get('resultat_par_action')
            ) if resultat_data.get('resultat_par_action') else None
        }
    
    def _detect_document_type(self, data: Dict) -> str:
        """Détecte le type de document - CORRECTION ICI"""
        # Priorité: si bilan et résultat présents
        if data.get('bilan') and data.get('resultat'):
            return 'bilan'  # Document complet avec bilan
        elif data.get('bilan'):
            return 'bilan'
        elif data.get('resultat'):
            return 'etat_resultat'
        elif data.get('flux_tresorerie'):
            return 'flux_tresorerie'
        # CORRECTION: utiliser 'notes_etats_financiers' au lieu de 'notes'
        return 'notes_etats_financiers'
    
    def _to_decimal(self, value: Any) -> Decimal:
        """Convertit en Decimal de manière sûre"""
        if value is None:
            return Decimal(0)
        
        try:
            # Nettoyer la valeur si c'est une string
            if isinstance(value, str):
                value = value.replace(' ', '').replace(',', '')
            
            return Decimal(str(value))
        except:
            logger.warning(f"Impossible de convertir en Decimal: {value}")
            return Decimal(0)
    
    def _parse_date(self, date_str: Any) -> date:
        """Parse une date de manière robuste"""
        if isinstance(date_str, date):
            return date_str
        
        if isinstance(date_str, str):
            # Essayer différents formats
            formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%Y/%m/%d']
            for fmt in formats:
                try:
                    return datetime.strptime(date_str, fmt).date()
                except:
                    continue
        
        return None
    
    def _auto_fix_and_retry(
        self, 
        data: Dict, 
        error: ValidationError
    ) -> DocumentFinancierBancaire:
        """Tentative de correction automatique"""
        
        logger.warning(" Tentative de correction automatique...")
        
        # Corrections simples
        if 'metadata' not in data:
            data['metadata'] = {}
        
        # S'assurer que les listes existent
        if data.get('bilan'):
            if 'actif' not in data['bilan']:
                data['bilan']['actif'] = []
            if 'passif' not in data['bilan']:
                data['bilan']['passif'] = []
        
        if data.get('resultat'):
            if 'produits_exploitation' not in data['resultat']:
                data['resultat']['produits_exploitation'] = []
            if 'charges_exploitation' not in data['resultat']:
                data['resultat']['charges_exploitation'] = []
        
        # Réessayer
        try:
            prepared = self._prepare_data(data)
            doc = DocumentFinancierBancaire(**prepared)
            logger.info(" Correction automatique réussie")
            return doc
        except ValidationError as e:
            logger.error(f" [ERROR] Échec correction automatique")
            logger.error(f"Détails: {e}")
            raise