"""
Backup API Routes
Admin-only endpoints for backup management
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional
from datetime import datetime, timezone, timedelta
import jwt
import os
from pathlib import Path

from utils.enterprise_backup import EnterpriseBackupSystem
from utils.auth import get_current_user
from utils.email_notifier import email_notifier

router = APIRouter(prefix="/backups", tags=["Backups"])

# Will be initialized in server.py
db = None
backup_system = None

def init_backup_routes(database):
    """Initialize database"""
    global db, backup_system
    db = database
    backup_system = EnterpriseBackupSystem(db)

async def check_admin_role(user_id: str = Depends(get_current_user)) -> str:
    """Verify user is admin"""
    user = await db.users.find_one({"id": user_id})
    if not user or user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user_id

@router.post("/create")
async def create_backup(
    background_tasks: BackgroundTasks,
    admin_id: str = Depends(check_admin_role)
):
    """
    Create manual backup (Backup Now button)
    Returns immediately with backup_id, actual backup runs in background
    """
    try:
        # Run backup
        result = await backup_system.create_full_backup(initiated_by=admin_id)
        
        # Send email notification in background
        background_tasks.add_task(send_backup_notification, result)
        
        # Generate download URL
        download_url = generate_signed_url(result['id'])
        
        return {
            "success": True,
            "backup_id": result['id'],
            "file_size": result['file_size'],
            "download_url": download_url,
            "expires_in": 3600,  # 1 hour
            "message": "Backup created successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
async def list_backups(admin_id: str = Depends(check_admin_role)):
    """Get list of all backups"""
    try:
        backups = await backup_system.get_backup_list()
        
        # Add download URLs for each backup
        for backup in backups:
            backup['download_url'] = generate_signed_url(backup['id'])
            backup['download_expires_in'] = 3600
        
        return {
            "success": True,
            "backups": backups,
            "total": len(backups)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/download/{backup_id}")
async def download_backup(
    backup_id: str,
    token: Optional[str] = None,
    admin_id: str = Depends(check_admin_role)
):
    """
    Download backup file
    Supports both direct admin download and signed URL download
    """
    # Verify signed token if provided
    if token:
        try:
            verify_signed_token(backup_id, token)
        except Exception as e:
            raise HTTPException(status_code=403, detail="Invalid or expired token")
    
    # Get backup file
    backup_file = Path("/app/backups") / f"{backup_id}.enc"
    
    if not backup_file.exists():
        raise HTTPException(status_code=404, detail="Backup file not found")
    
    # Log download
    await db.backup_history.update_one(
        {"id": backup_id},
        {"$push": {
            "downloads": {
                "downloaded_by": admin_id,
                "downloaded_at": datetime.now(timezone.utc).isoformat()
            }
        }}
    )
    
    return FileResponse(
        path=str(backup_file),
        filename=f"{backup_id}.enc",
        media_type="application/octet-stream"
    )

@router.post("/restore/{backup_id}")
async def restore_backup(
    backup_id: str,
    background_tasks: BackgroundTasks,
    admin_id: str = Depends(check_admin_role)
):
    """
    Restore from backup
    WARNING: This will replace current data
    """
    try:
        # Run restore
        result = await backup_system.restore_backup(backup_id)
        
        # Send email notification
        background_tasks.add_task(send_restore_notification, backup_id, admin_id)
        
        return {
            "success": True,
            "message": "Backup restored successfully",
            "backup_id": backup_id,
            "restored_at": result['restored_at']
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{backup_id}")
async def delete_backup(
    backup_id: str,
    admin_id: str = Depends(check_admin_role)
):
    """Delete a backup"""
    try:
        await backup_system.delete_backup(backup_id)
        
        return {
            "success": True,
            "message": "Backup deleted successfully"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_backup_status(admin_id: str = Depends(check_admin_role)):
    """Get backup system status"""
    try:
        backups = await backup_system.get_backup_list()
        
        # Calculate statistics
        total_backups = len(backups)
        successful_backups = len([b for b in backups if b.get('status') == 'success'])
        failed_backups = len([b for b in backups if b.get('status') == 'failed'])
        
        latest_backup = backups[0] if backups else None
        
        total_size = sum(b.get('file_size', 0) for b in backups if b.get('status') == 'success')
        
        return {
            "success": True,
            "status": {
                "total_backups": total_backups,
                "successful": successful_backups,
                "failed": failed_backups,
                "latest_backup": latest_backup,
                "total_storage_used": total_size,
                "max_backups": 30
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Helper functions

def generate_signed_url(backup_id: str, expires_in: int = 3600) -> str:
    """Generate signed URL for backup download (expires in 1 hour)"""
    secret = os.environ.get('JWT_SECRET_KEY', 'your-secret-key')
    
    payload = {
        'backup_id': backup_id,
        'exp': datetime.now(timezone.utc) + timedelta(seconds=expires_in)
    }
    
    token = jwt.encode(payload, secret, algorithm='HS256')
    
    # Return relative URL (frontend will use BACKEND_URL)
    return f"/api/backups/download/{backup_id}?token={token}"

def verify_signed_token(backup_id: str, token: str):
    """Verify signed download token"""
    secret = os.environ.get('JWT_SECRET_KEY', 'your-secret-key')
    
    try:
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        
        if payload.get('backup_id') != backup_id:
            raise ValueError("Invalid backup ID in token")
        
        return True
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=403, detail="Download link expired")
    except Exception as e:
        raise HTTPException(status_code=403, detail="Invalid download token")

async def send_backup_notification(backup_result: dict):
    """Send email notification after backup completes"""
    admin_email = os.environ.get('MANUAL_PAYMENT_ADMIN_EMAIL', 'admin@estatecoin.in')
    
    subject = f"✅ Backup Created - {backup_result['id']}"
    
    body = f"""
EstateCoin Manual Backup Report
================================

Status: SUCCESS ✅
Backup ID: {backup_result['id']}
Timestamp: {backup_result['timestamp']}
Initiated By: {backup_result['initiated_by']}

Statistics:
-----------
- Collections: {backup_result['collections_count']}
- Total Documents: {backup_result['total_documents']}
- GridFS Files: {backup_result['gridfs_files_count']}
- File Size: {backup_result['file_size'] / (1024*1024):.2f} MB

The backup has been downloaded to your computer and is also stored on the server.
File Location: /app/backups/{backup_result['id']}.enc

---
EstateCoin Backup System
    """
    
    try:
        await email_notifier.send_email(
            to_email=admin_email,
            subject=subject,
            body=body
        )
    except Exception as e:
        print(f"Failed to send backup notification: {e}")

async def send_restore_notification(backup_id: str, admin_id: str):
    """Send email notification after restore completes"""
    admin_email = os.environ.get('MANUAL_PAYMENT_ADMIN_EMAIL', 'admin@estatecoin.in')
    
    subject = f"✅ Backup Restored - {backup_id}"
    
    body = f"""
EstateCoin Backup Restore Report
=================================

Status: COMPLETED ✅
Backup ID: {backup_id}
Restored At: {datetime.now(timezone.utc).isoformat()}
Restored By: {admin_id}

The system has been successfully restored from backup.
All data including GridFS files (KYC documents) have been restored.

Please verify the system is working correctly.

---
EstateCoin Backup System
    """
    
    try:
        await email_notifier.send_email(
            to_email=admin_email,
            subject=subject,
            body=body
        )
    except Exception as e:
        print(f"Failed to send restore notification: {e}")
