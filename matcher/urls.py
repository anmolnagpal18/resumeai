from django.urls import path
from .views import ResumeMatchView, ResumeOptimizeView

urlpatterns = [
    path('match/', ResumeMatchView.as_view(), name='resume-match'),
    path('optimize/', ResumeOptimizeView.as_view(), name='resume-optimize'),
]
