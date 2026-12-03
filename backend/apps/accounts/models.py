from django.contrib.auth.models import AbstractUser
from django.db import models

from ..utils.utils import GENERATEID, generate_uuid_string
from .manage import SEUserManager
"""
Here is the school details which I proposed to later put them in a different app.

Seems Like my way of putting teacher | student in the user foreign key isnt working. therefore, I am going to make it a duplicate.

I am instead going to get the unique id from user - provided on registration and this other details should be filled in on onboarding.

"""

class School(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
    name = models.CharField(max_length=18)
    email = models.EmailField()
    created_at = models.TimeField(auto_now_add=True)


class Class(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     school_id = models.ForeignKey(School, verbose_name=("School"), on_delete=models.CASCADE)
     title = models.CharField(max_length=15)
     starts_at = models.DateTimeField()
     ends_at = models.DateTimeField()
     created_at = models.DateTimeField(auto_now_add=True)

class Teacher(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
    school_id = models.ForeignKey(School, on_delete=models.CASCADE)
    unique_id = models.CharField(max_length=15, unique=True, editable=False, blank=True)
    full_name = models.CharField(max_length=20)
    assigned_classes = models.ManyToManyField(
        Class,
        blank=True,
        related_name="assigned_teachers",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def classes(self):
        return self.assigned_classes

    def save(self, *args, **kwargs):
        if not self.unique_id:
            while True:
                unique_id = GENERATEID(role="teacher").generate_id()
                if not Teacher.objects.filter(unique_id=unique_id).exists():
                    self.unique_id = unique_id
                    break
        super().save(*args, **kwargs)


class Student(models.Model):
    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
    school_id = models.ForeignKey(School, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=20)
    unique_id = models.CharField(max_length=15, unique=True, editable=False, blank=True)
    class_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.unique_id:
            while True:
                unique_id = GENERATEID(role="student").generate_id()
                if not Student.objects.filter(unique_id=unique_id).exists():
                    self.unique_id = unique_id
                    break
        super().save(*args, **kwargs)

"""
Now comes the actual user accounts in a shared table referencing the above models so that students can get the student role and teachers, the teachers role
"""

class User(AbstractUser):
    ROLE_CHOICES = [("Teacher", "teacher"), ("Student", "student"), ("Admin", "admin")]

    username = None
    id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
    full_name = models.CharField(max_length=20)
    unique_id = models.CharField(max_length=15, unique=True, blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="Admin")

    def save(self, *args, **kwargs):
        if not self.unique_id:
            while True:
                unique_id = GENERATEID(role=self.role).generate_id()
                if not User.objects.filter(unique_id=unique_id).exists():
                    self.unique_id = unique_id
                    break
        super().save(*args, **kwargs)

    USERNAME_FIELD = "unique_id"
    REQUIRED_FIELDS = ["full_name"]

    objects: SEUserManager = SEUserManager()

    """ The unique field is a foreign key. it comes from the teachers or students models. if its in teachers table,
        then, it means the user is a teacher and so the role becomes teacher.
        The Role_choices above are not yet used.

        on creating a user therefore, we must ask to check their role.
        A user should be inserted first in teacher or student table and then a user account in users table is created too.

    if unique_id in Teacher:
        role = models.CharField(max_length=20, choices="teacher")
    elif unique_id in Student:
        role = models.CharField(max_length=20, choices="student")
    else:
        role = models.CharField(max_length=20, choices="admin")

    """


class Like(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     user_id = models.ForeignKey(Student, verbose_name=("user"), on_delete=models.CASCADE)
     class_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
     created_at = models.DateTimeField(auto_now_add=True)


class Notes(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     user_id = models.ForeignKey(User, verbose_name=("user"), on_delete=models.CASCADE)
     class_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
     text = models.TextField()
     created_at = models.DateTimeField(auto_now_add=True)


class Messages(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     user_id = models.ForeignKey(User, verbose_name=("user"), on_delete=models.CASCADE)
     clas_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
     message = models.TextField()
     created_at = models.DateTimeField(auto_now_add=True)

class Replies(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     message_id = models.ForeignKey(Messages, verbose_name=("message"), on_delete=models.CASCADE)
     sender_id = models.ForeignKey(User, verbose_name=("user"), on_delete=models.CASCADE)
     message = models.TextField()
     created_at = models.DateTimeField(auto_now_add=True)


class Questions(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     class_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
     user_id = models.ForeignKey(User, verbose_name=("user"), on_delete=models.CASCADE)
     posted_at = models.DateTimeField(auto_now=True)
     presentation_time = models.DurationField()


class Help(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     user_id = models.ForeignKey(User, verbose_name=("teacher"), on_delete=models.CASCADE)
     message = models.TextField()
     created_at = models.DateTimeField(auto_now_add=True)


class View(models.Model):
     id = models.CharField(max_length=36, primary_key=True, default=generate_uuid_string, editable=False)
     class_id = models.ForeignKey(Class, verbose_name=("class"), on_delete=models.CASCADE)
     user_id = models.ForeignKey(User, verbose_name=("user"), on_delete=models.CASCADE)
     created_at = models.DateTimeField(auto_now_add=True)

"""

I think this engagement things should be of the frontend

class Engagement(models.Model):
     id = models.CharField(primary_key=True, default=uuid.uuid4, editable=False)
     class_id = models.ForeignKey(Class, verbose_name=_("class"), on_delete=models.CASCADE)
     views = models.
     created_at = models.DateTimeField(auto_now_add=True)
"""