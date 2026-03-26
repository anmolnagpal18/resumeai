import os
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from .serializers import ResumeUploadSerializer
from .utils import (
    extract_text_from_pdf, 
    extract_text_from_docx, 
    calculate_ats_score, 
    get_ai_advice,
    optimize_resume_content,
    generate_resume_pdf
)
from django.core.files.storage import default_storage
from django.conf import settings
from django.http import FileResponse
import tempfile

class ResumeMatchView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = ResumeUploadSerializer(data=request.data)
        if serializer.is_valid():
            resume_file = serializer.validated_data['resume_file']
            job_description = serializer.validated_data['job_description']
            
            # Save file temporarily
            file_path = default_storage.save(f"temp/{resume_file.name}", resume_file)
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            # Extract Text
            if resume_file.name.endswith('.pdf'):
                resume_text = extract_text_from_pdf(full_path)
            elif resume_file.name.endswith('.docx'):
                resume_text = extract_text_from_docx(full_path)
            else:
                return Response({"error": "Unsupported file format. Use PDF or DOCX."}, status=status.HTTP_400_BAD_REQUEST)
            
            # Calculate Score
            score, missing_keywords = calculate_ats_score(resume_text, job_description)
            
            # Get AI Advice
            ai_advice = get_ai_advice(resume_text, job_description)
            
            # Delete temp file
            if os.path.exists(full_path):
                os.remove(full_path)
            
            return Response({
                "match_score": f"{score}%",
                "missing_keywords": missing_keywords,
                "ai_advice": ai_advice,
                "resume_text_preview": resume_text[:500] + "..."
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ResumeOptimizeView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        serializer = ResumeUploadSerializer(data=request.data)
        if serializer.is_valid():
            resume_file = serializer.validated_data['resume_file']
            job_description = serializer.validated_data['job_description']
            
            # Save file temporarily
            file_path = default_storage.save(f"temp/{resume_file.name}", resume_file)
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            # Extract Text
            if resume_file.name.endswith('.pdf'):
                resume_text = extract_text_from_pdf(full_path)
            elif resume_file.name.endswith('.docx'):
                resume_text = extract_text_from_docx(full_path)
            else:
                return Response({"error": "Unsupported file format."}, status=status.HTTP_400_BAD_REQUEST)
            
            # Call AI for optimization
            optimized_content = optimize_resume_content(resume_text, job_description)
            
            # Delete temp input file
            if os.path.exists(full_path):
                os.remove(full_path)
                
            # Generate PDF
            temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
            if generate_resume_pdf(optimized_content, temp_pdf.name):
                return FileResponse(
                    open(temp_pdf.name, 'rb'),
                    as_attachment=True,
                    filename="Optimized_Resume.pdf"
                )
            else:
                return Response({
                    "optimized_content": optimized_content,
                    "error": "Failed to generate PDF"
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
