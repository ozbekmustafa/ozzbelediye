import json
import os
from datetime import datetime

def analyze_scenario_results():
    """Senaryo sonuçlarını analiz eder ve özet rapor oluşturur"""
    
    # Sonuçları oku
    with open('logs/scenario_results.json', 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    # Test mesajlarını oku
    test_messages = []
    if os.path.exists('logs/test_messages.log'):
        with open('logs/test_messages.log', 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    try:
                        test_messages.append(json.loads(line))
                    except:
                        pass
    
    # Analiz raporu
    report = {
        "timestamp": datetime.now().isoformat(),
        "total_scenarios": len(results),
        "scenarios": {}
    }
    
    for name, data in results.items():
        steps = data.get('steps', [])
        final_state = data.get('final_state', {})
        active_state = final_state.get('active', {}).get('state')
        active_history = final_state.get('active', {}).get('history', [])
        
        # Durum analizi
        is_completed = (active_state is None or active_state == {})
        is_stuck = (active_state and 
                   (active_state.get('aciklama_bekleniyor') or 
                    active_state.get('adres_bekleniyor')))
        
        # Bot mesajlarını say
        bot_messages = [msg for msg in test_messages if msg.get('to') == name]
        
        scenario_report = {
            "total_steps": len(steps),
            "completed": is_completed,
            "stuck": is_stuck,
            "stuck_reason": None,
            "bot_message_count": len(bot_messages),
            "conversation_flow": []
        }
        
        if is_stuck:
            if active_state.get('aciklama_bekleniyor'):
                scenario_report['stuck_reason'] = "Açıklama bekleniyor"
            elif active_state.get('adres_bekleniyor'):
                scenario_report['stuck_reason'] = "Adres bekleniyor"
        
        # Konuşma akışını oluştur (sadece aktif history)
        for msg in active_history:
            scenario_report['conversation_flow'].append({
                "kimden": msg.get('kimden'),
                "text": msg.get('text', '')[:100]  # İlk 100 karakter
            })
        
        report['scenarios'][name] = scenario_report
    
    # Özet istatistikler
    completed_count = sum(1 for s in report['scenarios'].values() if s['completed'])
    stuck_count = sum(1 for s in report['scenarios'].values() if s['stuck'])
    
    report['summary'] = {
        "completed": completed_count,
        "stuck": stuck_count,
        "completion_rate": f"{(completed_count / len(results) * 100):.1f}%"
    }
    
    # Raporu kaydet
    with open('logs/analysis_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    # Konsol özeti
    print("\n=== SENARYO ANALİZ RAPORU ===")
    print(f"Toplam Senaryo: {len(results)}")
    print(f"Tamamlanan: {completed_count}")
    print(f"Takılan: {stuck_count}")
    print(f"Başarı Oranı: {report['summary']['completion_rate']}")
    print("\nDetaylı rapor: logs/analysis_report.json")
    
    if stuck_count > 0:
        print("\n⚠️  Takılan Senaryolar:")
        for name, data in report['scenarios'].items():
            if data['stuck']:
                print(f"  - {name}: {data['stuck_reason']}")
    
    return report

if __name__ == "__main__":
    analyze_scenario_results()

