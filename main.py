import sys
from pathlib import Path

# Configure Unicode support first
from utils.unicode_fix import configure_unicode_support
configure_unicode_support()

# Use safe console to avoid Unicode issues
from utils.safe_console import safe_console

from processors.pdf_processor import PDFProcessor

def main():
    '''Point d entree principal - Traitement PDF'''
    safe_console.print("SYSTEME D ANALYSE FINANCIERE - Traitement PDF")
    safe_console.print("=" * 70)
    
    # Check input PDF file
    pdf_file = "data/input/attijari_bank_efd311220.pdf"
    
    if not Path(pdf_file).exists():
        safe_console.print(f"ERREUR: PDF non trouve: {pdf_file}")
        safe_console.print("")
        safe_console.print("PLACEZ votre PDF dans data/input/")
        safe_console.print("   - PDF: attijari_bank_efd311220.pdf")
        return
    
    safe_console.print(f"OK: PDF detecte: {Path(pdf_file).name}")
    
    try:
        # Create PDF processor
        pdf_processor = PDFProcessor()
        
        # Process PDF to JSON
        safe_console.print("")
        safe_console.print("=" * 70)
        safe_console.print("CONVERSION PDF -> JSON")
        safe_console.print("=" * 70)
        
        json_file_path = pdf_processor.process_pdf_to_json(pdf_file)
        
        if json_file_path:
            safe_console.print("")
            safe_console.print("SUCCES: Conversion reussie!")
            safe_console.print(f"Fichier JSON cree: {json_file_path}")
            
            # Display search example
            safe_console.print("")
            safe_console.print("=" * 70)
            safe_console.print("EXEMPLE DE RECHERCHE")
            safe_console.print("=" * 70)
            
            query = "Quel est le resultat net de la periode?"
            safe_console.print(f"")
            safe_console.print(f"QUESTION: {query}")
            try:
                response = pdf_processor.query_documents(query)
                safe_console.print(f"REPONSE:")
                safe_console.print(f"{response}")
            except Exception as e:
                safe_console.print(f"ERREUR recherche: {e}")
            
            safe_console.print("")
            safe_console.print("=" * 70)
            safe_console.print("TRAITEMENT PDF TERMINE!")
            safe_console.print("=" * 70)
            safe_console.print("")
            safe_console.print("POUR traiter les fichiers JSON, executez:")
            safe_console.print("   python process_json.py")
            
        else:
            safe_console.print("")
            safe_console.print("ERREUR: Echec de la conversion PDF -> JSON")
            
    except Exception as e:
        safe_console.print("")
        safe_console.print(f"ERREUR FATALE: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()