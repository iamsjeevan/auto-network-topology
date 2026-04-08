from fastapi import APIRouter, BackgroundTasks, HTTPException
import uuid
from typing import Optional
from app.schemas.device import ScanResult, TopologyGraph
from app.services.scanner import NetworkScanner
from app.services.topology import TopologyBuilder
from app.services.network_utils import get_local_subnets
from app.core.config import settings

router = APIRouter()
scanner = NetworkScanner()

@router.post("/scan")
async def start_scan(background_tasks: BackgroundTasks, subnet: Optional[str] = None):
    # Auto-detect if no subnet provided
    target_subnets = [subnet] if subnet else get_local_subnets()
    
    if not target_subnets:
        raise HTTPException(status_code=400, detail="No networks detected.")

    scan_id = str(uuid.uuid4())
    settings.SCAN_STORAGE[scan_id] = {
        "status": "pending",
        "devices": [],
        "subnets_scanned": target_subnets
    }
    
    background_tasks.add_task(scanner.run_scan, scan_id, target_subnets)
    return {"scan_id": scan_id, "targets": target_subnets}

@router.get("/scan/{scan_id}", response_model=ScanResult)
async def get_status(scan_id: str):
    if scan_id not in settings.SCAN_STORAGE:
        raise HTTPException(status_code=404)
    return {"scan_id": scan_id, **settings.SCAN_STORAGE[scan_id]}

@router.get("/topology/{scan_id}", response_model=TopologyGraph)
async def get_topology(scan_id: str):
    if scan_id not in settings.SCAN_STORAGE:
        raise HTTPException(status_code=404)
    devices = settings.SCAN_STORAGE[scan_id]["devices"]
    return TopologyBuilder.build(devices)