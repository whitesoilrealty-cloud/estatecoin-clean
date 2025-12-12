"""
KYC Routes - DPDP Act 2023 Compliant
Handles KYC document upload, verification, and user data rights
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Request
from fastapi.responses import StreamingResponse
from typing import Optional, List
from datetime import datetime, timezone
import gridfs
from motor.motor_asyncio import AsyncIOMotorGridFSBucket
import io

from models.kyc import (
    KYCDocument, KYCData, KYCUploadRequest, DPDPConsent,
    KYCAccessLog, DataRightsRequest, DataRightsRequestCreate,
    KYCVerificationAction, DocumentType, KYCStatus, DataRequestType
)
from utils.kyc_utils import (
    mask_aadhaar, validate_pan, validate_aadhaar,
    validate_file_type, validate_file_size, sanitize_filename,
    get_dpdp_consent_text, MAX_FILE_SIZE
)
from utils.auth import get_current_user

router = APIRouter(prefix="/kyc", tags=["KYC"])

# Will be initialized in server.py
db = None
gridfs_bucket = None

def init_kyc_routes(database, bucket):
    """Initialize database and GridFS bucket"""
    global db, gridfs_bucket
    db = database
    gridfs_bucket = bucket

@router.get("/consent-text")
async def get_consent_text():
    """Get DPDP Act 2023 consent text"""
    return {
        "consentText": get_dpdp_consent_text(),
        "consentVersion": "1.0",
        "lastUpdated": "2025-11-15"
    }

@router.post("/consent")
async def record_consent(
    request: Request,
    user_id: str = Depends(get_current_user)
):
    """
    Record user's DPDP consent
    Must be called before KYC document upload
    """
    consent = DPDPConsent(
        userId=user_id,
        consentGiven=True,
        consentText=get_dpdp_consent_text(),
        ipAddress=request.client.host if request.client else "unknown",
        userAgent=request.headers.get("user-agent", "unknown")
    )
    
    result = await db.dpdp_consents.insert_one(consent.dict())
    
    return {
        "success": True,
        "consentId": str(result.inserted_id),
        "message": "Consent recorded successfully"
    }

@router.post("/upload")
async def upload_kyc_document(
    request: Request,
    file: UploadFile = File(...),
    documentType: str = Form(...),
    fullName: str = Form(...),
    dateOfBirth: str = Form(...),
    address: str = Form(...),
    mobile: str = Form(...),
    email: str = Form(...),
    panNumber: str = Form(...),
    passportNumber: Optional[str] = Form(None),
    drivingLicenseNumber: Optional[str] = Form(None),
    voterIdNumber: Optional[str] = Form(None),
    aadhaarNumber: Optional[str] = Form(None),
    dpdpConsentGiven: bool = Form(...),
    user_id: str = Depends(get_current_user)
):
    """
    Upload KYC document with DPDP compliance
    Stores file in MongoDB GridFS
    """
    # Validate consent
    if not dpdpConsentGiven:
        raise HTTPException(
            status_code=400,
            detail="DPDP consent is required to upload KYC documents"
        )
    
    # Validate document type
    try:
        doc_type = DocumentType(documentType)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type. Allowed: {[e.value for e in DocumentType]}"
        )
    
    # Validate PAN (mandatory)
    is_valid_pan, pan_msg = validate_pan(panNumber)
    if not is_valid_pan:
        raise HTTPException(status_code=400, detail=pan_msg)
    
    # Validate Aadhaar if provided (optional)
    if aadhaarNumber:
        is_valid_aadhaar, aadhaar_msg = validate_aadhaar(aadhaarNumber)
        if not is_valid_aadhaar:
            raise HTTPException(status_code=400, detail=aadhaar_msg)
    
    # Read file content
    file_content = await file.read()
    file_size = len(file_content)
    
    # Validate file size
    is_valid_size, size_msg = validate_file_size(file_size)
    if not is_valid_size:
        raise HTTPException(status_code=400, detail=size_msg)
    
    # Validate file type
    is_valid_type, type_msg = validate_file_type(file.filename, file.content_type)
    if not is_valid_type:
        raise HTTPException(status_code=400, detail=type_msg)
    
    # Sanitize filename
    safe_filename = sanitize_filename(file.filename)
    
    # Upload to GridFS
    file_id = await gridfs_bucket.upload_from_stream(
        safe_filename,
        io.BytesIO(file_content),
        metadata={
            "userId": user_id,
            "documentType": documentType,
            "uploadedAt": datetime.now(timezone.utc).isoformat(),
            "contentType": file.content_type,
            "originalFilename": file.filename
        }
    )
    
    # Create document record
    kyc_doc = KYCDocument(
        userId=user_id,
        documentType=doc_type,
        fileId=str(file_id),
        fileName=safe_filename,
        fileSize=file_size,
        mimeType=file.content_type,
        uploadedFromIp=request.client.host if request.client else "unknown"
    )
    
    await db.kyc_documents.insert_one(kyc_doc.dict())
    
    # Update or create KYC data record
    aadhaar_masked = mask_aadhaar(aadhaarNumber) if aadhaarNumber else None
    
    kyc_data = {
        "userId": user_id,
        "fullName": fullName,
        "dateOfBirth": dateOfBirth,
        "address": address,
        "mobile": mobile,
        "email": email,
        "panNumber": panNumber,
        "passportNumber": passportNumber,
        "drivingLicenseNumber": drivingLicenseNumber,
        "voterIdNumber": voterIdNumber,
        "aadhaarNumber": aadhaarNumber,  # Store encrypted in production
        "aadhaarMasked": aadhaar_masked,
        "kycStatus": KYCStatus.PENDING.value,
        "submittedAt": datetime.now(timezone.utc),
        "documentsUploaded": [kyc_doc.id]
    }
    
    # Check if KYC data already exists
    existing_kyc = await db.kyc_data.find_one({"userId": user_id})
    
    if existing_kyc:
        # Update existing
        await db.kyc_data.update_one(
            {"userId": user_id},
            {
                "$set": kyc_data,
                "$addToSet": {"documentsUploaded": kyc_doc.id}
            }
        )
    else:
        # Create new
        await db.kyc_data.insert_one(kyc_data)
    
    # Update user's KYC status
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"kycStatus": KYCStatus.PENDING.value}}
    )
    
    # TODO: Send notification to admin (implement after notification system)
    
    return {
        "success": True,
        "message": "Your KYC has been submitted securely and is under verification.",
        "documentId": kyc_doc.id,
        "kycStatus": KYCStatus.PENDING.value
    }

@router.get("/status")
async def get_kyc_status(user_id: str = Depends(get_current_user)):
    """Get user's KYC status and data"""
    kyc_data = await db.kyc_data.find_one({"userId": user_id}, {"_id": 0})
    
    if not kyc_data:
        return {
            "kycStatus": KYCStatus.NOT_SUBMITTED.value,
            "message": "KYC not yet submitted"
        }
    
    # Get documents
    documents = await db.kyc_documents.find(
        {"userId": user_id},
        {"_id": 0, "fileId": 0}  # Hide GridFS file ID
    ).to_list(100)
    
    return {
        **kyc_data,
        "documents": documents
    }

