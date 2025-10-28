"""
Générateur de rapports PDF/HTML professionnels
"""

from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from datetime import datetime
import io
from typing import Dict, Any
from utils.logger import get_logger

logger = get_logger(__name__)

class ProfessionalReportGenerator:
    """Générateur de rapports d'analyse financière professionnels"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Configuration des styles personnalisés"""
        
        # Titre principal
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a5490'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Sous-titre
        self.styles.add(ParagraphStyle(
            name='SubTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c5aa0'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Section
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=10,
            spaceBefore=15,
            fontName='Helvetica-Bold',
            borderWidth=1,
            borderColor=colors.HexColor('#3498db'),
            borderPadding=5,
            backColor=colors.HexColor('#ecf0f1')
        ))
        
        # Alert box
        self.styles.add(ParagraphStyle(
            name='AlertBox',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#c0392b'),
            backColor=colors.HexColor('#fadbd8'),
            borderWidth=1,
            borderColor=colors.HexColor('#e74c3c'),
            borderPadding=8,
            spaceAfter=10
        ))
        
        # Success box
        self.styles.add(ParagraphStyle(
            name='SuccessBox',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#27ae60'),
            backColor=colors.HexColor('#d5f4e6'),
            borderWidth=1,
            borderColor=colors.HexColor('#2ecc71'),
            borderPadding=8,
            spaceAfter=10
        ))
    
    def generate_complete_report(
        self, 
        financial_data: Dict,
        analysis_results: Dict,
        nlp_insights: Dict,
        output_path: str
    ) -> str:
        """Génère un rapport PDF complet"""
        
        logger.info("📄 Génération du rapport PDF...")
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        story = []
        
        # Page de garde
        story.extend(self._create_cover_page(financial_data))
        story.append(PageBreak())
        
        # Résumé exécutif
        story.extend(self._create_executive_summary(financial_data, analysis_results))
        story.append(PageBreak())
        
        # Score de santé
        story.extend(self._create_health_score_section(analysis_results))
        story.append(Spacer(1, 1*cm))
        
        # Analyse des anomalies
        story.extend(self._create_anomalies_section(analysis_results))
        story.append(Spacer(1, 1*cm))
        
        # Ratios financiers
        story.extend(self._create_ratios_section(analysis_results))
        story.append(PageBreak())
        
        # Analyse comparative
        story.extend(self._create_comparative_section(analysis_results))
        story.append(Spacer(1, 1*cm))
        
        # Insights NLP
        story.extend(self._create_nlp_insights_section(nlp_insights))
        story.append(PageBreak())
        
        # Recommandations
        story.extend(self._create_recommendations_section(analysis_results))
        story.append(PageBreak())
        
        # Stress tests
        story.extend(self._create_stress_tests_section(analysis_results))
        story.append(Spacer(1, 1*cm))
        
        # Annexes
        story.extend(self._create_annexes(financial_data))
        
        # Génération
        doc.build(story, onFirstPage=self._add_header_footer, 
                  onLaterPages=self._add_header_footer)
        
        logger.info(f"✅ Rapport généré: {output_path}")
        return output_path
    
    def _create_cover_page(self, data: Dict) -> list:
        """Crée la page de garde"""
        
        elements = []
        
        # Titre principal
        title = Paragraph(
            "RAPPORT D'ANALYSE FINANCIÈRE",
            self.styles['CustomTitle']
        )
        elements.append(Spacer(1, 3*cm))
        elements.append(title)
        elements.append(Spacer(1, 2*cm))
        
        # Info banque
        metadata = data.get('metadata', {})
        bank_name = metadata.get('nom_banque', 'N/A')
        exercice = metadata.get('exercice', 'N/A')
        
        subtitle = Paragraph(
            f"<b>{bank_name}</b><br/>Exercice {exercice}",
            self.styles['SubTitle']
        )
        elements.append(subtitle)
        elements.append(Spacer(1, 2*cm))
        
        # Date génération
        date_str = datetime.now().strftime("%d/%m/%Y %H:%M")
        date_para = Paragraph(
            f"<i>Rapport généré le {date_str}</i>",
            self.styles['Normal']
        )
        elements.append(date_para)
        
        return elements
    
    def _create_executive_summary(self, data: Dict, analysis: Dict) -> list:
        """Crée le résumé exécutif"""
        
        elements = []
        
        elements.append(Paragraph("RÉSUMÉ EXÉCUTIF", self.styles['CustomTitle']))
        elements.append(Spacer(1, 0.5*cm))
        
        # Score global
        health_score = analysis.get('health_score', 0)
        risk_level = analysis.get('risk_level', 'UNKNOWN')
        
        color = 'green' if health_score >= 70 else ('orange' if health_score >= 50 else 'red')
        
        summary_data = [
            ['<b>Indicateur</b>', '<b>Valeur</b>', '<b>Statut</b>'],
            ['Score de Santé Financière', f"{health_score:.1f}/100", 
             f'<font color="{color}">{"EXCELLENT" if health_score >= 70 else ("BON" if health_score >= 50 else "CRITIQUE")}</font>'],
            ['Niveau de Risque', risk_level, 
             f'<font color="red">{risk_level}</font>' if risk_level in ['ÉLEVÉ', 'CRITIQUE'] else risk_level],
            ['Total Actif (KDT)', f"{data.get('bilan', {}).get('total_actif', 0):,.0f}", 'Info'],
            ['Résultat Net (KDT)', f"{data.get('resultat', {}).get('resultat_net', 0):,.0f}", 'Info']
        ]
        
        table = Table(summary_data, colWidths=[6*cm, 4*cm, 4*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 1*cm))
        
        # Points clés
        elements.append(Paragraph("Points Clés", self.styles['SectionHeader']))
        
        key_points = [
            f"• Score de santé global: <b>{health_score:.1f}/100</b>",
            f"• Niveau de risque évalué: <b>{risk_level}</b>",
            f"• Anomalies critiques détectées: <b>{len([a for a in analysis.get('anomalies', []) if a.get('severity') == 'CRITICAL'])}</b>",
            f"• Recommandations prioritaires: <b>{len([r for r in analysis.get('recommendations', []) if r.get('priorite') in ['CRITIQUE', 'HAUTE']])}</b>"
        ]
        
        for point in key_points:
            elements.append(Paragraph(point, self.styles['Normal']))
            elements.append(Spacer(1, 0.3*cm))
        
        return elements
    
    def _create_health_score_section(self, analysis: Dict) -> list:
        """Section score de santé"""
        
        elements = []
        
        elements.append(Paragraph("SCORE DE SANTÉ FINANCIÈRE", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        health_score = analysis.get('health_score', 0)
        
        # Jauge visuelle (simulée avec tableau)
        gauge_data = [['CRITIQUE', 'MOYEN', 'BON', 'EXCELLENT']]
        gauge_colors = [colors.red, colors.orange, colors.yellow, colors.green]
        
        # Déterminer position
        if health_score < 40:
            indicator_pos = 0
        elif health_score < 60:
            indicator_pos = 1
        elif health_score < 80:
            indicator_pos = 2
        else:
            indicator_pos = 3
        
        gauge_table = Table(gauge_data, colWidths=[4*cm]*4)
        style_list = [
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 2, colors.black),
            ('BACKGROUND', (indicator_pos, 0), (indicator_pos, 0), colors.HexColor('#2ecc71'))
        ]
        
        for i, color in enumerate(gauge_colors):
            style_list.append(('BACKGROUND', (i, 0), (i, 0), color))
        
        gauge_table.setStyle(TableStyle(style_list))
        
        elements.append(gauge_table)
        elements.append(Spacer(1, 0.5*cm))
        
        # Interprétation
        interpretation = f"Le score de santé financière de <b>{health_score:.1f}/100</b> indique "
        if health_score >= 80:
            interpretation += "une situation financière <b>excellente</b> avec des indicateurs robustes."
        elif health_score >= 60:
            interpretation += "une situation financière <b>satisfaisante</b> mais avec des axes d'amélioration."
        elif health_score >= 40:
            interpretation += "une situation financière <b>préoccupante</b> nécessitant une attention particulière."
        else:
            interpretation += "une situation financière <b>critique</b> requérant des mesures correctives immédiates."
        
        elements.append(Paragraph(interpretation, self.styles['Normal']))
        
        return elements
    
    def _create_anomalies_section(self, analysis: Dict) -> list:
        """Section anomalies détectées"""
        
        elements = []
        
        elements.append(Paragraph("ANOMALIES DÉTECTÉES", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        anomalies = analysis.get('anomalies', [])
        
        if not anomalies:
            elements.append(Paragraph(
                "✓ Aucune anomalie significative détectée",
                self.styles['SuccessBox']
            ))
        else:
            # Tableau des anomalies
            anomaly_data = [['Sévérité', 'Type', 'Description']]
            
            for anomaly in anomalies[:10]:  # Top 10
                severity = anomaly.get('severity', 'UNKNOWN')
                anom_type = anomaly.get('type', 'N/A')
                description = anomaly.get('description', 'N/A')
                
                severity_color = {
                    'CRITICAL': 'red',
                    'HIGH': 'orange',
                    'MEDIUM': 'yellow'
                }.get(severity, 'black')
                
                anomaly_data.append([
                    f'<font color="{severity_color}"><b>{severity}</b></font>',
                    anom_type,
                    description[:80] + '...' if len(description) > 80 else description
                ])
            
            table = Table(anomaly_data, colWidths=[3*cm, 4*cm, 9*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fadbd8')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            
            elements.append(table)
        
        return elements
    
    def _create_ratios_section(self, analysis: Dict) -> list:
        """Section ratios financiers"""
        
        elements = []
        
        elements.append(Paragraph("RATIOS FINANCIERS CLÉS", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        advanced_ratios = analysis.get('advanced_ratios', {})
        comparative = analysis.get('comparative_analysis', {})
        
        # Tableau des ratios
        ratio_data = [['Ratio', 'Valeur', 'Benchmark', 'Performance']]
        
        # ROE
        if 'roe' in comparative:
            roe = comparative['roe']
            performance = '✓' if roe.get('performance') == 'SUPERIEUR' else '✗'
            ratio_data.append([
                'ROE (Return on Equity)',
                f"{roe.get('valeur', 0):.2f}%",
                f"{roe.get('benchmark', 0):.2f}%",
                performance
            ])
        
        # ROA
        if 'roa' in comparative:
            roa = comparative['roa']
            performance = '✓' if roa.get('performance') == 'SUPERIEUR' else '✗'
            ratio_data.append([
                'ROA (Return on Assets)',
                f"{roa.get('valeur', 0):.2f}%",
                f"{roa.get('benchmark', 0):.2f}%",
                performance
            ])
        
        # Solvabilité
        if 'solvency' in comparative:
            solv = comparative['solvency']
            performance = '✓' if solv.get('performance') == 'SUPERIEUR' else '✗'
            ratio_data.append([
                'Ratio de Solvabilité',
                f"{solv.get('valeur', 0):.2f}%",
                f"{solv.get('benchmark', 0):.2f}%",
                performance
            ])
        
        # Ratios avancés
        if 'ratio_transformation' in advanced_ratios:
            ratio_data.append([
                'Ratio de Transformation',
                f"{advanced_ratios['ratio_transformation']:.2f}%",
                'N/A',
                'Info'
            ])
        
        if 'coefficient_exploitation' in advanced_ratios:
            ratio_data.append([
                'Coefficient d\'Exploitation',
                f"{advanced_ratios['coefficient_exploitation']:.2f}%",
                '< 55%',
                '✓' if advanced_ratios['coefficient_exploitation'] < 55 else '✗'
            ])
        
        table = Table(ratio_data, colWidths=[6*cm, 3*cm, 3*cm, 2*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        
        return elements
    
    def _create_comparative_section(self, analysis: Dict) -> list:
        """Section analyse comparative"""
        
        elements = []
        
        elements.append(Paragraph("ANALYSE COMPARATIVE SECTORIELLE", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        comparative = analysis.get('comparative_analysis', {})
        
        text = "Comparaison avec les moyennes du secteur bancaire tunisien :"
        elements.append(Paragraph(text, self.styles['Normal']))
        elements.append(Spacer(1, 0.3*cm))
        
        for ratio_name, ratio_data in comparative.items():
            valeur = ratio_data.get('valeur', 0)
            benchmark = ratio_data.get('benchmark', 0)
            ecart = ratio_data.get('ecart', 0)
            performance = ratio_data.get('performance', 'N/A')
            
            color = 'green' if performance == 'SUPERIEUR' else 'red'
            symbol = '↑' if ecart > 0 else '↓'
            
            point_text = f"<b>{ratio_name.upper()}</b>: {valeur:.2f}% vs {benchmark:.2f}% "
            point_text += f'<font color="{color}">({symbol} {abs(ecart):.2f}pp - {performance})</font>'
            
            elements.append(Paragraph(f"• {point_text}", self.styles['Normal']))
            elements.append(Spacer(1, 0.2*cm))
        
        return elements
    
    def _create_nlp_insights_section(self, nlp_insights: Dict) -> list:
        """Section insights NLP"""
        
        elements = []
        
        elements.append(Paragraph("INSIGHTS TEXTUELS (NLP)", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        # Sentiment
        sentiment_score = nlp_insights.get('sentiment_score', 0)
        sentiment_label = nlp_insights.get('sentiment_label', 'NEUTRE')
        
        sentiment_color = {
            'POSITIF': 'green',
            'NEUTRE': 'orange',
            'NÉGATIF': 'red'
        }.get(sentiment_label, 'black')
        
        sentiment_text = f"Sentiment global du document: <font color='{sentiment_color}'><b>{sentiment_label}</b></font> (score: {sentiment_score:.1f})"
        elements.append(Paragraph(sentiment_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.5*cm))
        
        # Signaux de risque
        risk_signals = nlp_insights.get('risk_signals', [])
        if risk_signals:
            elements.append(Paragraph("<b>⚠️ Signaux de Risque Détectés:</b>", self.styles['Normal']))
            elements.append(Spacer(1, 0.3*cm))
            
            for i, signal in enumerate(risk_signals[:5], 1):
                signal_text = f"{i}. <b>[{signal.get('severity', 'N/A')}]</b> {signal.get('type', 'N/A')}"
                elements.append(Paragraph(signal_text, self.styles['AlertBox']))
                elements.append(Spacer(1, 0.2*cm))
        
        # Opportunités
        opportunities = nlp_insights.get('opportunities', [])
        if opportunities:
            elements.append(Spacer(1, 0.5*cm))
            elements.append(Paragraph("<b>✓ Opportunités Identifiées:</b>", self.styles['Normal']))
            elements.append(Spacer(1, 0.3*cm))
            
            for i, opp in enumerate(opportunities[:5], 1):
                opp_text = f"{i}. <b>[{opp.get('potential', 'N/A')}]</b> {opp.get('type', 'N/A')}"
                elements.append(Paragraph(opp_text, self.styles['SuccessBox']))
                elements.append(Spacer(1, 0.2*cm))
        
        return elements
    
    def _create_recommendations_section(self, analysis: Dict) -> list:
        """Section recommandations"""
        
        elements = []
        
        elements.append(Paragraph("RECOMMANDATIONS STRATÉGIQUES", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        recommendations = analysis.get('recommendations', [])
        
        if not recommendations:
            elements.append(Paragraph("Aucune recommandation spécifique.", self.styles['Normal']))
        else:
            for i, rec in enumerate(recommendations, 1):
                priorite = rec.get('priorite', 'MOYENNE')
                titre = rec.get('titre', 'N/A')
                description = rec.get('description', 'N/A')
                actions = rec.get('actions', [])
                
                priority_color = {
                    'CRITIQUE': 'red',
                    'HAUTE': 'orange',
                    'MOYENNE': 'blue'
                }.get(priorite, 'black')
                
                # En-tête recommandation
                rec_header = f"<font color='{priority_color}'><b>[{priorite}]</b></font> <b>{titre}</b>"
                elements.append(Paragraph(rec_header, self.styles['Normal']))
                elements.append(Spacer(1, 0.2*cm))
                
                # Description
                elements.append(Paragraph(f"<i>{description}</i>", self.styles['Normal']))
                elements.append(Spacer(1, 0.2*cm))
                
                # Actions
                if actions:
                    elements.append(Paragraph("<b>Actions recommandées:</b>", self.styles['Normal']))
                    for action in actions[:3]:
                        elements.append(Paragraph(f"  → {action}", self.styles['Normal']))
                        elements.append(Spacer(1, 0.1*cm))
                
                elements.append(Spacer(1, 0.5*cm))
        
        return elements
    
    def _create_stress_tests_section(self, analysis: Dict) -> list:
        """Section stress tests"""
        
        elements = []
        
        elements.append(Paragraph("STRESS TESTS & SCÉNARIOS", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        stress_tests = analysis.get('stress_tests', {})
        
        if not stress_tests:
            elements.append(Paragraph("Aucun stress test disponible.", self.styles['Normal']))
        else:
            stress_data = [['Scénario', 'Impact Résultat (KDT)', 'Impact %']]
            
            for scenario_name, scenario_data in stress_tests.items():
                impact = scenario_data.get('impact_resultat', 0)
                impact_pct = scenario_data.get('variation_roe', 0)
                
                stress_data.append([
                    scenario_name.replace('_', ' ').title(),
                    f"{impact:,.0f}",
                    f"{impact_pct:.2f}%"
                ])
            
            table = Table(stress_data, colWidths=[6*cm, 5*cm, 4*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e67e22')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#fdebd0')),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 0.5*cm))
            
            # Note explicative
            note = "Les scénarios de stress simulent l'impact de chocs macroéconomiques "
            note += "sur les résultats de la banque. Ces simulations permettent d'évaluer "
            note += "la résilience financière face à des conditions défavorables."
            
            elements.append(Paragraph(f"<i>{note}</i>", self.styles['Normal']))
        
        return elements
    
    def _create_annexes(self, data: Dict) -> list:
        """Crée les annexes détaillées"""
        
        elements = []
        
        elements.append(Paragraph("ANNEXES - DONNÉES DÉTAILLÉES", self.styles['SectionHeader']))
        elements.append(Spacer(1, 0.5*cm))
        
        bilan = data.get('bilan', {})
        resultat = data.get('resultat', {})
        
        # Annexe A: Détail Actif
        elements.append(Paragraph("<b>Annexe A: Détail des Postes d'Actif</b>", self.styles['SubTitle']))
        
        actif_data = [['Code', 'Libellé', 'Montant N (KDT)', 'Montant N-1 (KDT)', 'Variation %']]
        
        for poste in bilan.get('actif', []):
            actif_data.append([
                poste.get('code', 'N/A'),
                poste.get('libelle', 'N/A')[:40],
                f"{poste.get('montant_n', 0):,.0f}",
                f"{poste.get('montant_n_1', 0):,.0f}",
                f"{poste.get('variation_pourcentage', 0):.1f}%"
            ])
        
        if len(actif_data) > 1:
            table = Table(actif_data, colWidths=[2*cm, 6*cm, 3*cm, 3*cm, 2*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            elements.append(table)
        
        elements.append(Spacer(1, 1*cm))
        
        # Annexe B: Détail Résultat
        elements.append(Paragraph("<b>Annexe B: Détail de l'État de Résultat</b>", self.styles['SubTitle']))
        
        resultat_data = [['Code', 'Libellé', 'Montant N (KDT)', 'Catégorie']]
        
        for produit in resultat.get('produits_exploitation', []):
            resultat_data.append([
                produit.get('code', 'N/A'),
                produit.get('libelle', 'N/A')[:50],
                f"{produit.get('montant_n', 0):,.0f}",
                'PRODUIT'
            ])
        
        for charge in resultat.get('charges_exploitation', []):
            resultat_data.append([
                charge.get('code', 'N/A'),
                charge.get('libelle', 'N/A')[:50],
                f"({charge.get('montant_n', 0):,.0f})",
                'CHARGE'
            ])
        
        if len(resultat_data) > 1:
            table = Table(resultat_data, colWidths=[2*cm, 8*cm, 3*cm, 3*cm])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP')
            ]))
            elements.append(table)
        
        return elements
    
    def _add_header_footer(self, canvas, doc):
        """Ajoute en-tête et pied de page"""
        
        canvas.saveState()
        
        # En-tête
        canvas.setFont('Helvetica', 9)
        canvas.setFillColorRGB(0.3, 0.3, 0.3)
        canvas.drawString(2*cm, A4[1] - 1.5*cm, "Rapport d'Analyse Financière")
        canvas.line(2*cm, A4[1] - 1.7*cm, A4[0] - 2*cm, A4[1] - 1.7*cm)
        
        # Pied de page
        canvas.setFont('Helvetica', 8)
        canvas.drawString(2*cm, 1*cm, f"Généré le {datetime.now().strftime('%d/%m/%Y')}")
        canvas.drawRightString(A4[0] - 2*cm, 1*cm, f"Page {canvas.getPageNumber()}")
        
        canvas.restoreState()
    
    def generate_html_report(
        self,
        financial_data: Dict,
        analysis_results: Dict,
        nlp_insights: Dict,
        output_path: str
    ) -> str:
        """Génère un rapport HTML interactif"""
        
        logger.info("🌐 Génération du rapport HTML...")
        
        html_content = self._build_html_template(
            financial_data,
            analysis_results,
            nlp_insights
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"✅ Rapport HTML généré: {output_path}")
        return output_path
    
    def _build_html_template(
        self,
        data: Dict,
        analysis: Dict,
        nlp: Dict
    ) -> str:
        """Construit le template HTML"""
        
        metadata = data.get('metadata', {})
        bank_name = metadata.get('nom_banque', 'N/A')
        exercice = metadata.get('exercice', 'N/A')
        health_score = analysis.get('health_score', 0)
        
        html = f"""
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Rapport Analyse Financière - {bank_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        .header p {{
            font-size: 1.2em;
            opacity: 0.9;
        }}
        .content {{
            padding: 40px;
        }}
        .section {{
            margin-bottom: 40px;
            padding: 25px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 5px solid #3498db;
        }}
        .section h2 {{
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.8em;
        }}
        .score-gauge {{
            width: 200px;
            height: 200px;
            margin: 20px auto;
            position: relative;
        }}
        .metric-card {{
            display: inline-block;
            width: 30%;
            margin: 10px 1.5%;
            padding: 20px;
            background: white;
            border-radius: 10px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            text-align: center;
        }}
        .metric-card h3 {{
            color: #7f8c8d;
            font-size: 0.9em;
            margin-bottom: 10px;
        }}
        .metric-card .value {{
            font-size: 2em;
            font-weight: bold;
            color: #2c3e50;
        }}
        .alert-box {{
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            border-left: 4px solid;
        }}
        .alert-critical {{
            background: #fee;
            border-color: #e74c3c;
            color: #c0392b;
        }}
        .alert-warning {{
            background: #fef3cd;
            border-color: #f39c12;
            color: #7d6608;
        }}
        .alert-success {{
            background: #d4edda;
            border-color: #28a745;
            color: #155724;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th, td {{
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }}
        th {{
            background: #3498db;
            color: white;
            font-weight: bold;
        }}
        tr:hover {{
            background: #f5f5f5;
        }}
        .footer {{
            background: #34495e;
            color: white;
            padding: 20px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 RAPPORT D'ANALYSE FINANCIÈRE</h1>
            <p>{bank_name} - Exercice {exercice}</p>
            <p style="font-size: 0.9em;">Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}</p>
        </div>
        
        <div class="content">
            <div class="section">
                <h2>🎯 Vue d'Ensemble</h2>
                <div class="metric-card">
                    <h3>Score de Santé</h3>
                    <div class="value" style="color: {'#27ae60' if health_score >= 70 else ('#f39c12' if health_score >= 50 else '#e74c3c')}">{health_score:.1f}/100</div>
                </div>
                <div class="metric-card">
                    <h3>Niveau de Risque</h3>
                    <div class="value" style="color: #e74c3c">{analysis.get('risk_level', 'N/A')}</div>
                </div>
                <div class="metric-card">
                    <h3>Anomalies</h3>
                    <div class="value">{len(analysis.get('anomalies', []))}</div>
                </div>
            </div>
            
            {self._generate_html_anomalies(analysis)}
            {self._generate_html_recommendations(analysis)}
            {self._generate_html_ratios(analysis)}
        </div>
        
        <div class="footer">
            <p>Rapport généré automatiquement par le Système d'Analyse Financière Avancé</p>
            <p>© 2025 - Tous droits réservés</p>
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def _generate_html_anomalies(self, analysis: Dict) -> str:
        """Génère la section HTML des anomalies"""
        
        anomalies = analysis.get('anomalies', [])
        if not anomalies:
            return ""
        
        html = '<div class="section"><h2>⚠️ Anomalies Détectées</h2>'
        
        for anomaly in anomalies[:5]:
            severity = anomaly.get('severity', 'MEDIUM')
            alert_class = {
                'CRITICAL': 'alert-critical',
                'HIGH': 'alert-warning',
                'MEDIUM': 'alert-warning'
            }.get(severity, 'alert-warning')
            
            html += f'''
            <div class="alert-box {alert_class}">
                <strong>[{severity}]</strong> {anomaly.get('description', 'N/A')}
            </div>
            '''
        
        html += '</div>'
        return html
    
    def _generate_html_recommendations(self, analysis: Dict) -> str:
        """Génère la section HTML des recommandations"""
        
        recommendations = analysis.get('recommendations', [])
        if not recommendations:
            return ""
        
        html = '<div class="section"><h2>💡 Recommandations</h2>'
        
        for i, rec in enumerate(recommendations[:5], 1):
            html += f'''
            <div class="alert-box alert-success" style="margin: 15px 0;">
                <h3>{i}. {rec.get('titre', 'N/A')}</h3>
                <p><em>{rec.get('description', 'N/A')}</em></p>
            </div>
            '''
        
        html += '</div>'
        return html
    
    def _generate_html_ratios(self, analysis: Dict) -> str:
        """Génère la section HTML des ratios"""
        
        comparative = analysis.get('comparative_analysis', {})
        if not comparative:
            return ""
        
        html = '<div class="section"><h2>📈 Ratios Financiers</h2><table><tr><th>Ratio</th><th>Valeur</th><th>Benchmark</th><th>Performance</th></tr>'
        
        for ratio_name, ratio_data in comparative.items():
            performance = ratio_data.get('performance', 'N/A')
            perf_icon = '✓' if performance == 'SUPERIEUR' else '✗'
            
            html += f'''
            <tr>
                <td><strong>{ratio_name.upper()}</strong></td>
                <td>{ratio_data.get('valeur', 0):.2f}%</td>
                <td>{ratio_data.get('benchmark', 0):.2f}%</td>
                <td>{perf_icon} {performance}</td>
            </tr>
            '''
        
        html += '</table></div>'
        return html