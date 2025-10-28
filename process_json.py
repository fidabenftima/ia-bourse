import sys
from pathlib import Path
from rich.console import Console
from rich.prompt import Prompt

# Configure Unicode support first
from utils.unicode_fix import configure_unicode_support
configure_unicode_support()

from processors.json_processor import JSONProcessor

console = Console()

def main():
    '''Point d entree principal - Traitement JSON'''
    console.print("SYSTEME D ANALYSE FINANCIERE - Traitement JSON")
    console.print("=" * 70)
    
    # Check for JSON files
    input_dir = Path("data/input")
    processed_dir = Path("data/processed")
    
    json_files = []
    
    # Check input directory
    if input_dir.exists():
        input_files = list(input_dir.glob("*.json"))
        json_files.extend([("input", f) for f in input_files])
    
    # Check processed directory (for converted PDFs)
    if processed_dir.exists():
        processed_files = list(processed_dir.glob("*.json"))
        json_files.extend([("processed", f) for f in processed_files])
    
    if not json_files:
        console.print("ERREUR: Aucun fichier JSON trouve!")
        console.print("")
        console.print("PLACEZ vos fichiers JSON dans:")
        console.print("   - data/input/ (fichiers originaux)")
        console.print("   - data/processed/ (fichiers convertis depuis PDF)")
        return
    
    console.print("")
    console.print("FICHIERS JSON detectes:")
    for i, (source, json_file) in enumerate(json_files, 1):
        console.print(f"   {i}. [{source}] {json_file.name}")
    
    try:
        # Create JSON processor
        json_processor = JSONProcessor()
        
        # Ask user what to process
        console.print("")
        console.print("=" * 70)
        console.print("OPTIONS DE TRAITEMENT")
        console.print("=" * 70)
        
        choice = Prompt.ask(
            "Que voulez-vous traiter?",
            choices=["1", "2", "3", "all"],
            default="all",
            show_choices=True
        )
        
        if choice == "1":
            # Process single file from input
            files_to_process = [f for source, f in json_files if source == "input"]
            if files_to_process:
                json_processor.process_json_file(str(files_to_process[0]))
            else:
                console.print("ERREUR: Aucun fichier dans input/")
                
        elif choice == "2":
            # Process single file from processed
            files_to_process = [f for source, f in json_files if source == "processed"]
            if files_to_process:
                json_processor.process_json_file(str(files_to_process[0]))
            else:
                console.print("ERREUR: Aucun fichier dans processed/")
                
        elif choice == "3":
            # Process specific file
            file_index = Prompt.ask(
                "Entrez le numero du fichier",
                choices=[str(i) for i in range(1, len(json_files) + 1)]
            )
            selected_file = json_files[int(file_index) - 1][1]
            json_processor.process_json_file(str(selected_file))
            
        else:  # "all"
            # Process all files
            console.print("")
            console.print("TRAITEMENT de tous les fichiers JSON...")
            for source, json_file in json_files:
                console.print("")
                console.print(f"TRAITEMENT: {json_file.name}")
                json_processor.process_json_file(str(json_file))
        
        console.print("")
        console.print("=" * 70)
        console.print("TRAITEMENT JSON TERMINE!")
        console.print("=" * 70)
        
    except Exception as e:
        console.print("")
        console.print(f"ERREUR FATALE: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()