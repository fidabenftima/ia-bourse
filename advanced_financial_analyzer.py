"""
Système d'analyse financière avancé avec ML et outils de visualisation
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any, Tuple
from utils.logger import get_logger
import warnings
warnings.filterwarnings('ignore')

logger = get_logger(__name__)

class AdvancedFinancialAnalyzer:
    """Analyseur financier avancé avec ML et détection d'anomalies"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.anomaly_detector = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        self.risk_classifier = None
        self.pca = PCA(n_components=3)
        
    def comprehensive_analysis(self, financial_data: Dict) -> Dict[str, Any]:
        """Analyse complète multi-dimensionnelle"""
        
        logger.info("🧠 Analyse financière avancée en cours...")
        
        results = {
            'health_score': 0,
            'risk_level': 'UNKNOWN',
            'anomalies': [],
            'predictions': {},
            'comparative_analysis': {},
            'visualizations': {},
            'recommendations': []
        }
        
        try:
            # 1. Score de santé financière (0-100)
            results['health_score'] = self._calculate_health_score(financial_data)
            
            # 2. Détection d'anomalies
            results['anomalies'] = self._detect_anomalies(financial_data)
            
            # 3. Classification du risque
            results['risk_level'] = self._classify_risk(financial_data)
            
            # 4. Prédictions tendances
            results['predictions'] = self._predict_trends(financial_data)
            
            # 5. Analyse comparative sectorielle
            results['comparative_analysis'] = self._comparative_analysis(financial_data)
            
            # 6. Analyse de ratios avancée
            results['advanced_ratios'] = self._calculate_advanced_ratios(financial_data)
            
            # 7. Stress testing
            results['stress_tests'] = self._perform_stress_tests(financial_data)
            
            # 8. Recommandations IA
            results['recommendations'] = self._generate_recommendations(financial_data, results)
            
            logger.info(f"✅ Score de santé: {results['health_score']:.1f}/100")
            logger.info(f"⚠️ Niveau de risque: {results['risk_level']}")
            
        except Exception as e:
            logger.error(f"❌ Erreur analyse: {e}")
        
        return results
    
    def _calculate_health_score(self, data: Dict) -> float:
        """Calcule un score de santé financière composite"""
        
        scores = []
        weights = []
        
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # Score liquidité (30%)
        if bilan.get('total_actif'):
            actif_circulant = sum(
                p.get('montant_n', 0) 
                for p in bilan.get('actif', [])[:3]
            )
            passif_court = sum(
                p.get('montant_n', 0) 
                for p in bilan.get('passif', [])[:2]
            )
            if passif_court > 0:
                liquidity_ratio = actif_circulant / passif_court
                scores.append(min(liquidity_ratio * 50, 100))
                weights.append(0.30)
        
        # Score rentabilité (40%)
        if resultat.get('resultat_net', 0) != 0 and bilan.get('total_actif'):
            roa = (resultat['resultat_net'] / bilan['total_actif']) * 100
            scores.append(min(abs(roa) * 10, 100) if roa > 0 else 0)
            weights.append(0.40)
        
        # Score solvabilité (30%)
        cp_total = sum(bilan.get('capitaux_propres', {}).values())
        if cp_total > 0 and bilan.get('total_actif'):
            solvency = (cp_total / bilan['total_actif']) * 100
            scores.append(min(solvency * 8, 100))
            weights.append(0.30)
        
        # Calcul pondéré
        if scores:
            total_weight = sum(weights)
            weighted_score = sum(s * w for s, w in zip(scores, weights)) / total_weight
            return round(weighted_score, 2)
        
        return 0.0
    
    def _detect_anomalies(self, data: Dict) -> List[Dict]:
        """Détecte les anomalies dans les données financières"""
        
        anomalies = []
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # Anomalie 1: Bilan déséquilibré
        actif = bilan.get('total_actif', 0)
        passif = bilan.get('total_passif', 0)
        if actif and passif:
            desequilibre = abs(actif - passif) / actif * 100
            if desequilibre > 1:
                anomalies.append({
                    'type': 'BILAN_IMBALANCE',
                    'severity': 'HIGH' if desequilibre > 5 else 'MEDIUM',
                    'description': f"Déséquilibre bilan: {desequilibre:.2f}%",
                    'impact': desequilibre
                })
        
        # Anomalie 2: Résultat négatif
        rn = resultat.get('resultat_net', 0)
        if rn < 0:
            anomalies.append({
                'type': 'NEGATIVE_PROFIT',
                'severity': 'HIGH',
                'description': f"Résultat net négatif: {rn:,.0f} KDT",
                'impact': abs(rn)
            })
        
        # Anomalie 3: Variations extrêmes
        for poste in bilan.get('actif', []):
            var_pct = poste.get('variation_pourcentage', 0)
            if abs(var_pct) > 50:
                anomalies.append({
                    'type': 'EXTREME_VARIATION',
                    'severity': 'MEDIUM',
                    'description': f"{poste['libelle']}: variation {var_pct:+.1f}%",
                    'impact': abs(var_pct)
                })
        
        # Anomalie 4: Ratios critiques
        if bilan.get('total_actif'):
            cp_total = sum(bilan.get('capitaux_propres', {}).values())
            solvency = (cp_total / bilan['total_actif']) * 100
            if solvency < 8:
                anomalies.append({
                    'type': 'LOW_SOLVENCY',
                    'severity': 'CRITICAL',
                    'description': f"Solvabilité faible: {solvency:.2f}%",
                    'impact': 8 - solvency
                })
        
        return sorted(anomalies, key=lambda x: x['impact'], reverse=True)
    
    def _classify_risk(self, data: Dict) -> str:
        """Classification du niveau de risque"""
        
        risk_score = 0
        
        # Critères de risque
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # 1. Résultat négatif (+30 points)
        if resultat.get('resultat_net', 0) < 0:
            risk_score += 30
        
        # 2. Solvabilité faible (+25 points)
        cp_total = sum(bilan.get('capitaux_propres', {}).values())
        if bilan.get('total_actif'):
            solvency = (cp_total / bilan['total_actif']) * 100
            if solvency < 8:
                risk_score += 25
            elif solvency < 12:
                risk_score += 15
        
        # 3. Liquidité insuffisante (+20 points)
        actif_circulant = sum(
            p.get('montant_n', 0) 
            for p in bilan.get('actif', [])[:3]
        )
        passif_court = sum(
            p.get('montant_n', 0) 
            for p in bilan.get('passif', [])[:2]
        )
        if passif_court > 0:
            liquidity = actif_circulant / passif_court
            if liquidity < 1:
                risk_score += 20
            elif liquidity < 1.2:
                risk_score += 10
        
        # 4. Rentabilité faible (+15 points)
        if bilan.get('total_actif'):
            roa = (resultat.get('resultat_net', 0) / bilan['total_actif']) * 100
            if roa < 0.5:
                risk_score += 15
        
        # 5. Endettement élevé (+10 points)
        total_dettes = sum(p.get('montant_n', 0) for p in bilan.get('passif', []))
        if cp_total > 0:
            debt_ratio = total_dettes / cp_total
            if debt_ratio > 3:
                risk_score += 10
        
        # Classification
        if risk_score >= 60:
            return "CRITIQUE"
        elif risk_score >= 40:
            return "ÉLEVÉ"
        elif risk_score >= 20:
            return "MODÉRÉ"
        else:
            return "FAIBLE"
    
    def _predict_trends(self, data: Dict) -> Dict:
        """Prédictions de tendances financières"""
        
        predictions = {}
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # Prédiction croissance actif
        actifs = bilan.get('actif', [])
        if actifs:
            variations = [
                p.get('variation_pourcentage', 0) 
                for p in actifs 
                if p.get('variation_pourcentage')
            ]
            if variations:
                avg_growth = np.mean(variations)
                predictions['actif_growth_next_year'] = {
                    'valeur': avg_growth,
                    'tendance': 'POSITIVE' if avg_growth > 0 else 'NEGATIVE',
                    'confiance': 0.65
                }
        
        # Prédiction résultat
        rn_current = resultat.get('resultat_net', 0)
        pnb = resultat.get('produit_net_bancaire', 0)
        if pnb > 0:
            marge_nette = (rn_current / pnb) * 100
            predictions['marge_nette'] = {
                'actuelle': marge_nette,
                'prevision_n1': marge_nette * 0.95,  # Hypothèse conservatrice
                'tendance': 'STABLE'
            }
        
        return predictions
    
    def _comparative_analysis(self, data: Dict) -> Dict:
        """Analyse comparative avec benchmarks sectoriels"""
        
        # Benchmarks secteur bancaire tunisien (moyennes 2020)
        benchmarks = {
            'roe': 8.5,
            'roa': 0.8,
            'solvency': 12.0,
            'liquidity': 1.5,
            'cost_income_ratio': 55.0
        }
        
        analysis = {}
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # ROE
        cp_total = sum(bilan.get('capitaux_propres', {}).values())
        if cp_total > 0:
            roe = (resultat.get('resultat_net', 0) / cp_total) * 100
            analysis['roe'] = {
                'valeur': roe,
                'benchmark': benchmarks['roe'],
                'performance': 'SUPERIEUR' if roe > benchmarks['roe'] else 'INFERIEUR',
                'ecart': roe - benchmarks['roe']
            }
        
        # ROA
        if bilan.get('total_actif'):
            roa = (resultat.get('resultat_net', 0) / bilan['total_actif']) * 100
            analysis['roa'] = {
                'valeur': roa,
                'benchmark': benchmarks['roa'],
                'performance': 'SUPERIEUR' if roa > benchmarks['roa'] else 'INFERIEUR',
                'ecart': roa - benchmarks['roa']
            }
        
        # Solvabilité
        if bilan.get('total_actif') and cp_total:
            solvency = (cp_total / bilan['total_actif']) * 100
            analysis['solvency'] = {
                'valeur': solvency,
                'benchmark': benchmarks['solvency'],
                'performance': 'SUPERIEUR' if solvency > benchmarks['solvency'] else 'INFERIEUR',
                'ecart': solvency - benchmarks['solvency']
            }
        
        return analysis
    
    def _calculate_advanced_ratios(self, data: Dict) -> Dict:
        """Calcul de ratios financiers avancés"""
        
        ratios = {}
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # Ratio de transformation
        credits = sum(
            p.get('montant_n', 0) 
            for p in bilan.get('actif', []) 
            if 'créance' in p.get('libelle', '').lower()
        )
        depots = sum(
            p.get('montant_n', 0) 
            for p in bilan.get('passif', []) 
            if 'dépôt' in p.get('libelle', '').lower()
        )
        if depots > 0:
            ratios['ratio_transformation'] = (credits / depots) * 100
        
        # Coefficient d'exploitation
        charges = sum(p.get('montant_n', 0) for p in resultat.get('charges_exploitation', []))
        produits = sum(p.get('montant_n', 0) for p in resultat.get('produits_exploitation', []))
        if produits > 0:
            ratios['coefficient_exploitation'] = (charges / produits) * 100
        
        # Taux de marge nette
        if resultat.get('produit_net_bancaire', 0) > 0:
            ratios['taux_marge_nette'] = (
                resultat.get('resultat_net', 0) / 
                resultat['produit_net_bancaire']
            ) * 100
        
        return ratios
    
    def _perform_stress_tests(self, data: Dict) -> Dict:
        """Simulations de scénarios de stress"""
        
        stress_scenarios = {}
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        base_rn = resultat.get('resultat_net', 0)
        base_cp = sum(bilan.get('capitaux_propres', {}).values())
        
        # Scénario 1: Choc de taux (+200 bps)
        marge_interet = resultat.get('produit_net_bancaire', 0) * 0.6  # Estimation
        impact_taux = marge_interet * -0.15  # Impact négatif 15%
        stress_scenarios['choc_taux'] = {
            'impact_resultat': impact_taux,
            'nouveau_rn': base_rn + impact_taux,
            'variation_roe': (impact_taux / base_cp * 100) if base_cp else 0
        }
        
        # Scénario 2: Augmentation NPL (+50%)
        provisions_actuelles = 30000  # Estimation
        nouvelles_provisions = provisions_actuelles * 0.5
        stress_scenarios['choc_credit'] = {
            'impact_resultat': -nouvelles_provisions,
            'nouveau_rn': base_rn - nouvelles_provisions,
            'ratio_couverture_requis': 1.5
        }
        
        # Scénario 3: Retrait massif dépôts (-20%)
        depots = sum(
            p.get('montant_n', 0) 
            for p in bilan.get('passif', []) 
            if 'dépôt' in p.get('libelle', '').lower()
        )
        stress_scenarios['choc_liquidite'] = {
            'montant_retrait': depots * 0.2,
            'liquidite_requise': depots * 0.2,
            'besoin_refinancement': max(0, depots * 0.2 - bilan.get('total_actif', 0) * 0.1)
        }
        
        return stress_scenarios
    
    def _generate_recommendations(self, data: Dict, analysis: Dict) -> List[Dict]:
        """Génère des recommandations stratégiques basées sur l'IA"""
        
        recommendations = []
        
        # Recommandations basées sur le score de santé
        health_score = analysis.get('health_score', 0)
        if health_score < 50:
            recommendations.append({
                'priorite': 'HAUTE',
                'categorie': 'GOUVERNANCE',
                'titre': 'Amélioration urgente de la santé financière',
                'description': 'Score de santé critique. Plan de redressement nécessaire.',
                'actions': [
                    'Audit complet des actifs et passifs',
                    'Réduction des coûts opérationnels de 15-20%',
                    'Recapitalisation ou augmentation de capital'
                ]
            })
        
        # Recommandations sur anomalies
        anomalies = analysis.get('anomalies', [])
        critical_anomalies = [a for a in anomalies if a['severity'] == 'CRITICAL']
        if critical_anomalies:
            recommendations.append({
                'priorite': 'CRITIQUE',
                'categorie': 'RISQUE',
                'titre': 'Correction des anomalies critiques détectées',
                'description': f"{len(critical_anomalies)} anomalies critiques identifiées",
                'actions': [
                    f"Traiter: {a['description']}" 
                    for a in critical_anomalies[:3]
                ]
            })
        
        # Recommandations sur le risque
        risk_level = analysis.get('risk_level', 'UNKNOWN')
        if risk_level in ['ÉLEVÉ', 'CRITIQUE']:
            recommendations.append({
                'priorite': 'HAUTE',
                'categorie': 'GESTION_RISQUE',
                'titre': f'Atténuation du risque {risk_level}',
                'description': 'Exposition au risque trop élevée',
                'actions': [
                    'Renforcement des provisions',
                    'Diversification du portefeuille de crédits',
                    'Amélioration du recouvrement'
                ]
            })
        
        # Recommandations sur rentabilité
        comparative = analysis.get('comparative_analysis', {})
        if comparative.get('roa', {}).get('performance') == 'INFERIEUR':
            recommendations.append({
                'priorite': 'MOYENNE',
                'categorie': 'PERFORMANCE',
                'titre': 'Amélioration de la rentabilité',
                'description': 'ROA inférieur aux benchmarks sectoriels',
                'actions': [
                    'Optimisation du pricing des crédits',
                    'Développement des commissions',
                    'Réduction du cost-to-income ratio'
                ]
            })
        
        return sorted(recommendations, 
                     key=lambda x: {'CRITIQUE': 0, 'HAUTE': 1, 'MOYENNE': 2}.get(x['priorite'], 3))
    
    def generate_dashboards(self, data: Dict, analysis: Dict) -> Dict[str, go.Figure]:
        """Génère des dashboards interactifs Plotly"""
        
        dashboards = {}
        
        # Dashboard 1: Vue d'ensemble
        dashboards['overview'] = self._create_overview_dashboard(data, analysis)
        
        # Dashboard 2: Analyse des ratios
        dashboards['ratios'] = self._create_ratios_dashboard(data, analysis)
        
        # Dashboard 3: Évolution temporelle
        dashboards['trends'] = self._create_trends_dashboard(data)
        
        # Dashboard 4: Stress tests
        dashboards['stress'] = self._create_stress_dashboard(analysis)
        
        return dashboards
    
    def _create_overview_dashboard(self, data: Dict, analysis: Dict) -> go.Figure:
        """Dashboard de vue d'ensemble"""
        
        from plotly.subplots import make_subplots
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Score de Santé', 'Niveau de Risque', 
                          'Structure Bilan', 'Rentabilité'),
            specs=[[{'type': 'indicator'}, {'type': 'indicator'}],
                   [{'type': 'pie'}, {'type': 'bar'}]]
        )
        
        # Score de santé (gauge)
        health_score = analysis.get('health_score', 0)
        fig.add_trace(
            go.Indicator(
                mode="gauge+number+delta",
                value=health_score,
                title={'text': "Santé Financière"},
                delta={'reference': 70},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 40], 'color': "red"},
                        {'range': [40, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "green"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 50
                    }
                }
            ),
            row=1, col=1
        )
        
        # Niveau de risque
        risk_map = {'FAIBLE': 25, 'MODÉRÉ': 50, 'ÉLEVÉ': 75, 'CRITIQUE': 95}
        risk_level = analysis.get('risk_level', 'MODÉRÉ')
        fig.add_trace(
            go.Indicator(
                mode="gauge+number",
                value=risk_map.get(risk_level, 50),
                title={'text': f"Risque: {risk_level}"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "red"},
                    'steps': [
                        {'range': [0, 30], 'color': "green"},
                        {'range': [30, 60], 'color': "yellow"},
                        {'range': [60, 100], 'color': "red"}
                    ]
                }
            ),
            row=1, col=2
        )
        
        fig.update_layout(height=800, showlegend=False)
        return fig
    
    def _create_ratios_dashboard(self, data: Dict, analysis: Dict) -> go.Figure:
        """Dashboard des ratios comparatifs"""
        
        comparative = analysis.get('comparative_analysis', {})
        
        ratios_names = []
        bank_values = []
        benchmark_values = []
        
        for ratio_name, ratio_data in comparative.items():
            ratios_names.append(ratio_name.upper())
            bank_values.append(ratio_data.get('valeur', 0))
            benchmark_values.append(ratio_data.get('benchmark', 0))
        
        fig = go.Figure(data=[
            go.Bar(name='Banque', x=ratios_names, y=bank_values),
            go.Bar(name='Benchmark Secteur', x=ratios_names, y=benchmark_values)
        ])
        
        fig.update_layout(
            title='Comparaison avec les Benchmarks Sectoriels',
            barmode='group',
            height=500
        )
        
        return fig
    
    def _create_trends_dashboard(self, data: Dict) -> go.Figure:
        """Dashboard d'évolution"""
        
        bilan = data.get('bilan', {})
        actifs = bilan.get('actif', [])
        
        # Créer données d'évolution
        labels = [p['libelle'][:30] for p in actifs[:5]]
        montant_n = [p['montant_n'] for p in actifs[:5]]
        montant_n_1 = [p.get('montant_n_1', 0) for p in actifs[:5]]
        
        fig = go.Figure(data=[
            go.Bar(name='N', x=labels, y=montant_n),
            go.Bar(name='N-1', x=labels, y=montant_n_1)
        ])
        
        fig.update_layout(
            title='Évolution des Principaux Postes d\'Actif',
            barmode='group',
            height=500,
            xaxis_tickangle=-45
        )
        
        return fig
    
    def _create_stress_dashboard(self, analysis: Dict) -> go.Figure:
        """Dashboard des stress tests"""
        
        stress_tests = analysis.get('stress_tests', {})
        
        scenarios = list(stress_tests.keys())
        impacts = [
            abs(stress_tests[s].get('impact_resultat', 0)) 
            for s in scenarios
        ]
        
        fig = go.Figure(data=[
            go.Bar(
                x=scenarios,
                y=impacts,
                marker_color=['red', 'orange', 'darkred']
            )
        ])
        
        fig.update_layout(
            title='Impact des Scénarios de Stress',
            yaxis_title='Impact (KDT)',
            height=500
        )
        
        return fig