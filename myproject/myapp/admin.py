from django.contrib import admin

from .models import *


admin.site.site_header = 'Администрирование базы данных пациентов'
admin.site.site_title = 'База данных пациентов'
admin.site.index_title = 'Панель управления программным модулем'


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'last_name', 'first_name', 'middle_name', 'position', 'department', 'phone')
    list_filter = ('department', 'position')
    search_fields = ('last_name', 'first_name', 'middle_name', 'phone')


@admin.register(SystemUser)
class SystemUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'login', 'role', 'employee', 'is_active')
    list_filter = ('role', 'is_active')
    search_fields = ('login', 'employee__last_name', 'employee__first_name')


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('id', 'last_name', 'first_name', 'middle_name', 'birth_date', 'gender', 'created_at')
    list_filter = ('gender', 'created_at')
    search_fields = ('last_name', 'first_name', 'middle_name')
    date_hierarchy = 'created_at'


@admin.register(PatientPassport)
class PatientPassportAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'passport_series', 'passport_number', 'issued_by', 'issue_date', 'department_code')
    search_fields = ('patient__last_name', 'patient__first_name', 'passport_series', 'passport_number')


@admin.register(PatientContact)
class PatientContactAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'phone', 'email', 'address', 'registration_address')
    search_fields = ('patient__last_name', 'patient__first_name', 'phone', 'email', 'address')


@admin.register(Appeal)
class AppealAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'employee', 'appeal_date', 'status')
    list_filter = ('status', 'appeal_date', 'employee')
    search_fields = ('patient__last_name', 'patient__first_name', 'reason')
    date_hierarchy = 'appeal_date'


@admin.register(MedicalService)
class MedicalServiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'price', 'description')
    search_fields = ('name',)


@admin.register(ProvidedService)
class ProvidedServiceAdmin(admin.ModelAdmin):
    list_display = ('id', 'appeal', 'service', 'employee', 'service_date', 'quantity')
    list_filter = ('service', 'employee', 'service_date')
    search_fields = ('appeal__patient__last_name', 'appeal__patient__first_name', 'service__name')
    date_hierarchy = 'service_date'