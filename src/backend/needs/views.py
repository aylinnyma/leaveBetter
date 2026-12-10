from math import asin, cos, radians, sin, sqrt

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import AidCommitment, AidNeed, Flag, ModerationLog, Notification
from .serializers import (
    AidCommitmentSerializer, AidNeedDetailSerializer, AidNeedMapSerializer,
    AidNeedSerializer, MyCommitmentSerializer, NotificationSerializer,
)

ACTIVE_STATUSES = [AidNeed.Status.VERIFIED, AidNeed.Status.IN_PROGRESS]


def notify(user, message, need=None):
    Notification.objects.create(recipient=user, need=need, message=message)


def haversine_km(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * asin(sqrt(a))


class IsModerator(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'profile') and
            request.user.profile.is_moderator
        )


class SubmitAidNeedView(generics.CreateAPIView):
    serializer_class = AidNeedSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        need = serializer.save(reporter=request.user)
        notify(
            request.user,
            f'Your need "{need.title}" was received and is waiting for moderation.',
            need,
        )
        return Response(
            {
                'message': 'Your aid need has been submitted and is waiting for moderation.',
                'need': AidNeedSerializer(need).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MapNeedsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        needs = AidNeed.objects.filter(status__in=ACTIVE_STATUSES)

        category = request.query_params.get('category')
        urgency = request.query_params.get('urgency')
        q = request.query_params.get('q')

        if category:
            needs = needs.filter(category=category)
        if urgency:
            needs = needs.filter(urgency=urgency)
        if q:
            needs = needs.filter(title__icontains=q) | needs.filter(description__icontains=q)

        lat, lng, radius = (request.query_params.get(k) for k in ('lat', 'lng', 'radius_km'))
        if lat and lng and radius:
            try:
                lat, lng, radius = float(lat), float(lng), float(radius)
            except ValueError:
                return Response(
                    {'detail': 'lat, lng and radius_km must be numbers.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            needs = [
                n for n in needs
                if haversine_km(lat, lng, n.latitude, n.longitude) <= radius
            ]

        serializer = AidNeedMapSerializer(needs, many=True)
        return Response(serializer.data)


class NeedDetailView(APIView):
    """Public detail of a need that is currently visible on the map."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        try:
            need = AidNeed.objects.get(pk=pk, status__in=ACTIVE_STATUSES)
        except AidNeed.DoesNotExist:
            return Response(
                {'detail': 'This need is no longer available.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(AidNeedMapSerializer(need).data)


class PendingNeedsView(APIView):
    permission_classes = [IsModerator]

    def get(self, request):
        needs = AidNeed.objects.filter(status=AidNeed.Status.PENDING_REVIEW)
        serializer = AidNeedSerializer(needs, many=True)
        return Response(serializer.data)


class ApproveNeedView(APIView):
    permission_classes = [IsModerator]

    def post(self, request, pk):
        try:
            need = AidNeed.objects.get(pk=pk)
        except AidNeed.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if need.status != AidNeed.Status.PENDING_REVIEW:
            return Response(
                {'detail': 'This need has already been processed.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        need.status = AidNeed.Status.VERIFIED
        need.save()
        ModerationLog.objects.create(
            need=need,
            moderator=request.user,
            decision=ModerationLog.Decision.APPROVED,
        )
        notify(need.reporter, f'Your need "{need.title}" was approved and is now on the map.', need)
        return Response({'detail': 'Need approved.', 'need': AidNeedSerializer(need).data})


class RejectNeedView(APIView):
    permission_classes = [IsModerator]

    def post(self, request, pk):
        try:
            need = AidNeed.objects.get(pk=pk)
        except AidNeed.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        reason = (request.data.get('reason') or '').strip()
        if not reason:
            return Response(
                {'detail': 'A rejection reason is required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if need.status != AidNeed.Status.PENDING_REVIEW:
            return Response(
                {'detail': 'This need has already been processed.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        need.status = AidNeed.Status.REJECTED
        need.save()
        ModerationLog.objects.create(
            need=need,
            moderator=request.user,
            decision=ModerationLog.Decision.REJECTED,
            reason=reason,
        )
        notify(need.reporter, f'Your need "{need.title}" was rejected. Reason: {reason}', need)
        return Response({'detail': 'Need rejected.', 'need': AidNeedSerializer(need).data})


class CommitToNeedView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            need = AidNeed.objects.get(pk=pk)
        except AidNeed.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if need.reporter == request.user:
            return Response(
                {'detail': 'You cannot offer aid on your own need.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        if need.status not in ACTIVE_STATUSES:
            return Response(
                {'detail': 'This need is no longer available.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = AidCommitmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        commitment = serializer.save(need=need, volunteer=request.user)

        if need.status == AidNeed.Status.VERIFIED:
            need.status = AidNeed.Status.IN_PROGRESS
            need.save()

        notify(
            need.reporter,
            f'{request.user.username} offered aid for your need "{need.title}".',
            need,
        )
        return Response(AidCommitmentSerializer(commitment).data, status=status.HTTP_201_CREATED)


class FlagNeedView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        try:
            need = AidNeed.objects.get(pk=pk)
        except AidNeed.DoesNotExist:
            return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)

        if need.status not in ACTIVE_STATUSES:
            return Response(
                {'detail': 'This need is no longer available.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if need.reporter == request.user:
            return Response(
                {'detail': 'You cannot flag your own need.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        reason = (request.data.get('reason') or '').strip()
        if not reason:
            return Response(
                {'detail': 'A reason is required.'}, status=status.HTTP_400_BAD_REQUEST
            )
        if Flag.objects.filter(need=need, reporter=request.user).exists():
            return Response(
                {'detail': 'You have already flagged this need.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        Flag.objects.create(need=need, reporter=request.user, reason=reason)
        need.is_flagged = True
        need.save()
        return Response({'detail': 'Need flagged. It is now marked as under review.'},
                        status=status.HTTP_201_CREATED)


class MyCommitmentsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        commitments = (
            AidCommitment.objects.filter(volunteer=request.user)
            .select_related('need').order_by('-created_at')
        )
        return Response(MyCommitmentSerializer(commitments, many=True).data)


class NotificationListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        notes = Notification.objects.filter(recipient=request.user)[:50]
        unread = Notification.objects.filter(recipient=request.user, is_read=False).count()
        return Response({'unread': unread, 'results': NotificationSerializer(notes, many=True).data})


class NotificationMarkReadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
        return Response({'detail': 'All notifications marked as read.'})


class MyNeedsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        needs = AidNeed.objects.filter(reporter=request.user).order_by('-created_at')
        serializer = AidNeedDetailSerializer(needs, many=True, context={'request': request})
        return Response(serializer.data)


class NeedHistoryView(APIView):
    permission_classes = [IsModerator]

    def get(self, request):
        needs = AidNeed.objects.exclude(
            status=AidNeed.Status.PENDING_REVIEW
        ).order_by('-updated_at')
        serializer = AidNeedDetailSerializer(needs, many=True, context={'request': request})
        return Response(serializer.data)
