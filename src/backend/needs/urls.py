from django.urls import path
from .views import (
    ApproveNeedView, CommitToNeedView, FlagNeedView, MapNeedsView,
    MyCommitmentsView, MyNeedsView, NeedDetailView, NeedHistoryView,
    NotificationListView, NotificationMarkReadView, PendingNeedsView,
    RejectNeedView, SubmitAidNeedView,
)

urlpatterns = [
    path('needs/', SubmitAidNeedView.as_view(), name='submit-need'),
    path('needs/map/', MapNeedsView.as_view(), name='map-needs'),
    path('needs/pending/', PendingNeedsView.as_view(), name='pending-needs'),
    path('needs/my/', MyNeedsView.as_view(), name='my-needs'),
    path('needs/history/', NeedHistoryView.as_view(), name='need-history'),
    path('needs/<int:pk>/', NeedDetailView.as_view(), name='need-detail'),
    path('needs/<int:pk>/flag/', FlagNeedView.as_view(), name='flag-need'),
    path('commitments/my/', MyCommitmentsView.as_view(), name='my-commitments'),
    path('notifications/', NotificationListView.as_view(), name='notifications'),
    path('notifications/read/', NotificationMarkReadView.as_view(), name='notifications-read'),
    path('needs/<int:pk>/approve/', ApproveNeedView.as_view(), name='approve-need'),
    path('needs/<int:pk>/reject/', RejectNeedView.as_view(), name='reject-need'),
    path('needs/<int:pk>/commit/', CommitToNeedView.as_view(), name='commit-need'),
]
