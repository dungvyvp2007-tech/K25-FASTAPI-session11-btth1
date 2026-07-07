from sqlalchemy.orm import Session
from models import ParkingSlot
from schemas import ParkingSlotCreate
from fastapi import HTTPException, status

class UserService:
    
    @staticmethod
    def get_all_slots(db: Session):
        return db.query(ParkingSlot).all()

    @staticmethod
    def get_slot_by_id(db: Session, slot_id: int):
        slot = db.query(ParkingSlot).filter(ParkingSlot.id == slot_id).first()
        if not slot:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Parking slot not found"
            )
        return slot

    @staticmethod
    def create_slot(db: Session, slot_data: ParkingSlotCreate):
        existing_slot = db.query(ParkingSlot).filter(ParkingSlot.slot_code == slot_data.slot_code).first()
        if existing_slot:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Slot code '{slot_data.slot_code}' đã tồn tại hệ thống."
            )

        db_slot = ParkingSlot(
            slot_code=slot_data.slot_code,
            zone_name=slot_data.zone_name,
            max_weight=slot_data.max_weight,
            is_available=slot_data.is_available
        )
        
        try:
            db.add(db_slot)
            db.commit()
            db.refresh(db_slot)
            return db_slot
        except Exception as e:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Lỗi cơ sở dữ liệu khi lưu trữ: {str(e)}"
            )