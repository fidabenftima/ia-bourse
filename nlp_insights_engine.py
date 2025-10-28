"""
Moteur NLP avancé pour extraction d'insights textuels
"""

import re
from typing import Dict, List, Any
from collections import Counter
import spacy
from textblob import TextBlob
from utils.logger import get_logger

logger = get_logger(__name__)

class NLPInsightsEngine:
    """Moteur d'analyse NLP pour extraction d'insights depuis le texte"""
    
    def __init__(self):
        # Charger modèle spaCy (français)
        try:
            self.nlp = spacy.load('fr_core_news_sm')
        except:
            logger.warning("Modèle spaCy non trouvé, installation recommandée")
            self.nlp = None
        
        # Dictionnaires de termes financiers
        self.risk_keywords = {
            'critique': 3,
            'alerte': 3,
            'dégradation': 2,
            'insuffisant': 2,
            'faible': 1,
            'difficultés': 2,
            'provisions': 1,
            'dépréciation': 2,
            'défaillance': 3,
            'contentieux': 2
        }
        
        self.positive_keywords = {
            'croissance': 2,
            'amélioration': 2,
            'performance': 1,
            'augmentation': 1,
            'bénéfice': 2,
            'rentabilité': 2,
            'solide': 2,
            'robust': 2,
            'excellent': 3
        }
    
    def extract_insights(self, text: str) -> Dict[str, Any]:
        """Extraction complète d'insights depuis le texte"""
        
        logger.info("🧠 Analyse NLP du document...")
        
        insights = {
            'sentiment_score': 0,
            'sentiment_label': 'NEUTRE',
            'key_topics': [],
            'risk_signals': [],
            'opportunities': [],
            'named_entities': [],
            'summary': '',
            'important_clauses': []
        }
        
        try:
            # 1. Analyse de sentiment
            insights['sentiment_score'], insights['sentiment_label'] = \
                self._analyze_sentiment(text)
            
            # 2. Extraction des entités nommées
            insights['named_entities'] = self._extract_entities(text)
            
            # 3. Détection des signaux de risque
            insights['risk_signals'] = self._detect_risk_signals(text)
            
            # 4. Identification des opportunités
            insights['opportunities'] = self._identify_opportunities(text)
            
            # 5. Topics principaux
            insights['key_topics'] = self._extract_key_topics(text)
            
            # 6. Clauses importantes
            insights['important_clauses'] = self._extract_important_clauses(text)
            
            # 7. Résumé automatique
            insights['summary'] = self._generate_summary(text)
            
            logger.info(f"✅ Sentiment: {insights['sentiment_label']}")
            logger.info(f"⚠️ {len(insights['risk_signals'])} signaux de risque détectés")
            
        except Exception as e:
            logger.error(f"❌ Erreur NLP: {e}")
        
        return insights
    
    def _analyze_sentiment(self, text: str) -> tuple:
        """Analyse de sentiment avec scoring personnalisé"""
        
        # Approche hybride: TextBlob + dictionnaire personnalisé
        try:
            # TextBlob sentiment
            blob = TextBlob(text[:10000])  # Limiter pour performance
            polarity = blob.sentiment.polarity
        except:
            polarity = 0
        
        # Score personnalisé basé sur mots-clés financiers
        text_lower = text.lower()
        
        risk_score = sum(
            count * weight 
            for keyword, weight in self.risk_keywords.items()
            for count in [text_lower.count(keyword)]
        )
        
        positive_score = sum(
            count * weight 
            for keyword, weight in self.positive_keywords.items()
            for count in [text_lower.count(keyword)]
        )
        
        # Calcul score final (-100 à +100)
        final_score = (positive_score - risk_score) * 2 + (polarity * 50)
        final_score = max(-100, min(100, final_score))
        
        # Label
        if final_score >= 20:
            label = 'POSITIF'
        elif final_score <= -20:
            label = 'NÉGATIF'
        else:
            label = 'NEUTRE'
        
        return round(final_score, 2), label
    
    def _extract_entities(self, text: str) -> List[Dict]:
        """Extraction des entités nommées (banques, personnes, lieux)"""
        
        entities = []
        
        if self.nlp:
            doc = self.nlp(text[:50000])
            
            entity_counts = Counter()
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PERSON', 'LOC', 'GPE', 'MONEY']:
                    entity_counts[ent.text] += 1
            
            # Top 20 entités
            for entity, count in entity_counts.most_common(20):
                entities.append({
                    'text': entity,
                    'count': count,
                    'type': 'ORGANIZATION'  # Simplification
                })
        else:
            # Fallback: extraction basique
            bank_pattern = r'\b([A-Z][a-z]+\s+Bank|[A-Z][a-z]+\s+Banque)\b'
            banks = re.findall(bank_pattern, text)
            for bank in set(banks):
                entities.append({
                    'text': bank,
                    'count': banks.count(bank),
                    'type': 'ORGANIZATION'
                })
        
        return entities
    
    def _detect_risk_signals(self, text: str) -> List[Dict]:
        """Détection automatique des signaux de risque"""
        
        signals = []
        text_lower = text.lower()
        
        # Patterns de risque avancés
        risk_patterns = {
            'provisions_elevees': r'provision[s]?\s+(?:de|pour)\s+(\d+[\d\s]*)\s*(?:kdt|mdt)',
            'creances_douteuses': r'créances?\s+(?:douteuses?|classées?|compromises?)',
            'resultat_negatif': r'résultat\s+(?:net\s+)?négatif|perte\s+(?:nette|de)',
            'liquidite_faible': r'(?:problème|difficulté|insuffisance)\s+(?:de\s+)?liquidité',
            'solvabilite_critique': r'solvabilité\s+(?:faible|critique|insuffisante)',
            'controle_fiscal': r'contrôle\s+(?:fiscal|de\s+la\s+cnss)',
            'litige': r'litige[s]?|contentieux|procédure\s+(?:judiciaire|en\s+cours)',
            'degradation': r'dégradation\s+(?:de|des)\s+(?:la\s+)?(?:situation|performance|qualité)',
            'defaillance': r'défaillance|défaut\s+de\s+paiement',
            'covid_impact': r'(?:impact|conséquence)[s]?\s+(?:de\s+)?(?:la\s+)?(?:crise\s+)?covid'
        }
        
        for risk_type, pattern in risk_patterns.items():
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                context_start = max(0, match.start() - 150)
                context_end = min(len(text), match.end() + 150)
                context = text[context_start:context_end]
                
                signals.append({
                    'type': risk_type.replace('_', ' ').upper(),
                    'severity': self._assess_severity(risk_type),
                    'context': context.strip(),
                    'position': match.start()
                })
        
        # Déduplication et tri par sévérité
        unique_signals = {s['context'][:100]: s for s in signals}.values()
        return sorted(
            unique_signals, 
            key=lambda x: {'CRITIQUE': 0, 'ÉLEVÉE': 1, 'MOYENNE': 2}.get(x['severity'], 3)
        )[:10]
    
    def _assess_severity(self, risk_type: str) -> str:
        """Évaluation de la sévérité d'un risque"""
        
        critical = ['resultat_negatif', 'defaillance', 'solvabilite_critique']
        high = ['liquidite_faible', 'provisions_elevees', 'creances_douteuses']
        
        if risk_type in critical:
            return 'CRITIQUE'
        elif risk_type in high:
            return 'ÉLEVÉE'
        else:
            return 'MOYENNE'
    
    def _identify_opportunities(self, text: str) -> List[Dict]:
        """Identification des opportunités et points positifs"""
        
        opportunities = []
        text_lower = text.lower()
        
        opportunity_patterns = {
            'croissance_activite': r'(?:croissance|augmentation)\s+(?:de|des)\s+(?:l[\'"]?\s*)?(?:activité|dépôts|crédits)',
            'amelioration_resultats': r'amélioration\s+(?:de|des)\s+(?:résultats|performance)',
            'diversification': r'diversification\s+(?:de|du)\s+(?:portefeuille|activités)',
            'nouveaux_produits': r'nouveau[x]?\s+(?:produit[s]?|service[s]?)',
            'digitalisation': r'(?:transformation\s+)?(?:digitale|numérique)|digital(?:isation)?',
            'expansion': r'expansion|développement\s+(?:du\s+)?réseau|nouvelles?\s+agence[s]?',
            'partenariats': r'partenariat[s]?|convention[s]?|accord[s]?\s+(?:avec|de)',
            'innovation': r'innovation[s]?|innovant[e]?',
            'rentabilite_hausse': r'(?:hausse|progression)\s+(?:de\s+)?(?:la\s+)?rentabilité'
        }
        
        for opp_type, pattern in opportunity_patterns.items():
            matches = re.finditer(pattern, text_lower, re.IGNORECASE)
            for match in matches:
                context_start = max(0, match.start() - 150)
                context_end = min(len(text), match.end() + 150)
                context = text[context_start:context_end]
                
                opportunities.append({
                    'type': opp_type.replace('_', ' ').upper(),
                    'potential': self._assess_potential(opp_type),
                    'context': context.strip()
                })
        
        unique_opps = {o['context'][:100]: o for o in opportunities}.values()
        return sorted(
            unique_opps,
            key=lambda x: {'ÉLEVÉ': 0, 'MOYEN': 1, 'FAIBLE': 2}.get(x['potential'], 3)
        )[:10]
    
    def _assess_potential(self, opp_type: str) -> str:
        """Évaluation du potentiel d'une opportunité"""
        
        high_potential = ['digitalisation', 'innovation', 'diversification']
        
        if opp_type in high_potential:
            return 'ÉLEVÉ'
        else:
            return 'MOYEN'
    
    def _extract_key_topics(self, text: str) -> List[Dict]:
        """Extraction des topics principaux par fréquence"""
        
        # Liste de mots-clés financiers importants
        financial_terms = [
            'crédit', 'dépôt', 'provision', 'résultat', 'bilan',
            'capital', 'liquidité', 'solvabilité', 'risque', 'rentabilité',
            'actif', 'passif', 'investissement', 'financement', 'commission',
            'intérêt', 'marge', 'performance', 'ratio', 'fonds'
        ]
        
        text_lower = text.lower()
        word_counts = Counter()
        
        for term in financial_terms:
            # Compter variations (pluriel, etc.)
            count = len(re.findall(r'\b' + term + r's?\b', text_lower))
            if count > 5:  # Seuil de pertinence
                word_counts[term] = count
        
        topics = [
            {'term': term, 'frequency': count, 'relevance': min(100, count * 2)}
            for term, count in word_counts.most_common(15)
        ]
        
        return topics
    
    def _extract_important_clauses(self, text: str) -> List[Dict]:
        """Extraction des clauses et mentions importantes"""
        
        clauses = []
        
        # Patterns pour clauses importantes
        clause_patterns = {
            'audit': r'(?:rapport|avis)\s+(?:des?\s+)?(?:commissaire[s]?\s+aux\s+comptes?|auditeur[s]?)',
            'convention': r'convention[s]?\s+(?:réglementée[s]?|avec|de)',
            'engagement': r'engagement[s]?\s+(?:hors\s+bilan|de\s+financement)',
            'provision_speciale': r'provision[s]?\s+(?:collective[s]?|additionnelle[s]?)',
            'controle_regulateur': r'(?:circulaire|note)\s+(?:BCT|Banque\s+Centrale)',
            'mesure_covid': r'mesure[s]?\s+(?:de\s+)?(?:soutien|report\s+(?:des?\s+)?échéance[s]?)',
            'stress_test': r'stress\s+test[s]?|scénario[s]?\s+(?:de\s+)?stress',
            'ratio_reglementaire': r'ratio[s]?\s+(?:de\s+)?(?:solvabilité|liquidité|couverture)'
        }
        
        for clause_type, pattern in clause_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                context_start = max(0, match.start() - 200)
                context_end = min(len(text), match.end() + 200)
                context = text[context_start:context_end]
                
                clauses.append({
                    'type': clause_type.replace('_', ' ').upper(),
                    'importance': 'HAUTE',
                    'extract': context.strip()
                })
        
        # Limiter et dédupliquer
        unique_clauses = {c['extract'][:150]: c for c in clauses}.values()
        return list(unique_clauses)[:15]
    
    def _generate_summary(self, text: str) -> str:
        """Génération d'un résumé automatique"""
        
        # Extraire les sections clés
        sections_important = []
        
        # Section résultat
        resultat_match = re.search(
            r'RESULTAT\s+NET.*?(\d+[\d\s]*)\s*KDT',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if resultat_match:
            sections_important.append(f"Résultat net: {resultat_match.group(1)} KDT")
        
        # Section actif
        actif_match = re.search(
            r'TOTAL\s+(?:DE\s+L[\'"]?\s*)?ACTIF.*?(\d+[\d\s]*)\s*KDT',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if actif_match:
            sections_important.append(f"Total actif: {actif_match.group(1)} KDT")
        
        # Recherche d'informations sur la banque
        bank_info = re.search(
            r'(Attijari\s+Bank).*?exercice\s+(\d{4})',
            text[:5000],
            re.IGNORECASE | re.DOTALL
        )
        if bank_info:
            intro = f"{bank_info.group(1)} - Exercice {bank_info.group(2)}. "
        else:
            intro = "États financiers bancaires. "
        
        summary = intro + " ".join(sections_important[:5])
        
        return summary[:500] + "..." if len(summary) > 500 else summary
    
    def extract_regulatory_compliance(self, text: str) -> Dict[str, Any]:
        """Vérification de la conformité réglementaire"""
        
        compliance = {
            'regulations_mentioned': [],
            'compliance_status': 'UNKNOWN',
            'gaps_identified': [],
            'certifications': []
        }
        
        # Circulaires BCT
        bct_circulars = re.findall(
            r'circulaire[s]?\s+(?:BCT\s+)?n?°?\s*(\d{2,4}[-/]\d{2,4})',
            text,
            re.IGNORECASE
        )
        compliance['regulations_mentioned'].extend([
            f"Circulaire BCT {c}" for c in set(bct_circulars)
        ])
        
        # Normes comptables
        nct_norms = re.findall(
            r'NCT\s+(\d+)',
            text,
            re.IGNORECASE
        )
        compliance['regulations_mentioned'].extend([
            f"NCT {n}" for n in set(nct_norms)
        ])
        
        # Détection de gaps
        gap_patterns = [
            r'non[- ]conformité',
            r'écart\s+(?:par\s+rapport|à|avec)',
            r'dérogation',
            r'exception'
        ]
        
        for pattern in gap_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                context_match = re.search(
                    f'.{{0,100}}{pattern}.{{0,100}}',
                    text,
                    re.IGNORECASE | re.DOTALL
                )
                if context_match:
                    compliance['gaps_identified'].append(
                        context_match.group(0).strip()
                    )
        
        # Statut global
        if compliance['gaps_identified']:
            compliance['compliance_status'] = 'PARTIEL'
        elif compliance['regulations_mentioned']:
            compliance['compliance_status'] = 'CONFORME'
        
        return compliance