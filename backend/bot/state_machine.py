"""
state_machine.py
================
Controla las transiciones de estado del bot (IDLE, RUNNING, PAUSED, BLOCKED).
"""
import logging
from sqlalchemy.orm import Session
from db.models import BotState

logger = logging.getLogger("StateMachine")

class StateMachine:
    VALID_TRANSITIONS = {
        "IDLE": ["RUNNING"],
        "RUNNING": ["IDLE", "PAUSED", "BLOCKED"],
        "PAUSED": ["RUNNING", "IDLE"],
        "BLOCKED": ["IDLE"]  # Requiere intervención manual para volver a arrancar
    }

    @staticmethod
    def transition_to(db: Session, new_status: str, reason: str = "") -> bool:
        state = db.query(BotState).first()
        if not state:
            logger.error("No hay estado global en DB")
            return False
            
        current = state.status
        if new_status not in StateMachine.VALID_TRANSITIONS.get(current, []):
            logger.error(f"Transición inválida: {current} -> {new_status}")
            return False
            
        state.status = new_status
        db.commit()
        logger.warning(f"🔄 Estado cambiado: {current} ➔ {new_status} | Razón: {reason}")
        return True
