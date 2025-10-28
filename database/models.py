from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Banque(Base):
    __tablename__ = 'banques'
    id = Column(Integer, primary_key=True)
    nom = Column(String(255), nullable=False)
    siege_social = Column(Text)
    capital_social = Column(Float)
    nombre_actions = Column(Integer)
    valeur_nominale = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

class Periode(Base):
    __tablename__ = 'periodes'
    id = Column(Integer, primary_key=True)
    date_debut = Column(DateTime)
    date_fin = Column(DateTime)
    exercice = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class Actif(Base):
    __tablename__ = 'actifs'
    id = Column(Integer, primary_key=True)
    code = Column(String(10))
    libelle = Column(String(255))
    montant_n = Column(Float)
    montant_n_1 = Column(Float)
    variation_montant = Column(Float)
    variation_pourcentage = Column(Float)
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class Passif(Base):
    __tablename__ = 'passifs'
    id = Column(Integer, primary_key=True)
    code = Column(String(10))
    libelle = Column(String(255))
    montant_n = Column(Float)
    montant_n_1 = Column(Float)
    variation_montant = Column(Float)
    variation_pourcentage = Column(Float)
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class CapitauxPropres(Base):
    __tablename__ = 'capitaux_propres'
    id = Column(Integer, primary_key=True)
    capital = Column(Float)
    reserves = Column(Float)
    resultat = Column(Float)
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class ProduitExploitation(Base):
    __tablename__ = 'produits_exploitation'
    id = Column(Integer, primary_key=True)
    code = Column(String(10))
    libelle = Column(String(255))
    montant_n = Column(Float)
    montant_n_1 = Column(Float)
    variation_montant = Column(Float)
    variation_pourcentage = Column(Float)
    categorie = Column(String(50))
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class ChargeExploitation(Base):
    __tablename__ = 'charges_exploitation'
    id = Column(Integer, primary_key=True)
    code = Column(String(10))
    libelle = Column(String(255))
    montant_n = Column(Float)
    montant_n_1 = Column(Float)
    variation_montant = Column(Float)
    variation_pourcentage = Column(Float)
    categorie = Column(String(50))
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class Resultat(Base):
    __tablename__ = 'resultats'
    id = Column(Integer, primary_key=True)
    produit_net_bancaire = Column(Float)
    resultat_exploitation = Column(Float)
    resultat_net = Column(Float)
    resultat_par_action = Column(Float)
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)

class Alerte(Base):
    __tablename__ = 'alertes'
    id = Column(Integer, primary_key=True)
    message = Column(Text)
    type = Column(String(50))
    periode_id = Column(Integer, ForeignKey('periodes.id'))
    created_at = Column(DateTime, default=datetime.utcnow)