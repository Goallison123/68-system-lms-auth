from typing import cast

from rest_framework import serializers


class AuthCredentialsSerializer(serializers.Serializer):
    unique_id = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate_unique_id(self, value):
        return value.strip().upper()

    def get_validated_input(self) -> dict[str, str]:
        return cast(dict[str, str], super().validated_data)


class CreateClassSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=15)
    starts_at = serializers.DateTimeField()
    ends_at = serializers.DateTimeField()

    def validate(self, attrs):
        if attrs["starts_at"] >= attrs["ends_at"]:
            raise serializers.ValidationError(
                {"ends_at": "The end date and time must be after the start date and time."}
            )
        return attrs