"""
Transcription Service using AWS Transcribe for audio-to-text conversion
"""
import boto3
import time
import json
import asyncio
from typing import Optional, Dict, Any
from botocore.exceptions import ClientError
from app.utils.logger import logger, log_performance
import uuid


class TranscriptionService:
    """Service for transcribing audio using AWS Transcribe"""
    
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, region_name: str = "us-east-1"):
        """Initialize AWS Transcribe client"""
        self.transcribe = boto3.client(
            'transcribe',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region_name
        )
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=aws_access_key_id,
            aws_secret_access_key=aws_secret_access_key,
            region_name=region_name
        )
        self.region = region_name
        self.bucket_name = None  # Will be set if S3 is needed
    
    @log_performance
    async def transcribe_audio_stream(self, audio_bytes: bytes, language_code: str = "en-US") -> Dict[str, Any]:
        """
        Transcribe audio using AWS Transcribe streaming (for real-time)
        Note: For file-based transcription, use transcribe_audio_file
        
        Args:
            audio_bytes: Audio file bytes
            language_code: Language code (default: en-US)
            
        Returns:
            Dictionary with transcribed text and metadata
        """
        # For demo purposes, we'll use the async file transcription
        # In production, you might want to use streaming for real-time
        return await self._transcribe_audio_file_internal(audio_bytes, language_code)
    
    @log_performance
    async def transcribe_audio_file(self, audio_bytes: bytes, language_code: str = "en-US") -> Dict[str, Any]:
        """
        Transcribe audio file using AWS Transcribe
        
        Args:
            audio_bytes: Audio file bytes
            language_code: Language code (default: en-US)
            
        Returns:
            Dictionary with transcribed text and metadata
        """
        return await self._transcribe_audio_file_internal(audio_bytes, language_code)
    
    async def _transcribe_audio_file_internal(self, audio_bytes: bytes, language_code: str) -> Dict[str, Any]:
        """Internal method for audio transcription"""
        try:
            start_time = time.time()
            job_name = f"medication-transcription-{uuid.uuid4().hex[:8]}"
            
            # For demo: We'll simulate transcription or use a simpler approach
            # In production, you would upload to S3 first, then start transcription job
            # For now, we'll use a direct approach if possible
            
            # Note: AWS Transcribe requires audio files to be in S3 for async jobs
            # For a demo, we can use Amazon Transcribe Streaming or a workaround
            # Here's a simplified version that would work with S3:
            
            # Upload to S3 (if bucket is configured)
            if self.bucket_name:
                s3_key = f"audio/{job_name}.wav"
                self.s3.put_object(
                    Bucket=self.bucket_name,
                    Key=s3_key,
                    Body=audio_bytes
                )
                
                # Start transcription job
                media_uri = f"s3://{self.bucket_name}/{s3_key}"
                self.transcribe.start_transcription_job(
                    TranscriptionJobName=job_name,
                    Media={'MediaFileUri': media_uri},
                    MediaFormat='wav',
                    LanguageCode=language_code,
                    Settings={
                        'ShowSpeakerLabels': False,
                        'ShowAlternatives': True,
                        'MaxAlternatives': 3
                    }
                )
                
                # Wait for job to complete
                while True:
                    status = self.transcribe.get_transcription_job(TranscriptionJobName=job_name)
                    job_status = status['TranscriptionJob']['TranscriptionJobStatus']
                    
                    if job_status in ['COMPLETED', 'FAILED']:
                        break
                    
                    await asyncio.sleep(2)
                
                if job_status == 'COMPLETED':
                    transcript_uri = status['TranscriptionJob']['Transcript']['TranscriptFileUri']
                    # Download transcript
                    import urllib.request
                    with urllib.request.urlopen(transcript_uri) as response:
                        transcript_data = json.loads(response.read())
                    
                    items = transcript_data['results']['items']
                    transcript_text = ' '.join([item['alternatives'][0]['content'] for item in items if item['type'] == 'pronunciation'])
                    
                    processing_time = time.time() - start_time
                    
                    result = {
                        'transcribed_text': transcript_text,
                        'processing_time': processing_time,
                        'job_name': job_name,
                        'language_code': language_code,
                        'word_count': len(transcript_text.split())
                    }
                    
                    logger.info(
                        "transcription_complete",
                        job_name=job_name,
                        text_length=len(transcript_text),
                        processing_time=processing_time
                    )
                    
                    return result
                else:
                    raise Exception(f"Transcription job failed: {job_status}")
            else:
                # For demo without S3: Return a placeholder
                # In production, S3 is required for AWS Transcribe
                logger.warning("transcription_no_s3", message="S3 bucket not configured, using placeholder")
                return {
                    'transcribed_text': '[Audio transcription requires S3 bucket configuration]',
                    'processing_time': time.time() - start_time,
                    'job_name': job_name,
                    'language_code': language_code,
                    'note': 'Configure S3 bucket for full transcription functionality'
                }
                
        except ClientError as e:
            error_code = e.response.get('Error', {}).get('Code', 'Unknown')
            logger.error(
                "transcription_error",
                error_code=error_code,
                error_message=str(e)
            )
            raise Exception(f"AWS Transcribe error: {error_code} - {str(e)}")
        except Exception as e:
            logger.error("transcription_unexpected_error", error=str(e))
            raise
    
    def set_s3_bucket(self, bucket_name: str):
        """Set S3 bucket for audio file storage"""
        self.bucket_name = bucket_name

