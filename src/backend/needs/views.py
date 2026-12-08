from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import AidCommitment, AidNeed, ModerationLog
from .serializers import AidCommitmentSerializer, AidNeedSerializer, AidNeedMapSerializer, AidNeedDetailSerializer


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
        active_statuses = [AidNeed.Status.VERIFIED, AidNeed.Status.IN_PROGRESS]
        needs = AidNeed.objects.filter(status__in=active_statuses)

        category = request.query_params.get('category')
        urgency = request.query_params.get('urgency')
        q = request.query_params.get('q')

        if category:
            needs = needs.filter(category=category)
        if urgency:
            needs = needs.filter(urgency=urgency)
        if q:
            needs = needs.filter(title__icontains=q) | needs.filter(description__icontains=q)

        serializer = AidNeedMapSerializer(needs, many=True)
        return Response(serializer.data)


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

        active_statuses = [AidNeed.Status.VERIFIED, AidNeed.Status.IN_PROGRESS]
        if need.status not in active_statuses:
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

        return Response(AidCommitmentSerializer(commitment).data, status=status.HTTP_201_CREATED)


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