@router.get("/document/{document_id}")
async def download_kyc_document(
    document_id: str,
    user_id: str = Depends(get_current_user)
):
    """
    Download KYC document
    Only accessible by document owner or admin
    """
    # Get document record
    doc = await db.kyc_documents.find_one({"id": document_id})
    
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Check access rights
    user = await db.users.find_one({"id": user_id})
    if doc["userId"] != user_id and user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Log access (DPDP compliance)
    access_log = KYCAccessLog(
        documentId=document_id,
        userId=doc["userId"],
        accessedBy=user_id,
        accessReason="download" if doc["userId"] == user_id else "admin_download",
        ipAddress="unknown",  # Add from request if needed
        action="download"
    )
    await db.kyc_access_logs.insert_one(access_log.dict())
    
    # Get file from GridFS
    try:
        from bson import ObjectId
        file_id = ObjectId(doc["fileId"])
        
        # Download file
        grid_out = await gridfs_bucket.open_download_stream(file_id)
        file_data = await grid_out.read()
        
        return StreamingResponse(
            io.BytesIO(file_data),
            media_type=doc["mimeType"],
            headers={
                "Content-Disposition": f'attachment; filename="{doc["fileName"]}"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")

@router.post("/data-rights/request")
async def create_data_rights_request(
    request_data: DataRightsRequestCreate,
    user_id: str = Depends(get_current_user)
):
    """
    User data rights request (DPDP Act 2023)
    - Deletion
    - Correction
    - Access
    """
    data_request = DataRightsRequest(
        userId=user_id,
        requestType=request_data.requestType,
        requestDetails=request_data.requestDetails
    )
    
    await db.data_rights_requests.insert_one(data_request.dict())
    
    # TODO: Notify admin
    
    return {
        "success": True,
        "requestId": data_request.id,
        "message": f"{request_data.requestType.value.title()} request submitted successfully. Admin will process within 30 days as per DPDP Act 2023."
    }

@router.get("/data-rights/requests")
async def get_my_data_requests(user_id: str = Depends(get_current_user)):
    """Get user's data rights requests"""
    requests = await db.data_rights_requests.find(
        {"userId": user_id},
        {"_id": 0}
    ).sort("requestedAt", -1).to_list(100)
    
    return requests

# Admin endpoints will be added to main server.py with admin auth
