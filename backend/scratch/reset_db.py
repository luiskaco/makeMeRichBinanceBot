
from backend.db.database import SessionLocal
from backend.db.models import GridOrder, EquitySnapshot, BotLog, BotState

def reset_data():
    db = SessionLocal()
    try:
        # Eliminar historial
        db.query(GridOrder).delete()
        db.query(EquitySnapshot).delete()
        db.query(BotLog).delete()
        
        # Resetear contadores de estado
        state = db.query(BotState).first()
        if state:
            state.total_profit_usdt = 0
            state.daily_profit_usdt = 0
            state.total_cycles = 0
            state.status = "IDLE"
            
        db.commit()
        print("Base de datos reseteada con exito.")
    except Exception as e:
        db.rollback()
        print(f"Error durante el reset: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    reset_data()
