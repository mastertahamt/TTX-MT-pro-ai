import os
import json
import tempfile
from datetime import datetime

class VoiceCloner:
    def __init__(self):
        self.cloned_voices_dir = "cloned_voices"
        os.makedirs(self.cloned_voices_dir, exist_ok=True)
        
        # الأصوات الستة المدعومة باللغة العربية الفصحى
        self.supported_voices = {
            "man": {
                "id": "man",
                "name": "رجل",
                "emoji": "🧔",
                "description": "صوت رجل بالغ - عربي فصيح",
                "pitch": 0.9,
                "rate": 170
            },
            "young_man": {
                "id": "young_man",
                "name": "شاب",
                "emoji": "🧑",
                "description": "صوت شاب في مقتبل العمر - عربي فصيح",
                "pitch": 1.0,
                "rate": 180
            },
            "girl": {
                "id": "girl",
                "name": "فتاة",
                "emoji": "👧",
                "description": "صوت فتاة - عربي فصيح",
                "pitch": 1.2,
                "rate": 190
            },
            "old_man": {
                "id": "old_man",
                "name": "رجل عجوز",
                "emoji": "👴",
                "description": "صوت رجل عجوز - عربي فصيح",
                "pitch": 0.7,
                "rate": 140
            },
            "wise_man": {
                "id": "wise_man",
                "name": "رجل حكيم",
                "emoji": "🧙",
                "description": "صوت رجل حكيم - عربي فصيح",
                "pitch": 0.8,
                "rate": 150
            },
            "old_wise_man": {
                "id": "old_wise_man",
                "name": "رجل عجوز حكيم",
                "emoji": "🧓",
                "description": "صوت رجل عجوز حكيم - عربي فصيح",
                "pitch": 0.65,
                "rate": 130
            }
        }
    
    def get_voice(self, voice_id):
        """الحصول على معلومات الصوت"""
        return self.supported_voices.get(voice_id, self.supported_voices["man"])
    
    def get_all_voices(self):
        """الحصول على جميع الأصوات المتاحة"""
        return list(self.supported_voices.values())
    
    def get_basic_voices(self):
        """الأصوات الأساسية (جميع الأصوات الستة)"""
        return self.get_all_voices()
    
    def list_cloned_voices(self):
        """قائمة الأصوات المستنسخة (للتوسع المستقبلي)"""
        voices = []
        for file in os.listdir(self.cloned_voices_dir):
            if file.endswith('.json'):
                voices.append(file.replace('.json', ''))
        return voices
    
    def clone_voice(self, audio_file_path, voice_name):
        """
        استنساخ صوت من ملف صوتي
        ملاحظة: هذه ميزة مستقبلية، حالياً نستخدم الأصوات الأساسية
        """
        cloned_path = os.path.join(self.cloned_voices_dir, f"{voice_name}.json")
        with open(cloned_path, 'w', encoding='utf-8') as f:
            json.dump({
                "name": voice_name,
                "created": str(datetime.now()),
                "sample_rate": 22050,
                "language": "ar"
            }, f, ensure_ascii=False)
        
        return f"تم استنساخ الصوت '{voice_name}' بنجاح"

# للاختبار
if __name__ == "__main__":
    cloner = VoiceCloner()
    print("الأصوات المتاحة:")
    for voice in cloner.get_all_voices():
        print(f"  {voice['emoji']} {voice['name']} - {voice['description']}")