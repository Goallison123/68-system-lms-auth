from typing import cast

from rest_framework import serializers


class InputSerializer(serializers.Serializer):
    unique_id = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate_unique_id(self, value):
        return value.strip().upper()

    def get_validated_input(self) -> dict[str, str]:
        return cast(dict[str, str], super().validated_data)
    