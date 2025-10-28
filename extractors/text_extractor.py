

import re
from decimal import Decimal
from typing import Dict, List, Optional
import fitz  # PyMuPDF

class CompletePDFExtractor:
    """Extracteur complet pour états financiers bancaires"""
    
    def __init__(self):
        self.current_year = None
        self.previous_year = None
    
    def extract_all_from_pdf(self, pdf_path: str) -> Dict:
        """
        Extraction COMPLÈTE du PDF - toutes les pages
        CORRECTION: Clés cohérentes + toutes opérations avant doc.close()
        """
        doc = fitz.open(pdf_path)
        
        # Initialiser la structure de résultat
        result = {
            'metadata': {},
            'bilan': {
                'actif': [],
                'passif': [],
                'capitaux_propres': {},
                'total_actif': 0,
                'total_passif': 0
            },
            'resultat': {
                'produits_exploitation': [],
                'charges_exploitation': [],
                'produit_net_bancaire': 0,
                'resultat_exploitation': 0,
                'resultat_net': 0
            },
            'flux_tresorerie': {},
            'engagements_hors_bilan': [],
            'text': '',  # CORRECTION: Utiliser 'text' au lieu de 'texte_complet'
            'texte_complet': '',  # Garder aussi pour compatibilité
            'pages_count': 0,
            'structure': {}  # Ajouter pour compatibilité avec parser
        }
        
        # CORRECTION: Stocker le nombre de pages AVANT de fermer le document
        num_pages = len(doc)
        result['pages_count'] = num_pages
        
        # Extraire TOUTES les pages
        full_text = ""
        for page_num in range(num_pages):
            page = doc[page_num]
            page_text = page.get_text("text")
            full_text += f"\n\n=== PAGE {page_num + 1} ===\n\n{page_text}"
        
        # CORRECTION: Stocker dans les deux clés pour compatibilité
        result['text'] = full_text
        result['texte_complet'] = full_text
        
        # CORRECTION: Fermer le document APRÈS avoir extrait tout le texte
        doc.close()
        
        # Maintenant on peut faire toutes les analyses sur le texte extrait
        # Détecter les années automatiquement
        self._detect_years(full_text)
        
        # Extraire métadonnées
        result['metadata'] = self._extract_metadata(full_text)
        
        # Extraire BILAN COMPLET avec variations
        result['bilan'] = self._extract_bilan_complete(full_text)
        
        # Extraire RESULTAT COMPLET avec variations
        result['resultat'] = self._extract_resultat_complete(full_text)
        
        # Extraire flux de trésorerie
        result['flux_tresorerie'] = self._extract_flux_tresorerie(full_text)
        
        # Extraire engagements hors bilan
        result['engagements_hors_bilan'] = self._extract_hors_bilan(full_text)
        
        # Analyser structure
        result['structure'] = self._analyze_structure(full_text)
        
        # Afficher les statistiques
        print(f" Extraction complète:")
        print(f"   - {num_pages} pages analysées")
        print(f"   - {len(result['text'])} caractères")
        print(f"   - {len(result['bilan']['actif'])} postes d'actif")
        print(f"   - {len(result['bilan']['passif'])} postes de passif")
        print(f"   - {len(result['resultat']['produits_exploitation'])} produits")
        print(f"   - {len(result['resultat']['charges_exploitation'])} charges")
        
        return result
    
    def _analyze_structure(self, text: str) -> Dict:
        """Analyse la structure du document"""
        return {
            'has_bilan': bool(re.search(r'BILAN', text, re.IGNORECASE)),
            'has_resultat': bool(re.search(r'(RESULTAT|ÉTAT DE RÉSULTAT)', text, re.IGNORECASE)),
            'has_flux': bool(re.search(r'FLUX DE TRÉSORERIE', text, re.IGNORECASE)),
            'has_notes': bool(re.search(r'NOTES', text, re.IGNORECASE)),
        }
    
    def _detect_years(self, text: str):
        """Détecte automatiquement les années N et N-1"""
        # Chercher les années dans le format "31/12/2020" et "31/12/2019"
        year_pattern = r'31[/-]12[/-](\d{4})'
        years = sorted(set(re.findall(year_pattern, text)), reverse=True)
        
        if len(years) >= 2:
            self.current_year = years[0]
            self.previous_year = years[1]
            print(f"📅 Années détectées: N={self.current_year}, N-1={self.previous_year}")
        else:
            # Fallback: chercher n'importe quelle année entre 2015-2025
            all_years = sorted(set(re.findall(r'\b(20[12]\d)\b', text)), reverse=True)
            if len(all_years) >= 2:
                self.current_year = all_years[0]
                self.previous_year = all_years[1]
                print(f"📅 Années détectées (fallback): N={self.current_year}, N-1={self.previous_year}")
            else:
                self.current_year = "2020"
                self.previous_year = "2019"
    
    def _extract_metadata(self, text: str) -> Dict:
        """Extraction métadonnées"""
        metadata = {
            'nom_banque': 'Attijari Bank',
            'exercice': int(self.current_year) if self.current_year else 2020,
            'date_cloture': f'31/12/{self.current_year}',
            'devise': 'KDT'
        }
        
        # CORRECTION: Expression régulière simplifiée et sécurisée
        # Chercher le nom de la banque
        bank_pattern = r'(?:Banque|BANQUE)\s+([A-Za-zÀ-ÿ\s]+(?:Bank|BANK)?)'
        bank_match = re.search(bank_pattern, text[:3000])
        if bank_match:
            metadata['nom_banque'] = bank_match.group(0).strip()
        
        # Extraire capital social
        capital_match = re.search(r'capital.*?(\d[\d\s]+)\s*dinars', text[:5000], re.IGNORECASE)
        if capital_match:
            metadata['capital_social'] = self._clean_number(capital_match.group(1))
        
        return metadata
    
    def _extract_bilan_complete(self, text: str) -> Dict:
        """
        Extraction COMPLÈTE du BILAN avec TOUTES les variations
        """
        bilan = {
            'actif': [],
            'passif': [],
            'capitaux_propres': {},
            'total_actif': 0,
            'total_passif': 0
        }
        
        # CORRECTION: Patterns simplifiés et sécurisés
        # Pattern AMÉLIORÉ pour ACTIF - plus flexible
        # Formats possibles: AC1- Description ... montant_n montant_n_1 variation %
        actif_patterns = [
            r'(AC\d+)[^\n]*?([A-Za-zÀ-ÿ\s][^\d\n]{10,80}?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})\s+\(?([-\d\s]+)\)?\s+([-\d,\.]+)\s*%',
            r'(AC\d+)[^\n]*?([^\n]+?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})\s+([-\d\s]+)\s+([-\d,\.]+)%'
        ]
        
        for pattern in actif_patterns:
            for match in re.finditer(pattern, text):
                try:
                    code = match.group(1).strip()
                    libelle = match.group(2).strip()[:100]  # Limiter la taille
                    montant_n = self._clean_number(match.group(3))
                    montant_n_1 = self._clean_number(match.group(4))
                    variation_montant = self._clean_number(match.group(5))
                    variation_pct = self._parse_percentage(match.group(6))
                    
                    if montant_n > 0:  # Vérifier que ce n'est pas une ligne vide
                        bilan['actif'].append({
                            'code': code,
                            'libelle': libelle,
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation_montant,
                            'variation_pourcentage': variation_pct
                        })
                except Exception as e:
                    continue
        
        # CORRECTION: Pattern pour PASSIF simplifié
        passif_patterns = [
            r'(PA\d+)[^\n]*?([A-Za-zÀ-ÿ\s][^\d\n]{10,80}?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})\s+\(?([-\d\s]+)\)?\s+([-\d,\.]+)\s*%',
            r'(PA\d+)[^\n]*?([^\n]+?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})\s+([-\d\s]+)\s+([-\d,\.]+)%'
        ]
        
        for pattern in passif_patterns:
            for match in re.finditer(pattern, text):
                try:
                    code = match.group(1).strip()
                    libelle = match.group(2).strip()[:100]
                    montant_n = self._clean_number(match.group(3))
                    montant_n_1 = self._clean_number(match.group(4))
                    variation_montant = self._clean_number(match.group(5))
                    variation_pct = self._parse_percentage(match.group(6))
                    
                    if montant_n > 0:
                        bilan['passif'].append({
                            'code': code,
                            'libelle': libelle,
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation_montant,
                            'variation_pourcentage': variation_pct
                        })
                except Exception as e:
                    continue
        
        # CORRECTION: Pattern pour CAPITAUX PROPRES simplifié
        cp_patterns = [
            r'(CP\d+)[^\n]*?([^\d\n]+?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})',
            r'(CP\d+)[\s-]*([A-Za-zÀ-ÿ\s][^\d]{5,50}?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})'
        ]
        
        for pattern in cp_patterns:
            for match in re.finditer(pattern, text):
                try:
                    code = match.group(1).strip()
                    libelle = match.group(2).strip().lower()
                    montant_n = self._clean_number(match.group(3))
                    
                    if 'capital' in libelle:
                        bilan['capitaux_propres']['capital'] = montant_n
                    elif 'reserve' in libelle or 'réserve' in libelle:
                        bilan['capitaux_propres']['reserves'] = montant_n
                    elif 'resultat' in libelle or 'résultat' in libelle:
                        bilan['capitaux_propres']['resultat'] = montant_n
                except Exception as e:
                    continue
        
        # Extraire TOTAL ACTIF
        total_actif_match = re.search(
            r"TOTAL\s+(?:DE\s+L[''])?ACTIF[^\d\n]*?(\d[\d\s]{5,})",
            text,
            re.IGNORECASE
        )
        if total_actif_match:
            bilan['total_actif'] = self._clean_number(total_actif_match.group(1))
        
        # Extraire TOTAL PASSIF
        total_passif_match = re.search(
            r'TOTAL\s+(?:DU\s+)?PASSIF[^\d\n]*?(\d[\d\s]{5,})',
            text,
            re.IGNORECASE
        )
        if total_passif_match:
            bilan['total_passif'] = self._clean_number(total_passif_match.group(1))
        
        # Si totaux manquants, les calculer
        if bilan['total_actif'] == 0 and bilan['actif']:
            bilan['total_actif'] = sum(p['montant_n'] for p in bilan['actif'])
        
        if bilan['total_passif'] == 0 and bilan['passif']:
            bilan['total_passif'] = sum(p['montant_n'] for p in bilan['passif'])
            bilan['total_passif'] += sum(bilan['capitaux_propres'].values())
        
        return bilan
    
    def _extract_resultat_complete(self, text: str) -> Dict:
        """
        Extraction COMPLÈTE de l'ÉTAT DE RÉSULTAT avec variations
        """
        resultat = {
            'produits_exploitation': [],
            'charges_exploitation': [],
            'produit_net_bancaire': 0,
            'resultat_exploitation': 0,
            'resultat_net': 0
        }
        
        # CORRECTION: Patterns simplifiés
        # Pattern pour PRODUITS - plusieurs variantes
        produit_patterns = [
            r'(PR\d+)[^\n]*?([A-Za-zÀ-ÿ\s][^\d\n]{10,80}?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})\s+([-\d\s]+)\s+([-\d,\.]+)\s*%',
            r'(PR\d+)[\s-]*([^\n]+?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})'
        ]
        
        for pattern in produit_patterns:
            for match in re.finditer(pattern, text):
                try:
                    code = match.group(1).strip()
                    libelle = match.group(2).strip()[:100]
                    montant_n = self._clean_number(match.group(3))
                    montant_n_1 = self._clean_number(match.group(4))
                    
                    variation_montant = 0
                    variation_pct = 0
                    if len(match.groups()) >= 6:
                        variation_montant = self._clean_number(match.group(5))
                        variation_pct = self._parse_percentage(match.group(6))
                    
                    if montant_n > 0:
                        resultat['produits_exploitation'].append({
                            'code': code,
                            'libelle': libelle,
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation_montant,
                            'variation_pourcentage': variation_pct,
                            'categorie': 'PRODUIT'
                        })
                except Exception as e:
                    continue
        
        # CORRECTION: Pattern pour CHARGES simplifié
        charge_patterns = [
            r'(CH\d+)[^\n]*?([A-Za-zÀ-ÿ\s][^\d\n]{10,80}?)\s+\((\d[\d\s]{3,})\)\s+\((\d[\d\s]{3,})\)\s+([-\d\s]+)\s+([-\d,\.]+)\s*%',
            r'(CH\d+)[^\n]*?([^\n]+?)\s+\((\d[\d\s]{3,})\)\s+\((\d[\d\s]{3,})\)'
        ]
        
        for pattern in charge_patterns:
            for match in re.finditer(pattern, text):
                try:
                    code = match.group(1).strip()
                    libelle = match.group(2).strip()[:100]
                    montant_n = self._clean_number(match.group(3))
                    montant_n_1 = self._clean_number(match.group(4))
                    
                    variation_montant = 0
                    variation_pct = 0
                    if len(match.groups()) >= 6:
                        variation_montant = self._clean_number(match.group(5))
                        variation_pct = self._parse_percentage(match.group(6))
                    
                    if montant_n > 0:
                        resultat['charges_exploitation'].append({
                            'code': code,
                            'libelle': libelle,
                            'montant_n': montant_n,
                            'montant_n_1': montant_n_1,
                            'variation_montant': variation_montant,
                            'variation_pourcentage': variation_pct,
                            'categorie': 'CHARGE'
                        })
                except Exception as e:
                    continue
        
        # Extraire PRODUIT NET BANCAIRE
        pnb_match = re.search(
            r'PRODUIT\s+NET\s+BANCAIRE[^\d\n]*?(\d[\d\s]{4,})',
            text,
            re.IGNORECASE
        )
        if pnb_match:
            resultat['produit_net_bancaire'] = self._clean_number(pnb_match.group(1))
        
        # Extraire RÉSULTAT NET
        rn_patterns = [
            r'RESULTAT\s+NET\s+DE\s+LA\s+PERIODE[^\d\n]*?(\d[\d\s]{4,})',
            r'RESULTAT\s+NET[^\d\n]*?(\d[\d\s]{4,})'
        ]
        for pattern in rn_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                resultat['resultat_net'] = self._clean_number(match.group(1))
                break
        
        return resultat
    
    def _extract_flux_tresorerie(self, text: str) -> Dict:
        """Extraction flux de trésorerie"""
        flux = {
            'flux_exploitation': 0,
            'flux_investissement': 0,
            'flux_financement': 0,
            'variation_nette': 0
        }
        
        # Flux exploitation
        flux_exp = re.search(
            r'FLUX.*?EXPLOITATION[^\d\n]*?(\d[\d\s]{4,})',
            text,
            re.IGNORECASE
        )
        if flux_exp:
            flux['flux_exploitation'] = self._clean_number(flux_exp.group(1))
        
        # Flux investissement
        flux_inv = re.search(
            r'FLUX.*?INVESTISSEMENT[^\d\n]*?\(?([-\d\s]+)\)?',
            text,
            re.IGNORECASE
        )
        if flux_inv:
            flux['flux_investissement'] = self._clean_number(flux_inv.group(1))
        
        return flux
    
    def _extract_hors_bilan(self, text: str) -> List[Dict]:
        """Extraction engagements hors bilan"""
        engagements = []
        
        # CORRECTION: Pattern simplifié
        # Pattern pour engagements hors bilan
        hb_pattern = r'(HB\d+)[^\n]*?([^\d\n]+?)\s+(\d[\d\s]{3,})\s+(\d[\d\s]{3,})'
        
        for match in re.finditer(hb_pattern, text):
            try:
                engagements.append({
                    'code': match.group(1).strip(),
                    'libelle': match.group(2).strip()[:100],
                    'montant_n': self._clean_number(match.group(3)),
                    'montant_n_1': self._clean_number(match.group(4))
                })
            except Exception as e:
                continue
        
        return engagements
    
    def _clean_number(self, value: str) -> int:
        """Nettoie et convertit un nombre"""
        if not value:
            return 0
        
        # Supprimer espaces, virgules, points (sauf si décimal)
        cleaned = str(value).replace(' ', '').replace(',', '')
        # Garder seulement chiffres et signe négatif
        cleaned = re.sub(r'[^\d-]', '', cleaned)
        
        try:
            return int(cleaned) if cleaned and cleaned != '-' else 0
        except:
            return 0
    
    def _parse_percentage(self, value: str) -> float:
        """Parse un pourcentage"""
        try:
            cleaned = str(value).replace(' ', '').replace(',', '.').replace('%', '')
            return float(cleaned)
        except:
            return 0.0