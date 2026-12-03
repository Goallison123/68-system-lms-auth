from django.contrib.auth.models import BaseUserManager


class SEUserManagar(BaseUserManager):
    def create_user(self, unique_id, password, **extra_fields):
        if not unique_id:
            raise ValueError("Unique User ID is required")
        # I cant use this unique_id = self.normalize-email because this is not an emaik

        user = self.model(unique_id=unique_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, unique_id, password, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        return self.create_user(unique_id, password, **extra_fields)