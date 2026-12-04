from datetime import timedelta
from typing import cast

from django.http import HttpResponse
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Class, School, Student, Teacher, User


class AccountWorkflowTests(APITestCase):
    def setUp(self):
        self.api_client = APIClient()
        self.school = School.objects.create(
            name="Example School",
            email="school@example.test",
        )
        self.classroom = Class.objects.create(
            school_id=self.school,
            title="Class 1",
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(hours=1),
        )

    def test_student_admin_add_generates_and_displays_unique_id(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000001",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)

        add_url = reverse("admin:accounts_student_add")
        form_response = cast(HttpResponse, self.api_client.get(add_url))
        self.assertContains(form_response, 'name="school_id"')
        self.assertContains(form_response, 'name="class_id"')

        response = cast(HttpResponse, self.api_client.post(
            add_url,
            {
                "school_id": self.school.pk,
                "class_id": self.classroom.pk,
                "full_name": "A Student",
                "_save": "Save",
            },
        ))

        self.assertEqual(response.status_code, 302)
        student = Student.objects.get(full_name="A Student")
        self.assertRegex(student.unique_id, r"^STD-\d{7}$")
        self.assertContains(
            cast(
                HttpResponse,
                self.api_client.get(reverse("admin:accounts_student_changelist")),
            ),
            student.unique_id,
        )

    def test_user_admin_add_generates_id_and_hashes_password(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000002",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)

        add_form_response = cast(
            HttpResponse,
            self.api_client.get(reverse("admin:accounts_user_add")),
        )
        self.assertContains(add_form_response, 'name="password"')

        response = cast(HttpResponse, self.api_client.post(
            reverse("admin:accounts_user_add"),
            {
                "full_name": "Created Admin",
                "role": "Admin",
                "password": "new-password",
                "is_active": "on",
                "is_staff": "on",
                "is_superuser": "on",
                "_save": "Save",
            },
        ))

        self.assertEqual(response.status_code, 302)
        user = User.objects.get(full_name="Created Admin")
        self.assertRegex(user.unique_id, r"^ADM-\d{7}$")
        self.assertTrue(user.check_password("new-password"))

    def test_teacher_user_admin_add_creates_teacher_profile(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000006",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)

        response = cast(
            HttpResponse,
            self.api_client.post(
                reverse("admin:accounts_user_add"),
                {
                    "full_name": "Created Teacher",
                    "role": "Teacher",
                    "school_id": self.school.pk,
                    "assigned_classes": [self.classroom.pk],
                    "password": "teacher-password",
                    "is_active": "on",
                    "_save": "Save",
                },
            ),
        )

        self.assertEqual(response.status_code, 302)
        user = User.objects.get(full_name="Created Teacher")
        teacher = Teacher.objects.get(unique_id=user.unique_id)
        self.assertEqual(teacher.full_name, user.full_name)
        self.assertEqual(teacher.school_id, self.school)
        self.assertEqual(list(teacher.assigned_classes.all()), [self.classroom])

    def test_student_user_admin_add_creates_student_profile(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000007",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)

        response = cast(
            HttpResponse,
            self.api_client.post(
                reverse("admin:accounts_user_add"),
                {
                    "full_name": "Created Student",
                    "role": "Student",
                    "school_id": self.school.pk,
                    "class_id": self.classroom.pk,
                    "password": "student-password",
                    "is_active": "on",
                    "_save": "Save",
                },
            ),
        )

        self.assertEqual(response.status_code, 302)
        user = User.objects.get(full_name="Created Student")
        student = Student.objects.get(unique_id=user.unique_id)
        self.assertEqual(student.full_name, user.full_name)
        self.assertEqual(student.school_id, self.school)
        self.assertEqual(student.class_id, self.classroom)

    def test_user_admin_rejects_teacher_class_from_another_school(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000008",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)
        other_school = School.objects.create(
            name="Other School",
            email="other@example.test",
        )
        other_classroom = Class.objects.create(
            school_id=other_school,
            title="Other Class",
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(hours=1),
        )

        response = cast(
            HttpResponse,
            self.api_client.post(
                reverse("admin:accounts_user_add"),
                {
                    "full_name": "Invalid Teacher",
                    "role": "Teacher",
                    "school_id": self.school.pk,
                    "assigned_classes": [other_classroom.pk],
                    "password": "teacher-password",
                    "is_active": "on",
                    "_save": "Save",
                },
            ),
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(full_name="Invalid Teacher").exists())

    def test_user_model_persists_and_keeps_generated_id_on_update(self):
        user = User.objects.create_user(
            password="user-password",
            full_name="Created User",
        )
        unique_id = user.unique_id
        self.assertRegex(unique_id, r"^ADM-\d{7}$")

        user.full_name = "Updated User"
        user.save()
        user.refresh_from_db()

        self.assertEqual(user.unique_id, unique_id)
        self.assertTrue(user.check_password("user-password"))

    def test_teacher_admin_add_generates_unique_id(self):
        admin_user = User.objects.create_superuser(
            unique_id="ADM-0000003",
            password="admin-password",
            full_name="Admin User",
        )
        self.api_client.force_login(admin_user)

        add_url = reverse("admin:accounts_teacher_add")
        self.assertContains(
            cast(HttpResponse, self.api_client.get(add_url)),
            'name="school_id"',
        )
        response = cast(
            HttpResponse,
            self.api_client.post(
                add_url,
                {
                    "school_id": self.school.pk,
                    "full_name": "A Teacher",
                    "_save": "Save",
                },
            ),
        )

        self.assertEqual(response.status_code, 302)
        teacher = Teacher.objects.get(full_name="A Teacher")
        self.assertRegex(teacher.unique_id, r"^TCH-\d{7}$")

    def test_student_signup_login_and_class_lookup(self):
        student = Student.objects.create(
            school_id=self.school,
            class_id=self.classroom,
            full_name="A Student",
        )

        signup_response = cast(HttpResponse, self.api_client.post(
            reverse("sign_up"),
            {"unique_id": student.unique_id.lower(), "password": "student-password"},
        ))
        self.assertEqual(signup_response.status_code, 201)
        self.assertEqual(signup_response.json()["unique_id"], student.unique_id)

        user = User.objects.get(unique_id=student.unique_id)
        self.assertEqual(user.full_name, student.full_name)
        self.assertEqual(user.role, "Student")

        login_response = cast(HttpResponse, self.api_client.post(
            reverse("login"),
            {"unique_id": student.unique_id, "password": "student-password"},
        ))
        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(login_response.json()["id"], user.id)

        self.api_client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login_response.json()['access']}"
        )
        classes_response = cast(HttpResponse, self.api_client.get(
            reverse("get_classes", args=[user.id])
        ))
        self.assertEqual(classes_response.status_code, 200)
        self.assertEqual(
            classes_response.json()["classes"],
            [{"id": self.classroom.id, "title": self.classroom.title}],
        )

    def test_teacher_signup_receives_only_assigned_profile_classes(self):
        unassigned_classroom = Class.objects.create(
            school_id=self.school,
            title="Unassigned Class",
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(hours=1),
        )
        other_school = School.objects.create(
            name="Other School",
            email="other@example.test",
        )
        other_classroom = Class.objects.create(
            school_id=other_school,
            title="Other Class",
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(hours=1),
        )
        teacher = Teacher.objects.create(
            school_id=self.school,
            full_name="A Teacher",
        )
        teacher.assigned_classes.add(self.classroom)
        signup_response = cast(HttpResponse, self.api_client.post(
            reverse("sign_up"),
            {"unique_id": teacher.unique_id, "password": "teacher-password"},
        ))
        self.assertEqual(signup_response.status_code, 201)

        user = User.objects.get(unique_id=teacher.unique_id)
        self.api_client.force_authenticate(user=user)
        classes_response = cast(
            HttpResponse,
            self.api_client.get(reverse("get_classes", args=[user.id])),
        )

        self.assertEqual(classes_response.status_code, 200)
        self.assertEqual(
            classes_response.json()["classes"],
            [{"id": self.classroom.id, "title": self.classroom.title}],
        )

    def test_teacher_can_create_class_in_their_school(self):
        teacher = Teacher.objects.create(
            school_id=self.school,
            full_name="A Teacher",
        )
        teacher_user = User.objects.create_user(
            unique_id=teacher.unique_id,
            password="teacher-password",
            full_name=teacher.full_name,
            role="Teacher",
        )
        self.api_client.force_authenticate(user=teacher_user)
        starts_at = timezone.now()
        ends_at = starts_at + timedelta(hours=1)

        response = self.api_client.post(
            reverse("get_classes", args=[teacher_user.id]),
            {
                "title": "New Class",
                "starts_at": starts_at.isoformat(),
                "ends_at": ends_at.isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        classroom = Class.objects.get(id=response.json()["id"])
        self.assertEqual(classroom.school_id, self.school)
        self.assertEqual(classroom.title, "New Class")
        self.assertIn(classroom, teacher.assigned_classes.all())

    def test_non_teacher_cannot_create_class(self):
        student = User.objects.create_user(
            unique_id="STD-0000004",
            password="student-password",
            full_name="Student User",
            role="Student",
        )
        self.api_client.force_authenticate(user=student)

        response = self.api_client.post(
            reverse("get_classes", args=[student.id]),
            {
                "title": "New Class",
                "starts_at": timezone.now().isoformat(),
                "ends_at": (timezone.now() + timedelta(hours=1)).isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(Class.objects.filter(title="New Class").exists())

    def test_class_creation_rejects_invalid_title_and_time_range(self):
        teacher = Teacher.objects.create(
            school_id=self.school,
            full_name="A Teacher",
        )
        teacher_user = User.objects.create_user(
            unique_id=teacher.unique_id,
            password="teacher-password",
            full_name=teacher.full_name,
            role="Teacher",
        )
        self.api_client.force_authenticate(user=teacher_user)
        starts_at = timezone.now()

        response = self.api_client.post(
            reverse("get_classes", args=[teacher_user.id]),
            {
                "title": "Title is too long",
                "starts_at": starts_at.isoformat(),
                "ends_at": (starts_at - timedelta(hours=1)).isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Class.objects.filter(title="Title is too long").exists())

    def test_signup_rejects_unknown_unique_id(self):
        response = cast(HttpResponse, self.api_client.post(
            reverse("sign_up"),
            {"unique_id": "STD-1234567", "password": "student-password"},
        ))

        self.assertEqual(response.status_code, 400)
        self.assertFalse(User.objects.filter(unique_id="STD-1234567").exists())

    def test_refresh_returns_an_access_token(self):
        user = User.objects.create_user(
            unique_id="STD-0000005",
            password="student-password",
            full_name="Student User",
            role="Student",
        )

        response = self.api_client.post(
            reverse("token_refresh"),
            {"refresh": str(RefreshToken.for_user(user))},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json().get("access"), str)
