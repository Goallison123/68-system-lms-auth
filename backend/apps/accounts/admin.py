from django.contrib import admin
from django import forms
from django.db import transaction

from .models import Class, Messages, Questions, School, Student, Teacher, User, View


class TeacherAdminForm(forms.ModelForm):
    class Meta:
        model = Teacher
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        school = None
        if not self.instance._state.adding and self.instance.pk:
            school = self.instance.school_id
        elif "school_id" in self.data:
            school = School.objects.filter(pk=self.data.get("school_id")).first()

        if school:
            self.fields["assigned_classes"].queryset = Class.objects.filter(
                school_id=school
            )
        else:
            self.fields["assigned_classes"].queryset = Class.objects.none()


class UserAdminForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=False)
    school_id = forms.ModelChoiceField(
        queryset=School.objects.all(),
        required=False,
        label="School",
    )
    class_id = forms.ModelChoiceField(
        queryset=Class.objects.all(),
        required=False,
        label="Class",
    )
    assigned_classes = forms.ModelMultipleChoiceField(
        queryset=Class.objects.all(),
        required=False,
        label="Assigned classes",
    )

    class Meta:
        model = User
        fields = (
            "full_name",
            "role",
            "school_id",
            "class_id",
            "assigned_classes",
            "password",
            "is_active",
            "is_staff",
            "is_superuser",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance._state.adding:
            self.fields["password"].required = True
        elif self.instance.pk:
            teacher = Teacher.objects.filter(unique_id=self.instance.unique_id).first()
            student = Student.objects.filter(unique_id=self.instance.unique_id).first()
            if teacher:
                self.initial["school_id"] = teacher.school_id
                self.initial["assigned_classes"] = teacher.assigned_classes.all()
            elif student:
                self.initial["school_id"] = student.school_id
                self.initial["class_id"] = student.class_id

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        school = cleaned_data.get("school_id")
        classroom = cleaned_data.get("class_id")
        assigned_classes = cleaned_data.get("assigned_classes")

        if role == "Teacher":
            if not school:
                self.add_error("school_id", "A school is required for teachers.")
            if school and assigned_classes:
                if assigned_classes.exclude(school_id=school).exists():
                    self.add_error(
                        "assigned_classes",
                        "Assigned classes must belong to the selected school.",
                    )
        elif role == "Student":
            if not school:
                self.add_error("school_id", "A school is required for students.")
            if not classroom:
                self.add_error("class_id", "A class is required for students.")
            elif school and classroom.school_id != school:
                self.add_error("class_id", "The class must belong to the selected school.")
        return cleaned_data

    def save(self, commit=True):
        original_password = self.instance.password
        user = super().save(commit=False)
        password = self.cleaned_data["password"]
        if password:
            user.set_password(password)
        elif user._state.adding:
            user.set_unusable_password()
        else:
            user.password = original_password
        if commit:
            user.save()
        return user


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    form = UserAdminForm
    list_display = ("unique_id", "full_name", "role", "is_staff")
    readonly_fields = ("unique_id",)
    fields = (
        "full_name",
        "role",
        "school_id",
        "class_id",
        "assigned_classes",
        "password",
        "unique_id",
        "is_active",
        "is_staff",
        "is_superuser",
    )

    @transaction.atomic
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        school = form.cleaned_data["school_id"]

        if obj.role == "Teacher":
            teacher, _ = Teacher.objects.get_or_create(
                unique_id=obj.unique_id,
                defaults={"school_id": school, "full_name": obj.full_name},
            )
            teacher.school_id = school
            teacher.full_name = obj.full_name
            teacher.save()
            teacher.assigned_classes.set(form.cleaned_data["assigned_classes"])
        elif obj.role == "Student":
            student, _ = Student.objects.get_or_create(
                unique_id=obj.unique_id,
                defaults={
                    "school_id": school,
                    "class_id": form.cleaned_data["class_id"],
                    "full_name": obj.full_name,
                },
            )
            student.school_id = school
            student.class_id = form.cleaned_data["class_id"]
            student.full_name = obj.full_name
            student.save()


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("unique_id", "full_name", "school_id", "class_id", "created_at")
    readonly_fields = ("unique_id",)


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    form = TeacherAdminForm
    list_display = ("unique_id", "full_name", "school_id", "created_at")
    filter_horizontal = ("assigned_classes",)
    readonly_fields = ("unique_id",)


admin.site.register(Messages)
admin.site.register(View)
admin.site.register(School)
admin.site.register(Class)
admin.site.register(Questions)