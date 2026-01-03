# Document storage service using AWS S3

import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile, HTTPException
import uuid
import logging
from config import settings

logger = logging.getLogger(__name__)

# Initialize S3 client
s3_client = boto3.client(
    's3',
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_REGION
)

async def upload_document(file: UploadFile, tenant_id: str, document_type: str) -> str:
    """Upload document to S3 and return URL"""
    
    # Validate file type
    if file.content_type not in settings.ALLOWED_DOCUMENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type {file.content_type} not allowed"
        )
    
    # Validate file size (10MB limit)
    file_size = 0
    content = await file.read()
    file_size = len(content)
    
    if file_size > settings.DOCUMENT_MAX_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds {settings.DOCUMENT_MAX_SIZE_MB}MB limit"
        )
    
    # Generate unique filename
    file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'pdf'
    unique_filename = f"{tenant_id}/{document_type}/{uuid.uuid4()}.{file_extension}"
    
    try:
        # Upload to S3
        s3_client.put_object(
            Bucket=settings.AWS_S3_BUCKET,
            Key=unique_filename,
            Body=content,
            ContentType=file.content_type,
            Metadata={
                'tenant_id': tenant_id,
                'document_type': document_type,
                'original_filename': file.filename
            }
        )
        
        # Generate URL
        file_url = f"https://{settings.AWS_S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/{unique_filename}"
        
        logger.info(f"Document uploaded successfully: {unique_filename}")
        return file_url
        
    except ClientError as e:
        logger.error(f"S3 upload failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Document upload failed"
        )

async def delete_document(file_url: str) -> bool:
    """Delete document from S3"""
    try:
        # Extract key from URL
        key = file_url.split(f"{settings.AWS_S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/")[1]
        
        s3_client.delete_object(
            Bucket=settings.AWS_S3_BUCKET,
            Key=key
        )
        
        logger.info(f"Document deleted successfully: {key}")
        return True
        
    except Exception as e:
        logger.error(f"S3 delete failed: {str(e)}")
        return False

def generate_presigned_url(file_url: str, expiration: int = 3600) -> str:
    """Generate presigned URL for secure document access"""
    try:
        # Extract key from URL
        key = file_url.split(f"{settings.AWS_S3_BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com/")[1]
        
        presigned_url = s3_client.generate_presigned_url(
            'get_object',
            Params={'Bucket': settings.AWS_S3_BUCKET, 'Key': key},
            ExpiresIn=expiration
        )
        
        return presigned_url
        
    except Exception as e:
        logger.error(f"Presigned URL generation failed: {str(e)}")
        return file_url  # Return original URL as fallback