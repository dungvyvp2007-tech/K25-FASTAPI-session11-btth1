from fastapi import FastAPI, Depends, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from datetime import datetime
from sqlalchemy.orm import Session

import models
from database import engine, get_db
from schemas import ParkingSlotCreate, StandardResponse, ParkingSlotResponseData
from UserService import UserService

models.Base.metadata.create_all(bind=engine)

app = FastAPI()


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "statusCode": exc.status_code,
            "message": exc.detail,
            "error": "Not Found" if exc.status_code == 404 else "Bad Request",
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    error_msg = f"Dữ liệu không hợp lệ: {errors[0]['msg']} tại {errors[0]['loc']}" if errors else "Validation Error"
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "statusCode": status.HTTP_400_BAD_REQUEST,
            "message": error_msg,
            "error": "Unprocessable Entity",
            "data": None,
            "path": request.url.path,
            "timestamp": datetime.utcnow().isoformat() + "Z"
        }
    )


@app.post("/parking-slots", response_model=StandardResponse, status_code=status.HTTP_201_CREATED)
def create_parking_slot(request: Request, slot: ParkingSlotCreate, db: Session = Depends(get_db)):
    new_slot = UserService.create_slot(db, slot)
    
    data_content = ParkingSlotResponseData.from_orm(new_slot).dict()
    
    return {
        "statusCode": 201,
        "message": "Thêm vị trí đỗ xe thành công",
        "error": None,
        "data": data_content,
        "path": request.url.path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/parking-slots", response_model=StandardResponse)
def get_all_parking_slots(request: Request, db: Session = Depends(get_db)):
    slots = UserService.get_all_slots(db)
    data_content = [ParkingSlotResponseData.from_orm(s).dict() for s in slots]
    
    return {
        "statusCode": 200,
        "message": "Lấy danh sách toàn bộ vị trí đỗ xe thành công",
        "error": None,
        "data": data_content,
        "path": request.url.path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }

@app.get("/parking-slots/{slot_id}", response_model=StandardResponse)
def get_parking_slot_detail(request: Request, slot_id: int, db: Session = Depends(get_db)):
    slot = UserService.get_slot_by_id(db, slot_id)
    data_content = ParkingSlotResponseData.from_orm(slot).dict()
    
    return {
        "statusCode": 200,
        "message": "Lấy thông tin chi tiết vị trí đỗ xe thành công",
        "error": None,
        "data": data_content,
        "path": request.url.path,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }