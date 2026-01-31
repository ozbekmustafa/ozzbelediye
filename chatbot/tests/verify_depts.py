import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.models.conversation import ConversationManager

def test_dynamic_departments():
    load_dotenv()
    print("--- Dinamik Departman Kontrol Testi ---")
    
    try:
        manager = ConversationManager()
        departments = manager.get_active_departments()
        
        print(f"\nBulunan Aktif Departmanlar ({len(departments)}):")
        for dept in departments:
            print(f"- {dept}")
            
        if not departments:
            print("\nUYARI: Hiç aktif departman bulunamadı! Lütfen admin panelinden departman eklediğinizden ve aktif olduğundan emin olun.")
        else:
            print("\nBAŞARILI: Departmanlar dinamik olarak çekildi.")
            
    except Exception as e:
        print(f"\nHATA OLUŞTU: {e}")

if __name__ == "__main__":
    test_dynamic_departments()
