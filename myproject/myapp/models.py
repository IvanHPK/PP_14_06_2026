from django.db import models


class Role(models.Model):
    name = models.CharField(
        max_length=100,
    )

    description = models.TextField(
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.name


class Department(models.Model):
    name = models.CharField(
        max_length=150,
    )

    description = models.TextField(
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.name


class Employee(models.Model):
    last_name = models.CharField(
        max_length=100,
    )

    first_name = models.CharField(
        max_length=100,
    )

    middle_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )

    position = models.CharField(
        max_length=150,
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
        null=True,
    )

    def __str__(self):
        return f'{self.last_name} {self.first_name}'


class SystemUser(models.Model):
    login = models.CharField(
        max_length=100,
        unique=True,
    )

    password = models.CharField(
        max_length=255,
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
    )

    is_active = models.BooleanField(
        default=True,
    )

    def __str__(self):
        return self.login


class Patient(models.Model):
    last_name = models.CharField(
        max_length=100,
    )

    first_name = models.CharField(
        max_length=100,
    )

    middle_name = models.CharField(
        max_length=100,
        blank=True,
        null=True,
    )

    birth_date = models.DateField()

    gender = models.CharField(
        max_length=20,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    def __str__(self):
        return f'{self.last_name} {self.first_name} {self.middle_name or ""}'


class PatientPassport(models.Model):
    patient = models.OneToOneField(
        Patient,
        on_delete=models.CASCADE,
    )

    passport_series = models.CharField(
        max_length=10,
    )

    passport_number = models.CharField(
        max_length=20,
    )

    issued_by = models.CharField(
        max_length=255,
    )

    issue_date = models.DateField()

    department_code = models.CharField(
        max_length=20,
        blank=True,
        null=True,
    )

    def __str__(self):
        return f'{self.passport_series} {self.passport_number}'


class PatientContact(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
    )

    phone = models.CharField(
        max_length=30,
    )

    email = models.EmailField(
        blank=True,
        null=True,
    )

    address = models.CharField(
        max_length=255,
    )

    registration_address = models.CharField(
        max_length=255,
        blank=True,
        null=True,
    )

    contact_person = models.CharField(
        max_length=150,
        blank=True,
        null=True,
    )

    contact_person_phone = models.CharField(
        max_length=30,
        blank=True,
        null=True,
    )

    def __str__(self):
        return self.phone


class Appeal(models.Model):
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    appeal_date = models.DateField()

    reason = models.TextField()

    status = models.CharField(
        max_length=50,
    )

    def __str__(self):
        return f'Обращение №{self.id}'


class MedicalService(models.Model):
    name = models.CharField(
        max_length=150,
    )

    description = models.TextField(
        blank=True,
        null=True,
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    def __str__(self):
        return self.name


class ProvidedService(models.Model):
    appeal = models.ForeignKey(
        Appeal,
        on_delete=models.CASCADE,
    )

    service = models.ForeignKey(
        MedicalService,
        on_delete=models.PROTECT,
    )

    employee = models.ForeignKey(
        Employee,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    service_date = models.DateField()

    quantity = models.PositiveIntegerField()

    comment = models.TextField(
        blank=True,
        null=True,
    )

    def __str__(self):
        return f'{self.service.name} — обращение №{self.appeal.id}'