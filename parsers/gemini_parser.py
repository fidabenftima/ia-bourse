import google.generativeai as genai
import json
import re
from typing import Dict, Any, List
from utils.logger import get_logger

logger = get_logger(__name__)

class GeminiFinancialParser:
    """Parser amélioré avec fallback regex robuste"""
    
    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        
    def parse_financial_document(self, text: str, structure: Dict) -> Dict[str, Any]:
        """Parse document avec Gemini + fallback regex automatique"""
        
        result = {
            'metadata': self._extract_metadata(text),
            'bilan': None,
            'resultat': None,
            'flux_tresorerie': None,
            'engagements': [],
            'notes': []
        }
        
        # Extraire bilan
        if structure.get('has_bilan'):
            logger.info("🔍 Extraction du BILAN...")
            try:
                bilan_gemini = self._parse_bilan_with_gemini(text)
                if bilan_gemini and len(bilan_gemini.get('actif', [])) >= 5:
                    result['bilan'] = bilan_gemini
                    logger.info(f"✅ Gemini: {len(bilan_gemini['actif'])} actifs")
                else:
                    raise ValueError("Extraction incomplète")
            except Exception as e:
                logger.warning(f"⚠️ Gemini échoué: {e}")
                logger.info("🔄 Fallback REGEX...")
                result['bilan'] = self._parse_bilan_with_regex(text)
        
        # Extraire résultat
        if structure.get('has_resultat'):
            logger.info("🔍 Extraction du RÉSULTAT...")
            try:
                resultat_gemini = self._parse_resultat_with_gemini(text)
                has_data = (len(resultat_gemini.get('produits_exploitation', [])) > 0 or 
                           len(resultat_gemini.get('charges_exploitation', [])) > 0)
                if resultat_gemini and has_data:
                    result['resultat'] = resultat_gemini
                    logger.info(f"✅ Gemini: {len(resultat_gemini['produits_exploitation'])} produits")
                else:
                    raise ValueError("Extraction incomplète")
            except Exception as e:
                logger.warning(f"⚠️ Gemini échoué: {e}")
                logger.info("🔄 Fallback REGEX...")
                result['resultat'] = self._parse_resultat_with_regex(text)
        
        return result
    
    def _parse_bilan_with_regex(self, text: str) -> Dict:
        """🔧 CORRECTION MAJEURE : Extraction BILAN avec patterns robustes"""
        
        bilan = {
            'actif': [],
            'passif': [],
            'capitaux_propres': {},
            'total_actif': 0,
            'total_passif': 0
        }
        
        # Extraire section BILAN
        bilan_match = re.search(
            r'BILAN.*?(?=ETAT DES ENGAGEMENTS|ETAT DE RESULTAT|===\s*PAGE|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )
        bilan_text = bilan_match.group(0) if bilan_match else text[:40000]
        
        logger.info(f"📄 Section BILAN: {len(bilan_text)} caractères")
        
        # ========== ACTIF ==========
        # Pattern universel pour lignes d'ACTIF
        # Format: AC1- Description (note) montant_N montant_N-1 (variation) %
        actif_pattern = re.compile(
            r'AC(\d+)\s*[-–]\s*'  # AC1- ou AC1 -
            r'(.+?)'  # Description (non-greedy)
            r'\s+\([\d-]+\)\s*'  # Note (1-1)
            r'(\d[\d\s]{2,}?)'  # Montant N
            r'\s+'
            r'(\d[\d\s]{2,}?)'  # Montant N-1
            r'(?:\s+\(?([-\d\s]+)\)?)?'  # Variation (optionnelle)
            r'(?:\s+([-\d]+)%)?',  # % variation (optionnel)
            re.IGNORECASE
        )
        
        actifs_found = set()
        for match in actif_pattern.finditer(bilan_text):
            try:
                code_num = match.group(1)
                libelle = match.group(2).strip()
                montant_n = self._clean_number(match.group(3))
                montant_n_1 = self._clean_number(match.group(4))
                variation = self._clean_number(match.group(5)) if match.group(5) else None
                var_pct = float(match.group(6)) if match.group(6) else None
                
                # Validation : montants réalistes pour une banque (KDT)
                if 10 < montant_n < 100_000_000:
                    key = f"AC{code_num}_{montant_n}"
                    if key not in actifs_found:
                        actifs_found.add(key)
                        bilan['actif'].append({
                            'code': f"AC{code_num}",
                            'libelle': libelle[:150],
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation,
                            'variation_pourcentage': var_pct
                        })
                        logger.debug(f"✅ AC{code_num}: {libelle[:40]} = {montant_n:,} KDT")
                        
            except Exception as e:
                logger.debug(f"⚠️ Erreur actif: {e}")
                continue
        
        # ========== PASSIF ==========
        passif_pattern = re.compile(
            r'PA(\d+)\s*[-–]\s*'
            r'(.+?)'
            r'\s+\([\d-]+\)\s*'
            r'(\d[\d\s]{2,}?)'
            r'\s+'
            r'(\d[\d\s]{2,}?)'
            r'(?:\s+\(?([-\d\s]+)\)?)?'
            r'(?:\s+([-\d]+)%)?',
            re.IGNORECASE
        )
        
        passifs_found = set()
        for match in passif_pattern.finditer(bilan_text):
            try:
                code_num = match.group(1)
                libelle = match.group(2).strip()
                montant_n = self._clean_number(match.group(3))
                montant_n_1 = self._clean_number(match.group(4))
                variation = self._clean_number(match.group(5)) if match.group(5) else None
                var_pct = float(match.group(6)) if match.group(6) else None
                
                if 10 < montant_n < 100_000_000:
                    key = f"PA{code_num}_{montant_n}"
                    if key not in passifs_found:
                        passifs_found.add(key)
                        bilan['passif'].append({
                            'code': f"PA{code_num}",
                            'libelle': libelle[:150],
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation,
                            'variation_pourcentage': var_pct
                        })
                        logger.debug(f"✅ PA{code_num}: {libelle[:40]} = {montant_n:,} KDT")
                        
            except Exception as e:
                logger.debug(f"⚠️ Erreur passif: {e}")
                continue
        
        # ========== CAPITAUX PROPRES ==========
        cp_pattern = re.compile(
            r'CP(\d+)\s*[-–]\s*(.+?)\s+(\d[\d\s]{2,})\s+(\d[\d\s]{2,})',
            re.IGNORECASE
        )
        
        for match in cp_pattern.finditer(bilan_text):
            try:
                code_num = match.group(1)
                libelle = match.group(2).strip().lower()
                montant_n = self._clean_number(match.group(3))
                
                if 'capital' in libelle and 'capitaux' not in libelle:
                    bilan['capitaux_propres']['capital'] = montant_n
                elif 'reserve' in libelle or 'réserve' in libelle:
                    bilan['capitaux_propres']['reserves'] = montant_n
                elif 'resultat' in libelle or 'résultat' in libelle:
                    bilan['capitaux_propres']['resultat'] = montant_n
                    
            except Exception as e:
                logger.debug(f"⚠️ Erreur CP: {e}")
                continue
        
        # ========== TOTAUX ==========
        # Total ACTIF
        total_actif_matches = re.finditer(
            r'TOTAL\s+(?:DE\s+L[\'"]?\s*)?ACTIF[^\d\n]*?(\d[\d\s]{5,})\s+(\d[\d\s]{5,})',
            bilan_text,
            re.IGNORECASE
        )
        for match in total_actif_matches:
            montant = self._clean_number(match.group(1))
            if montant > 1_000_000:  # Validation : total > 1M KDT
                bilan['total_actif'] = montant
                logger.info(f"💰 Total ACTIF: {montant:,} KDT")
                break
        
        # Total PASSIF
        total_passif_matches = re.finditer(
            r'TOTAL\s+(?:DU\s+)?PASSIF(?:\s+ET\s+CAPITAUX\s+PROPRES)?[^\d\n]*?(\d[\d\s]{5,})\s+(\d[\d\s]{5,})',
            bilan_text,
            re.IGNORECASE
        )
        for match in total_passif_matches:
            montant = self._clean_number(match.group(1))
            if montant > 1_000_000:
                bilan['total_passif'] = montant
                logger.info(f"💰 Total PASSIF: {montant:,} KDT")
                break
        
        # Recalcul si manquant
        if bilan['total_actif'] == 0 and bilan['actif']:
            bilan['total_actif'] = sum(p['montant_n'] for p in bilan['actif'])
            logger.warning(f"⚠️ Total actif recalculé: {bilan['total_actif']:,}")
        
        if bilan['total_passif'] == 0 and bilan['passif']:
            bilan['total_passif'] = sum(p['montant_n'] for p in bilan['passif'])
            bilan['total_passif'] += sum(bilan['capitaux_propres'].values())
            logger.warning(f"⚠️ Total passif recalculé: {bilan['total_passif']:,}")
        
        logger.info(f"📊 Bilan: {len(bilan['actif'])} actifs, {len(bilan['passif'])} passifs")
        
        return bilan
    
    def _parse_resultat_with_regex(self, text: str) -> Dict:
        """🔧 CORRECTION MAJEURE : Extraction RÉSULTAT avec patterns robustes"""
        
        resultat = {
            'produits_exploitation': [],
            'charges_exploitation': [],
            'produit_net_bancaire': 0,
            'resultat_exploitation': 0,
            'resultat_net': 0
        }
        
        # Extraire section RÉSULTAT
        resultat_match = re.search(
            r'ETAT DE RESULTAT.*?(?=ETAT DES FLUX|===\s*PAGE\s*\d+\s*===|$)',
            text,
            re.DOTALL | re.IGNORECASE
        )
        resultat_text = resultat_match.group(0) if resultat_match else text[:40000]
        
        logger.info(f"📄 Section RÉSULTAT: {len(resultat_text)} caractères")
        
        # ========== PRODUITS ==========
        # Pattern pour PRODUITS (sans parenthèses)
        produit_pattern = re.compile(
            r'PR(\d+)\s*[-–]\s*'
            r'(.+?)'
            r'\s+\([\d-]+\)\s*'
            r'(\d[\d\s]{2,}?)'
            r'\s+'
            r'(\d[\d\s]{2,}?)'
            r'(?:\s+\(?([-\d\s]+)\)?)?'
            r'(?:\s+([-\d]+)%)?',
            re.IGNORECASE
        )
        
        produits_found = set()
        for match in produit_pattern.finditer(resultat_text):
            try:
                code_num = match.group(1)
                libelle = match.group(2).strip()
                montant_n = self._clean_number(match.group(3))
                montant_n_1 = self._clean_number(match.group(4))
                variation = self._clean_number(match.group(5)) if match.group(5) else None
                var_pct = float(match.group(6)) if match.group(6) else None
                
                # Validation
                if 100 < montant_n < 10_000_000:
                    key = f"PR{code_num}_{montant_n}"
                    if key not in produits_found:
                        produits_found.add(key)
                        resultat['produits_exploitation'].append({
                            'code': f"PR{code_num}",
                            'libelle': libelle[:150],
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation,
                            'variation_pourcentage': var_pct,
                            'categorie': 'PRODUIT'
                        })
                        logger.debug(f"✅ PR{code_num}: {libelle[:40]} = {montant_n:,}")
                        
            except Exception as e:
                logger.debug(f"⚠️ Erreur produit: {e}")
                continue
        
        # ========== CHARGES ==========
        # Pattern pour CHARGES (entre parenthèses)
        charge_pattern = re.compile(
            r'CH(\d+)\s*[-–]\s*'
            r'(.+?)'
            r'\s+\([\d-]+\)\s*'
            r'\((\d[\d\s]{2,}?)\)'
            r'\s+'
            r'\((\d[\d\s]{2,}?)\)'
            r'(?:\s+\(?([-\d\s]+)\)?)?'
            r'(?:\s+([-\d]+)%)?',
            re.IGNORECASE
        )
        
        charges_found = set()
        for match in charge_pattern.finditer(resultat_text):
            try:
                code_num = match.group(1)
                libelle = match.group(2).strip()
                montant_n = self._clean_number(match.group(3))
                montant_n_1 = self._clean_number(match.group(4))
                variation = self._clean_number(match.group(5)) if match.group(5) else None
                var_pct = float(match.group(6)) if match.group(6) else None
                
                if 100 < montant_n < 10_000_000:
                    key = f"CH{code_num}_{montant_n}"
                    if key not in charges_found:
                        charges_found.add(key)
                        resultat['charges_exploitation'].append({
                            'code': f"CH{code_num}",
                            'libelle': libelle[:150],
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation,
                            'variation_pourcentage': var_pct,
                            'categorie': 'CHARGE'
                        })
                        logger.debug(f"✅ CH{code_num}: {libelle[:40]} = {montant_n:,}")
                        
            except Exception as e:
                logger.debug(f"⚠️ Erreur charge: {e}")
                continue
        
        # ========== TOTAUX ==========
        # PNB
        pnb_match = re.search(
            r'PRODUIT\s+NET\s+BANCAIRE[^\d\n]*?(\d[\d\s]{4,})\s+(\d[\d\s]{4,})',
            resultat_text,
            re.IGNORECASE
        )
        if pnb_match:
            resultat['produit_net_bancaire'] = self._clean_number(pnb_match.group(1))
            logger.info(f"💰 PNB: {resultat['produit_net_bancaire']:,} KDT")
        
        # RÉSULTAT NET
        rn_match = re.search(
            r'RESULTAT\s+NET\s+DE\s+LA\s+PERIODE[^\d\n]*?(\d[\d\s]{4,})\s+(\d[\d\s]{4,})',
            resultat_text,
            re.IGNORECASE
        )
        if rn_match:
            resultat['resultat_net'] = self._clean_number(rn_match.group(1))
            logger.info(f"💰 Résultat NET: {resultat['resultat_net']:,} KDT")
        
        logger.info(f"📊 Résultat: {len(resultat['produits_exploitation'])} produits, "
                   f"{len(resultat['charges_exploitation'])} charges")
        
        return resultat
    
    def _parse_bilan_with_gemini(self, text: str) -> Dict:
        """Méthode Gemini (garde le code existant)"""
        # Code existant inchangé
        pass
    
    def _parse_resultat_with_gemini(self, text: str) -> Dict:
        """Méthode Gemini (garde le code existant)"""
        # Code existant inchangé
        pass
    
    def _extract_metadata(self, text: str) -> Dict:
        """Extraction métadonnées"""
        metadata = {}
        
        bank_match = re.search(r'(Attijari\s+Bank)', text[:2000], re.IGNORECASE)
        metadata['nom_banque'] = bank_match.group(1) if bank_match else 'Attijari Bank'
        
        year_match = re.search(r'31[/-]12[/-](\d{4})', text[:3000])
        if year_match:
            metadata['exercice'] = int(year_match.group(1))
            metadata['date_cloture'] = f"31/12/{year_match.group(1)}"
        else:
            metadata['exercice'] = 2020
            metadata['date_cloture'] = '31/12/2020'
        
        metadata['devise'] = 'KDT'
        
        return metadata
    
    def _clean_number(self, value: str) -> int:
        """Nettoie et convertit un nombre - AMÉLIORÉ"""
        if not value:
            return 0
        
        # Retirer espaces et séparateurs
        value_str = str(value).replace(' ', '').replace(',', '').replace('\xa0', '')
        
        # Garder uniquement chiffres et signe moins
        cleaned = re.sub(r'[^\d-]', '', value_str)
        
        if not cleaned or cleaned == '-':
            return 0
        
        try:
            return int(cleaned)
        except ValueError:
            return 0