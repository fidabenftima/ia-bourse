from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Any
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

class DocumentType(str, Enum):
    BILAN = "bilan"
    RESULTAT = "etat_resultat"
    FLUX_TRESORERIE = "flux_tresorerie"
    ENGAGEMENTS_HORS_BILAN = "engagements_hors_bilan"
    NOTES = "notes_etats_financiers"
    RAPPORT_AUDIT = "rapport_audit"

class BankInfo(BaseModel):
    nom: str
    siege_social: Optional[str] = None
    capital_social: Optional[Decimal] = None
    nombre_actions: Optional[int] = None
    valeur_nominale: Optional[Decimal] = None
    
class PeriodInfo(BaseModel):
    date_debut: date
    date_fin: date
    exercice: int
    
    @validator('exercice')
    def validate_exercice(cls, v):
        if v < 1900 or v > 2100:
            raise ValueError(f"Exercice invalide: {v}")
        return v

class BilanPosteActif(BaseModel):
    code: str
    libelle: str
    montant_n: Decimal
    montant_n_1: Optional[Decimal] = None
    variation_montant: Optional[Decimal] = None
    variation_pourcentage: Optional[float] = None

class BilanPostePassif(BaseModel):
    code: str
    libelle: str
    montant_n: Decimal
    montant_n_1: Optional[Decimal] = None
    variation_montant: Optional[Decimal] = None
    variation_pourcentage: Optional[float] = None

class BilanData(BaseModel):
    actif: List[BilanPosteActif]
    passif: List[BilanPostePassif]
    capitaux_propres: Dict[str, Decimal]
    total_actif: Decimal
    total_passif: Decimal
    
    @validator('total_actif', 'total_passif')
    def validate_equilibre(cls, v, values):
        if 'total_actif' in values and 'total_passif' in values:
            if abs(values['total_actif'] - v) > 1:  # Tolérance de 1 KDT
                raise ValueError("Le bilan n'est pas équilibré")
        return v

class ResultatPoste(BaseModel):
    code: str
    libelle: str
    montant_n: Decimal
    montant_n_1: Optional[Decimal] = None
    variation_montant: Optional[Decimal] = None
    variation_pourcentage: Optional[float] = None
    categorie: Optional[str] = None  # Rendre optionnel temporairement

class ResultatData(BaseModel):
    produits_exploitation: List[ResultatPoste]
    charges_exploitation: List[ResultatPoste]
    produit_net_bancaire: Decimal
    resultat_exploitation: Decimal
    resultat_net: Decimal
    resultat_par_action: Optional[Decimal] = None

class FluxTresorerieCategorie(BaseModel):
    categorie: str  # EXPLOITATION, INVESTISSEMENT, FINANCEMENT
    flux: List[Dict[str, Decimal]]
    total: Decimal

class FluxTresorerieData(BaseModel):
    flux_exploitation: FluxTresorerieCategorie
    flux_investissement: FluxTresorerieCategorie
    flux_financement: FluxTresorerieCategorie
    variation_nette_liquidites: Decimal
    liquidites_debut: Decimal
    liquidites_fin: Decimal

class EngagementHorsBilan(BaseModel):
    type_engagement: str
    montant_n: Decimal
    montant_n_1: Optional[Decimal] = None
    description: Optional[str] = None

class RatioFinancier(BaseModel):
    nom: str
    valeur: float
    unite: str = "%"
    interpretation: Optional[str] = None

class AnalyseFinanciere(BaseModel):
    ratios_liquidite: List[RatioFinancier] = []
    ratios_rentabilite: List[RatioFinancier] = []
    ratios_solvabilite: List[RatioFinancier] = []
    ratios_activite: List[RatioFinancier] = []
    
class DocumentFinancierBancaire(BaseModel):
    # Métadonnées
    document_type: DocumentType
    banque: BankInfo
    periode: PeriodInfo
    date_extraction: datetime = Field(default_factory=datetime.now)
    
    # Données financières
    bilan: Optional[BilanData] = None
    resultat: Optional[ResultatData] = None
    flux_tresorerie: Optional[FluxTresorerieData] = None
    engagements_hors_bilan: List[EngagementHorsBilan] = []
    
    # Analyses
    analyse_financiere: Optional[AnalyseFinanciere] = None
    notes_importantes: List[str] = []
    alertes: List[str] = []
    
    # Texte brut
    texte_complet: Optional[str] = None
    
    class Config:
        json_encoders = {
            Decimal: lambda v: float(v),
            date: lambda v: v.isoformat(),
            datetime: lambda v: v.isoformat()
        }