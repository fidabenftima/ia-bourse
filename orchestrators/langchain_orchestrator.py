from langchain_google_genai import GoogleGenerativeAI
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import Dict, List, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class FinancialOrchestrator:
    """Orchestration et enrichissement avec LangChain"""
    
    def __init__(self, api_key: str):
        # CORRECTION: Utiliser le bon nom de modèle
        self.llm = GoogleGenerativeAI(
            model="gemini-flash-latest",
            google_api_key=api_key,
            temperature=0.1
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    def enrich_financial_data(self, parsed_data: Dict) -> Dict:
        """Enrichit les données avec analyses"""
        
        enriched = parsed_data.copy()
        
        # Calcul des ratios
        if parsed_data.get('bilan') and parsed_data.get('resultat'):
            enriched['ratios'] = self._calculate_ratios(
                parsed_data['bilan'],
                parsed_data['resultat']
            )
        
        # Génération d'analyses
        enriched['analyses'] = {
            'resume': self._generate_summary(parsed_data),
            'points_cles': self._extract_key_points(parsed_data),
            'alertes': self._detect_alerts(parsed_data)
        }
        
        return enriched
    
    def _calculate_ratios(self, bilan: Dict, resultat: Dict) -> Dict:
        """Calcul des ratios financiers"""
        
        ratios = {}
        
        try:
            # Ratio de liquidité
            if bilan.get('total_actif'):
                actif_circulant = sum(
                    p['montant_n'] for p in bilan.get('actif', [])[:3]
                )
                ratios['liquidite_generale'] = (
                    actif_circulant / bilan['total_actif'] * 100
                )
            
            # ROE (Return on Equity)
            if bilan.get('capitaux_propres') and resultat.get('resultat_net'):
                cp_total = sum(bilan['capitaux_propres'].values())
                if cp_total > 0:
                    ratios['roe'] = (resultat['resultat_net'] / cp_total) * 100
            
            # Ratio de solvabilité
            if bilan.get('total_actif') and bilan.get('total_passif'):
                ratios['solvabilite'] = (
                    sum(bilan.get('capitaux_propres', {}).values()) / 
                    bilan['total_actif'] * 100
                )
            
        except Exception as e:
            logger.error(f"Erreur calcul ratios: {e}")
        
        return ratios
    
    def _generate_summary(self, data: Dict) -> str:
        """Génère un résumé avec LangChain"""
        
        template = """
        Génère un résumé concis de ces états financiers bancaires:
        
        Banque: {nom_banque}
        Exercice: {exercice}
        Résultat net: {resultat_net} KDT
        Total actif: {total_actif} KDT
        
        Résumé en 3-4 phrases clés:
        """
        
        prompt = PromptTemplate(
            template=template,
            input_variables=['nom_banque', 'exercice', 'resultat_net', 'total_actif']
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        try:
            result = chain.run(
                nom_banque=data.get('metadata', {}).get('nom_banque', 'N/A'),
                exercice=data.get('metadata', {}).get('exercice', 'N/A'),
                resultat_net=data.get('resultat', {}).get('resultat_net', 0),
                total_actif=data.get('bilan', {}).get('total_actif', 0)
            )
            return result
        except Exception as e:
            logger.error(f"Erreur génération résumé: {e}")
            return "Résumé non disponible"
    
    def _extract_key_points(self, data: Dict) -> List[str]:
        """Extrait les points clés"""
        
        points = []
        
        # Résultat
        if data.get('resultat'):
            resultat = data['resultat']
            if resultat.get('resultat_net'):
                points.append(
                    f"Résultat net: {resultat['resultat_net']:,.0f} KDT"
                )
            if resultat.get('produit_net_bancaire'):
                points.append(
                    f"PNB: {resultat['produit_net_bancaire']:,.0f} KDT"
                )
        
        # Bilan
        if data.get('bilan'):
            bilan = data['bilan']
            if bilan.get('total_actif'):
                points.append(
                    f"Total actif: {bilan['total_actif']:,.0f} KDT"
                )
        
        # Ratios
        if data.get('ratios'):
            ratios = data['ratios']
            if ratios.get('roe'):
                points.append(f"ROE: {ratios['roe']:.2f}%")
        
        return points[:5]  # Max 5 points
    
    def _detect_alerts(self, data: Dict) -> List[str]:
        """Détecte les alertes financières"""
        
        alerts = []
        
        try:
            # Vérifier résultat négatif
            resultat_net = data.get('resultat', {}).get('resultat_net')
            if resultat_net is not None and resultat_net < 0:
                alerts.append("⚠ Résultat net négatif")
            
            # Vérifier déséquilibre bilan
            if data.get('bilan'):
                bilan = data['bilan']
                actif = bilan.get('total_actif', 0)
                passif = bilan.get('total_passif', 0)
                if actif and passif and abs(actif - passif) > 1000:  # Tolérance 1000 KDT
                    alerts.append("⚠ Bilan déséquilibré")
            
            # Vérifier ratio de solvabilité
            solvabilite = data.get('ratios', {}).get('solvabilite')
            if solvabilite is not None and solvabilite < 8:
                alerts.append("⚠ Ratio de solvabilité faible")
        
        except Exception as e:
            logger.error(f"Erreur détection alertes: {e}")
        
        return alerts