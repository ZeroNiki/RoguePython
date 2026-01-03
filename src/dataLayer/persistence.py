import json
from pathlib import Path
from ..domain.entities import GameSession


class DataPersistence:
    SAVE_FILE = "game_save.json"
    RECORDS_FILE = "records.json"
    
    @staticmethod
    def save_game(session: GameSession):
        data = session.to_dict()
        with open(DataPersistence.SAVE_FILE, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def load_game() -> GameSession:
        if not Path(DataPersistence.SAVE_FILE).exists():
            return None
        
        with open(DataPersistence.SAVE_FILE, 'r') as f:
            data = json.load(f)
        
        return GameSession.from_dict(data)
    
    @staticmethod
    def save_record(level: int, treasure: int, enemies_defeated: int):
        records = DataPersistence._load_records()
        
        records.append({
            'level': level,
            'treasure': treasure,
            'enemies_defeated': enemies_defeated
        })
        
        records.sort(key=lambda x: x['treasure'], reverse=True)
        
        with open(DataPersistence.RECORDS_FILE, 'w') as f:
            json.dump(records, f, indent=2)
    
    @staticmethod
    def _load_records() -> list:
        if not Path(DataPersistence.RECORDS_FILE).exists():
            return []
        
        with open(DataPersistence.RECORDS_FILE, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def get_records() -> list:
        return DataPersistence._load_records()