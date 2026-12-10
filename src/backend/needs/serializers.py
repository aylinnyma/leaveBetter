import os
from rest_framework import serializers
from .models import AidCommitment, AidNeed, ModerationLog, Notification

_ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.pdf'}
_MAX_EVIDENCE_BYTES = 5 * 1024 * 1024


class AidNeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidNeed
        fields = [
            'id', 'title', 'description', 'category', 'urgency',
            'status', 'latitude', 'longitude', 'evidence',
            'is_flagged', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'status', 'is_flagged', 'created_at', 'updated_at']

    def validate_latitude(self, value):
        if not -90 <= value <= 90:
            raise serializers.ValidationError('Latitude must be between -90 and 90.')
        return value

    def validate_longitude(self, value):
        if not -180 <= value <= 180:
            raise serializers.ValidationError('Longitude must be between -180 and 180.')
        return value

    def validate_evidence(self, value):
        if value is None:
            return value
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in _ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                'Only JPG, PNG, and PDF files are accepted as evidence.'
            )
        if value.size > _MAX_EVIDENCE_BYTES:
            raise serializers.ValidationError('Evidence file must not exceed 5 MB.')
        return value


class AidNeedMapSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidNeed
        fields = [
            'id', 'title', 'description', 'category', 'urgency',
            'status', 'latitude', 'longitude', 'is_flagged',
        ]


class AidCommitmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidCommitment
        fields = ['id', 'status', 'contributions', 'message', 'contact', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']


class AidCommitmentDetailSerializer(serializers.ModelSerializer):
    volunteer_username = serializers.CharField(source='volunteer.username', read_only=True)

    class Meta:
        model = AidCommitment
        fields = ['id', 'volunteer_username', 'status', 'contributions', 'message', 'contact', 'created_at']


class ModerationLogSerializer(serializers.ModelSerializer):
    moderator_username = serializers.CharField(source='moderator.username', read_only=True)

    class Meta:
        model = ModerationLog
        fields = ['id', 'moderator_username', 'decision', 'reason', 'logged_at']


class AidNeedDetailSerializer(serializers.ModelSerializer):
    commitments = AidCommitmentDetailSerializer(many=True, read_only=True)
    moderation_logs = ModerationLogSerializer(many=True, read_only=True)
    reporter_username = serializers.CharField(source='reporter.username', read_only=True)

    class Meta:
        model = AidNeed
        fields = [
            'id', 'title', 'description', 'category', 'urgency',
            'status', 'latitude', 'longitude', 'evidence', 'is_flagged',
            'created_at', 'updated_at', 'reporter_username',
            'commitments', 'moderation_logs',
        ]


_ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.pdf'}
_MAX_EVIDENCE_BYTES = 5 * 1024 * 1024


class AidNeedSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidNeed
        fields = [
            'id', 'title', 'description', 'category', 'urgency',
            'status', 'latitude', 'longitude', 'evidence',
            'is_flagged', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'status', 'is_flagged', 'created_at', 'updated_at']

    def validate_latitude(self, value):
        if not -90 <= value <= 90:
            raise serializers.ValidationError('Latitude must be between -90 and 90.')
        return value

    def validate_longitude(self, value):
        if not -180 <= value <= 180:
            raise serializers.ValidationError('Longitude must be between -180 and 180.')
        return value

    def validate_evidence(self, value):
        if value is None:
            return value
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in _ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                'Only JPG, PNG, and PDF files are accepted as evidence.'
            )
        if value.size > _MAX_EVIDENCE_BYTES:
            raise serializers.ValidationError('Evidence file must not exceed 5 MB.')
        return value


class AidNeedMapSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidNeed
        fields = [
            'id', 'title', 'category', 'urgency',
            'status', 'latitude', 'longitude', 'is_flagged',
        ]


class AidCommitmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = AidCommitment
        fields = ['id', 'status', 'contributions', 'message', 'contact', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']


class MyCommitmentSerializer(serializers.ModelSerializer):
    need_id = serializers.IntegerField(source='need.id', read_only=True)
    need_title = serializers.CharField(source='need.title', read_only=True)
    need_status = serializers.CharField(source='need.status', read_only=True)

    class Meta:
        model = AidCommitment
        fields = [
            'id', 'need_id', 'need_title', 'need_status',
            'status', 'contributions', 'message', 'contact', 'created_at',
        ]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'need', 'message', 'is_read', 'created_at']
