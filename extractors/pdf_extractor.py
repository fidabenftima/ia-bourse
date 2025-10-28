
import re
import fitz
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class CompletePDFExtractor:
    """PDF extractor for financial documents"""
    
    def __init__(self, use_ocr=False):
        self.use_ocr = use_ocr
        self.current_year = None
        self.previous_year = None
    
    def extract_all_from_pdf(self, pdf_path):
        """Extract data from PDF"""
        logger.info(f"Extracting: {pdf_path}")
        
        try:
            doc = fitz.open(pdf_path)
            num_pages = len(doc)
            
            # Extract text from all pages
            full_text = ""
            for page_num in range(num_pages):
                page = doc[page_num]
                page_text = page.get_text("text")
                full_text += f"\n\n=== PAGE {page_num + 1} ===\n\n{page_text}"
            
            doc.close()
            
            # Detect years
            years = sorted(set(re.findall(r'31[/-]12[/-](\d{4})', full_text)), reverse=True)
            if len(years) >= 2:
                self.current_year = years[0]
                self.previous_year = years[1]
            else:
                self.current_year = "2020"
                self.previous_year = "2019"
            
            # Build result
            result = {
                'metadata': {
                    'nom_banque': 'Attijari Bank',
                    'exercice': int(self.current_year),
                    'date_cloture': f'31/12/{self.current_year}',
                    'devise': 'KDT'
                },
                'bilan': self._extract_bilan(full_text),
                'resultat': self._extract_resultat(full_text),
                'flux_tresorerie': {},
                'engagements_hors_bilan': [],
                'text': full_text,
                'texte_complet': full_text,
                'pages_count': num_pages,
                'structure': {
                    'has_bilan': bool(re.search(r'BILAN', full_text, re.I)),
                    'has_resultat': bool(re.search(r'RESULTAT', full_text, re.I)),
                    'has_flux': bool(re.search(r'FLUX', full_text, re.I)),
                    'has_notes': bool(re.search(r'NOTES', full_text, re.I))
                }
            }
            
            logger.info(f"Extracted: {len(full_text)} chars")
            logger.info(f"Assets: {len(result['bilan']['actif'])}")
            logger.info(f"Liabilities: {len(result['bilan']['passif'])}")
            
            return result
            
        except Exception as e:
            logger.error(f"Extraction error: {e}")
            raise
    
    def _extract_bilan(self, text):
        """Extract balance sheet"""
        bilan = {
            'actif': [],
            'passif': [],
            'capitaux_propres': {},
            'total_actif': 0,
            'total_passif': 0
        }
        
        # Find bilan section
        bilan_section = re.search(r'BILAN.*?(?=ETAT|NOTE|===\s*PAGE\s*\d+|$)', text, re.DOTALL | re.I)
        bilan_text = bilan_section.group(0) if bilan_section else text[:50000]
        
        # Extract assets - try multiple patterns
        patterns_ac = [
            r'AC(\d+)\s*[-–]\s*([^\n]+?)\s+\([\d-]+\)\s*(\d[\d\s]{4,})\s+(\d[\d\s]{4,})',
            r'AC(\d+)[^\d\n]{5,100}?(\d{6,})\s+(\d{6,})'
        ]
        
        found_ac = set()
        for pattern in patterns_ac:
            for match in re.finditer(pattern, bilan_text, re.I):
                try:
                    code = f"AC{match.group(1)}"
                    if code in found_ac:
                        continue
                    
                    groups = match.groups()
                    nums = [g for g in groups if g and re.search(r'\d{4,}', g)]
                    
                    if len(nums) >= 2:
                        n = self._clean_num(nums[-2])
                        n1 = self._clean_num(nums[-1])
                        
                        if 100 < n < 100000000:
                            found_ac.add(code)
                            desc = match.group(2).strip() if len(groups) > 2 else f"Actif {code}"
                            bilan['actif'].append({
                                'code': code,
                                'libelle': desc[:100],
                                'montant_n': n,
                                'montant_n_1': n1
                            })
                except:
                    pass
        
        # Extract liabilities
        patterns_pa = [
            r'PA(\d+)\s*[-–]\s*([^\n]+?)\s+\([\d-]+\)\s*(\d[\d\s]{4,})\s+(\d[\d\s]{4,})',
            r'PA(\d+)[^\d\n]{5,100}?(\d{6,})\s+(\d{6,})'
        ]
        
        found_pa = set()
        for pattern in patterns_pa:
            for match in re.finditer(pattern, bilan_text, re.I):
                try:
                    code = f"PA{match.group(1)}"
                    if code in found_pa:
                        continue
                    
                    groups = match.groups()
                    nums = [g for g in groups if g and re.search(r'\d{4,}', g)]
                    
                    if len(nums) >= 2:
                        n = self._clean_num(nums[-2])
                        n1 = self._clean_num(nums[-1])
                        
                        if 100 < n < 100000000:
                            found_pa.add(code)
                            desc = match.group(2).strip() if len(groups) > 2 else f"Passif {code}"
                            bilan['passif'].append({
                                'code': code,
                                'libelle': desc[:100],
                                'montant_n': n,
                                'montant_n_1': n1
                            })
                except:
                    pass
        
        # Extract totals
        total_ac = re.search(r'TOTAL\s+(?:DE\s+L.)?ACTIF[^\d]*?(\d[\d\s]{6,})', bilan_text, re.I)
        if total_ac:
            t = self._clean_num(total_ac.group(1))
            if t > 1000000:
                bilan['total_actif'] = t
        
        total_pa = re.search(r'TOTAL\s+(?:DU\s+)?PASSIF[^\d]*?(\d[\d\s]{6,})', bilan_text, re.I)
        if total_pa:
            t = self._clean_num(total_pa.group(1))
            if t > 1000000:
                bilan['total_passif'] = t
        
        if not bilan['total_actif'] and bilan['actif']:
            bilan['total_actif'] = sum(x['montant_n'] for x in bilan['actif'])
        
        if not bilan['total_passif'] and bilan['passif']:
            bilan['total_passif'] = sum(x['montant_n'] for x in bilan['passif'])
        
        return bilan
    
    def _extract_resultat(self, text):
        """Extract income statement"""
        resultat = {
            'produits_exploitation': [],
            'charges_exploitation': [],
            'produit_net_bancaire': 0,
            'resultat_net': 0
        }
        
        # Find resultat section
        res_section = re.search(r'ETAT DE RESULTAT.*?(?=ETAT|NOTE|===\s*PAGE|$)', text, re.DOTALL | re.I)
        res_text = res_section.group(0) if res_section else text[50000:100000]
        
        # Extract products
        patterns_pr = [
            r'PR(\d+)\s*[-–]\s*([^\n]+?)\s+\([\d-]+\)\s*(\d[\d\s]{3,})\s+(\d[\d\s]{3,})',
            r'PR(\d+)[^\d\n]{5,100}?(\d{5,})\s+(\d{5,})'
        ]
        
        found_pr = set()
        for pattern in patterns_pr:
            for match in re.finditer(pattern, res_text, re.I):
                try:
                    code = f"PR{match.group(1)}"
                    if code in found_pr:
                        continue
                    
                    groups = match.groups()
                    nums = [g for g in groups if g and re.search(r'\d{3,}', g)]
                    
                    if len(nums) >= 2:
                        n = self._clean_num(nums[-2])
                        n1 = self._clean_num(nums[-1])
                        
                        if 10 < n < 10000000:
                            found_pr.add(code)
                            desc = match.group(2).strip() if len(groups) > 2 else f"Produit {code}"
                            resultat['produits_exploitation'].append({
                                'code': code,
                                'libelle': desc[:100],
                                'montant_n': n,
                                'montant_n_1': n1,
                                'categorie': 'PRODUIT'
                            })
                except:
                    pass
        
        # Extract charges
        patterns_ch = [
            r'CH(\d+)\s*[-–]\s*([^\n]+?)\s+\([\d-]+\)\s*\((\d[\d\s]{3,})\)\s+\((\d[\d\s]{3,})\)',
            r'CH(\d+)[^\d\n]{5,100}?\((\d{5,})\)\s+\((\d{5,})\)'
        ]
        
        found_ch = set()
        for pattern in patterns_ch:
            for match in re.finditer(pattern, res_text, re.I):
                try:
                    code = f"CH{match.group(1)}"
                    if code in found_ch:
                        continue
                    
                    groups = match.groups()
                    nums = [g for g in groups if g and re.search(r'\d{3,}', g)]
                    
                    if len(nums) >= 2:
                        n = self._clean_num(nums[-2])
                        n1 = self._clean_num(nums[-1])
                        
                        if 10 < n < 10000000:
                            found_ch.add(code)
                            desc = match.group(2).strip() if len(groups) > 2 else f"Charge {code}"
                            resultat['charges_exploitation'].append({
                                'code': code,
                                'libelle': desc[:100],
                                'montant_n': n,
                                'montant_n_1': n1,
                                'categorie': 'CHARGE'
                            })
                except:
                    pass
        
        # Extract totals
        pnb = re.search(r'PRODUIT\s+NET\s+BANCAIRE[^\d]*?(\d[\d\s]{4,})', res_text, re.I)
        if pnb:
            resultat['produit_net_bancaire'] = self._clean_num(pnb.group(1))
        
        rn = re.search(r'RESULTAT\s+NET[^\d]*?(\d[\d\s]{4,})', res_text, re.I)
        if rn:
            resultat['resultat_net'] = self._clean_num(rn.group(1))
        
        return resultat
    
    def _clean_num(self, val):
        """Clean number"""
        if not val:
            return 0
        cleaned = re.sub(r'[^\d-]', '', str(val))
        try:
            return int(cleaned) if cleaned and cleaned != '-' else 0
        except:
            return 0