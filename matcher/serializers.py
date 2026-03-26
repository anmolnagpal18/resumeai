from rest_framework import serializers

class ResumeUploadSerializer(serializers.Serializer):
    resume_file = serializers.FileField()
    job_description = serializers.CharField()
