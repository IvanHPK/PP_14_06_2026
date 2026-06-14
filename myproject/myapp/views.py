from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q

from .models import (
    Role,
    Department,
    Employee,
    SystemUser,
    Patient,
    PatientPassport,
    PatientContact,
    Appeal,
    MedicalService,
    ProvidedService,
)


def check_auth(request):
    return request.session.get('user_id')


def user_context(request):
    return {
        'user_login': request.session.get('user_login'),
        'user_role': request.session.get('user_role'),
        'is_admin': request.session.get('user_role') == 'Администратор системы',
        'is_medical': request.session.get('user_role') == 'Медицинский персонал',
        'is_manager': request.session.get('user_role') == 'Руководство учреждения',
    }


def is_admin(request):
    return request.session.get('user_role') == 'Администратор системы'


def is_medical_or_admin(request):
    return request.session.get('user_role') in [
        'Медицинский персонал',
        'Администратор системы',
    ]


def login_view(request):
    error = ''

    if request.method == 'POST':
        login = request.POST.get('login')
        password = request.POST.get('password')

        user = SystemUser.objects.filter(
            login=login,
            password=password,
            is_active=True
        ).first()

        if user:
            request.session['user_id'] = user.id
            request.session['user_login'] = user.login
            request.session['user_role'] = user.role.name
            return redirect('index')

        error = 'Неверный логин или пароль'

    return render(request, 'myapp/login.html', {
        'error': error
    })


def logout_view(request):
    request.session.flush()
    return redirect('login')


def index(request):
    if not check_auth(request):
        return redirect('login')

    context = {
        'patients_count': Patient.objects.count(),
        'appeals_count': Appeal.objects.count(),
        'services_count': MedicalService.objects.count(),
        'provided_services_count': ProvidedService.objects.count(),
        'employees_count': Employee.objects.count(),
        'users_count': SystemUser.objects.count(),
    }

    context.update(user_context(request))

    return render(request, 'myapp/index.html', context)


def patients_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_medical_or_admin(request):
        return redirect('index')

    patients = Patient.objects.all()

    search = request.GET.get('search', '')
    gender_filter = request.GET.get('gender', '')
    birth_from = request.GET.get('birth_from', '')
    birth_to = request.GET.get('birth_to', '')
    sort = request.GET.get('sort', '')

    if search:
        words = search.split()

        for word in words:
            patients = patients.filter(
                Q(last_name__icontains=word) |
                Q(first_name__icontains=word) |
                Q(middle_name__icontains=word)
            )

    if gender_filter:
        patients = patients.filter(gender=gender_filter)

    if birth_from:
        patients = patients.filter(birth_date__gte=birth_from)

    if birth_to:
        patients = patients.filter(birth_date__lte=birth_to)

    if sort == 'fio_asc':
        patients = patients.order_by('last_name', 'first_name', 'middle_name')
    elif sort == 'fio_desc':
        patients = patients.order_by('-last_name', '-first_name', '-middle_name')
    elif sort == 'birth_asc':
        patients = patients.order_by('birth_date')
    elif sort == 'birth_desc':
        patients = patients.order_by('-birth_date')
    elif sort == 'newest':
        patients = patients.order_by('-created_at')
    elif sort == 'oldest':
        patients = patients.order_by('created_at')
    else:
        patients = patients.order_by('id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            patient = Patient.objects.create(
                last_name=request.POST.get('last_name'),
                first_name=request.POST.get('first_name'),
                middle_name=request.POST.get('middle_name'),
                birth_date=request.POST.get('birth_date'),
                gender=request.POST.get('gender'),
            )

            PatientPassport.objects.create(
                patient=patient,
                passport_series=request.POST.get('passport_series'),
                passport_number=request.POST.get('passport_number'),
                issued_by=request.POST.get('issued_by'),
                issue_date=request.POST.get('issue_date'),
                department_code=request.POST.get('department_code'),
            )

            PatientContact.objects.create(
                patient=patient,
                phone=request.POST.get('phone'),
                email=request.POST.get('email'),
                address=request.POST.get('address'),
                registration_address=request.POST.get('registration_address'),
                contact_person=request.POST.get('contact_person'),
                contact_person_phone=request.POST.get('contact_person_phone'),
            )

        elif action == 'update':
            patient = get_object_or_404(Patient, id=request.POST.get('patient_id'))

            patient.last_name = request.POST.get('last_name')
            patient.first_name = request.POST.get('first_name')
            patient.middle_name = request.POST.get('middle_name')
            patient.birth_date = request.POST.get('birth_date')
            patient.gender = request.POST.get('gender')
            patient.save()

            passport = PatientPassport.objects.filter(patient=patient).first()

            if passport:
                passport.passport_series = request.POST.get('passport_series')
                passport.passport_number = request.POST.get('passport_number')
                passport.issued_by = request.POST.get('issued_by')
                passport.issue_date = request.POST.get('issue_date')
                passport.department_code = request.POST.get('department_code')
                passport.save()
            else:
                PatientPassport.objects.create(
                    patient=patient,
                    passport_series=request.POST.get('passport_series'),
                    passport_number=request.POST.get('passport_number'),
                    issued_by=request.POST.get('issued_by'),
                    issue_date=request.POST.get('issue_date'),
                    department_code=request.POST.get('department_code'),
                )

            contact = PatientContact.objects.filter(patient=patient).first()

            if contact:
                contact.phone = request.POST.get('phone')
                contact.email = request.POST.get('email')
                contact.address = request.POST.get('address')
                contact.registration_address = request.POST.get('registration_address')
                contact.contact_person = request.POST.get('contact_person')
                contact.contact_person_phone = request.POST.get('contact_person_phone')
                contact.save()
            else:
                PatientContact.objects.create(
                    patient=patient,
                    phone=request.POST.get('phone'),
                    email=request.POST.get('email'),
                    address=request.POST.get('address'),
                    registration_address=request.POST.get('registration_address'),
                    contact_person=request.POST.get('contact_person'),
                    contact_person_phone=request.POST.get('contact_person_phone'),
                )

        elif action == 'delete':
            Patient.objects.filter(id=request.POST.get('patient_id')).delete()

        return redirect('patients_data')

    context = {
        'patients': patients,
        'search': search,
        'gender_filter': gender_filter,
        'birth_from': birth_from,
        'birth_to': birth_to,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/patients_data.html', context)


def appeals_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_medical_or_admin(request):
        return redirect('index')

    appeals = Appeal.objects.select_related('patient', 'employee').all()
    patients = Patient.objects.all().order_by('last_name')
    employees = Employee.objects.all().order_by('last_name')

    search = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    sort = request.GET.get('sort', '')

    if search:
        words = search.split()

        for word in words:
            appeals = appeals.filter(
                Q(patient__last_name__icontains=word) |
                Q(patient__first_name__icontains=word) |
                Q(patient__middle_name__icontains=word) |
                Q(employee__last_name__icontains=word) |
                Q(employee__first_name__icontains=word) |
                Q(employee__middle_name__icontains=word) |
                Q(reason__icontains=word)
            )

    if status_filter:
        appeals = appeals.filter(status=status_filter)

    if date_from:
        appeals = appeals.filter(appeal_date__gte=date_from)

    if date_to:
        appeals = appeals.filter(appeal_date__lte=date_to)

    if sort == 'date_asc':
        appeals = appeals.order_by('appeal_date')
    elif sort == 'date_desc':
        appeals = appeals.order_by('-appeal_date')
    elif sort == 'patient_asc':
        appeals = appeals.order_by('patient__last_name', 'patient__first_name')
    elif sort == 'patient_desc':
        appeals = appeals.order_by('-patient__last_name', '-patient__first_name')
    elif sort == 'status_asc':
        appeals = appeals.order_by('status')
    else:
        appeals = appeals.order_by('-id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            Appeal.objects.create(
                patient=get_object_or_404(Patient, id=request.POST.get('patient_id')),
                employee=get_object_or_404(Employee, id=request.POST.get('employee_id')),
                appeal_date=request.POST.get('appeal_date'),
                reason=request.POST.get('reason'),
                status=request.POST.get('status'),
            )

        elif action == 'update':
            appeal = get_object_or_404(Appeal, id=request.POST.get('appeal_id'))

            appeal.patient = get_object_or_404(Patient, id=request.POST.get('patient_id'))
            appeal.employee = get_object_or_404(Employee, id=request.POST.get('employee_id'))
            appeal.appeal_date = request.POST.get('appeal_date')
            appeal.reason = request.POST.get('reason')
            appeal.status = request.POST.get('status')
            appeal.save()

        elif action == 'delete':
            Appeal.objects.filter(id=request.POST.get('appeal_id')).delete()

        return redirect('appeals_data')

    context = {
        'appeals': appeals,
        'patients': patients,
        'employees': employees,
        'search': search,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/appeals_data.html', context)


def services_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_admin(request):
        return redirect('index')

    services = MedicalService.objects.all()

    search = request.GET.get('search', '')
    price_from = request.GET.get('price_from', '')
    price_to = request.GET.get('price_to', '')
    sort = request.GET.get('sort', '')

    if search:
        services = services.filter(
            Q(name__icontains=search) |
            Q(description__icontains=search)
        )

    if price_from:
        services = services.filter(price__gte=price_from)

    if price_to:
        services = services.filter(price__lte=price_to)

    if sort == 'name_asc':
        services = services.order_by('name')
    elif sort == 'name_desc':
        services = services.order_by('-name')
    elif sort == 'price_asc':
        services = services.order_by('price')
    elif sort == 'price_desc':
        services = services.order_by('-price')
    else:
        services = services.order_by('id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            MedicalService.objects.create(
                name=request.POST.get('name'),
                description=request.POST.get('description'),
                price=request.POST.get('price'),
            )

        elif action == 'update':
            service = get_object_or_404(MedicalService, id=request.POST.get('service_id'))

            service.name = request.POST.get('name')
            service.description = request.POST.get('description')
            service.price = request.POST.get('price')
            service.save()

        elif action == 'delete':
            MedicalService.objects.filter(id=request.POST.get('service_id')).delete()

        return redirect('services_data')

    context = {
        'services': services,
        'search': search,
        'price_from': price_from,
        'price_to': price_to,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/services_data.html', context)


def provided_services_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_medical_or_admin(request):
        return redirect('index')

    provided_services = ProvidedService.objects.select_related(
        'appeal',
        'service',
        'employee',
        'appeal__patient',
    ).all()

    appeals = Appeal.objects.select_related('patient').all().order_by('-id')
    services = MedicalService.objects.all().order_by('name')
    employees = Employee.objects.all().order_by('last_name')

    search = request.GET.get('search', '')
    service_filter = request.GET.get('service', '')
    employee_filter = request.GET.get('employee', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')
    sort = request.GET.get('sort', '')

    if search:
        words = search.split()

        for word in words:
            provided_services = provided_services.filter(
                Q(appeal__patient__last_name__icontains=word) |
                Q(appeal__patient__first_name__icontains=word) |
                Q(appeal__patient__middle_name__icontains=word) |
                Q(service__name__icontains=word) |
                Q(employee__last_name__icontains=word) |
                Q(employee__first_name__icontains=word) |
                Q(employee__middle_name__icontains=word) |
                Q(comment__icontains=word)
            )

    if service_filter:
        provided_services = provided_services.filter(service_id=service_filter)

    if employee_filter:
        provided_services = provided_services.filter(employee_id=employee_filter)

    if date_from:
        provided_services = provided_services.filter(service_date__gte=date_from)

    if date_to:
        provided_services = provided_services.filter(service_date__lte=date_to)

    if sort == 'date_asc':
        provided_services = provided_services.order_by('service_date')
    elif sort == 'date_desc':
        provided_services = provided_services.order_by('-service_date')
    elif sort == 'patient_asc':
        provided_services = provided_services.order_by('appeal__patient__last_name', 'appeal__patient__first_name')
    elif sort == 'service_asc':
        provided_services = provided_services.order_by('service__name')
    elif sort == 'service_desc':
        provided_services = provided_services.order_by('-service__name')
    else:
        provided_services = provided_services.order_by('-id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            ProvidedService.objects.create(
                appeal=get_object_or_404(Appeal, id=request.POST.get('appeal_id')),
                service=get_object_or_404(MedicalService, id=request.POST.get('service_id')),
                employee=get_object_or_404(Employee, id=request.POST.get('employee_id')),
                service_date=request.POST.get('service_date'),
                quantity=request.POST.get('quantity'),
                comment=request.POST.get('comment'),
            )

        elif action == 'update':
            provided_service = get_object_or_404(
                ProvidedService,
                id=request.POST.get('provided_service_id')
            )

            provided_service.appeal = get_object_or_404(Appeal, id=request.POST.get('appeal_id'))
            provided_service.service = get_object_or_404(MedicalService, id=request.POST.get('service_id'))
            provided_service.employee = get_object_or_404(Employee, id=request.POST.get('employee_id'))
            provided_service.service_date = request.POST.get('service_date')
            provided_service.quantity = request.POST.get('quantity')
            provided_service.comment = request.POST.get('comment')
            provided_service.save()

        elif action == 'delete':
            ProvidedService.objects.filter(id=request.POST.get('provided_service_id')).delete()

        return redirect('provided_services_data')

    context = {
        'provided_services': provided_services,
        'appeals': appeals,
        'services': services,
        'employees': employees,
        'search': search,
        'service_filter': service_filter,
        'employee_filter': employee_filter,
        'date_from': date_from,
        'date_to': date_to,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/provided_services_data.html', context)


def employees_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_admin(request):
        return redirect('index')

    employees = Employee.objects.select_related('department').all()
    departments = Department.objects.all().order_by('name')

    search = request.GET.get('search', '')
    department_filter = request.GET.get('department', '')
    sort = request.GET.get('sort', '')

    if search:
        words = search.split()

        for word in words:
            employees = employees.filter(
                Q(last_name__icontains=word) |
                Q(first_name__icontains=word) |
                Q(middle_name__icontains=word) |
                Q(position__icontains=word) |
                Q(phone__icontains=word)
            )

    if department_filter:
        employees = employees.filter(department_id=department_filter)

    if sort == 'fio_asc':
        employees = employees.order_by('last_name', 'first_name', 'middle_name')
    elif sort == 'fio_desc':
        employees = employees.order_by('-last_name', '-first_name', '-middle_name')
    elif sort == 'position_asc':
        employees = employees.order_by('position')
    elif sort == 'department_asc':
        employees = employees.order_by('department__name')
    else:
        employees = employees.order_by('id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            Employee.objects.create(
                last_name=request.POST.get('last_name'),
                first_name=request.POST.get('first_name'),
                middle_name=request.POST.get('middle_name'),
                position=request.POST.get('position'),
                department=get_object_or_404(Department, id=request.POST.get('department_id')),
                phone=request.POST.get('phone'),
            )

        elif action == 'update':
            employee = get_object_or_404(Employee, id=request.POST.get('employee_id'))

            employee.last_name = request.POST.get('last_name')
            employee.first_name = request.POST.get('first_name')
            employee.middle_name = request.POST.get('middle_name')
            employee.position = request.POST.get('position')
            employee.department = get_object_or_404(Department, id=request.POST.get('department_id'))
            employee.phone = request.POST.get('phone')
            employee.save()

        elif action == 'delete':
            Employee.objects.filter(id=request.POST.get('employee_id')).delete()

        return redirect('employees_data')

    context = {
        'employees': employees,
        'departments': departments,
        'search': search,
        'department_filter': department_filter,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/employees_data.html', context)


def users_data(request):
    if not check_auth(request):
        return redirect('login')

    if not is_admin(request):
        return redirect('index')

    users = SystemUser.objects.select_related('role', 'employee').all()
    roles = Role.objects.all().order_by('name')
    employees = Employee.objects.all().order_by('last_name')

    search = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    active_filter = request.GET.get('active', '')
    sort = request.GET.get('sort', '')

    if search:
        words = search.split()

        for word in words:
            users = users.filter(
                Q(login__icontains=word) |
                Q(role__name__icontains=word) |
                Q(employee__last_name__icontains=word) |
                Q(employee__first_name__icontains=word) |
                Q(employee__middle_name__icontains=word)
            )

    if role_filter:
        users = users.filter(role_id=role_filter)

    if active_filter == 'true':
        users = users.filter(is_active=True)
    elif active_filter == 'false':
        users = users.filter(is_active=False)

    if sort == 'login_asc':
        users = users.order_by('login')
    elif sort == 'login_desc':
        users = users.order_by('-login')
    elif sort == 'role_asc':
        users = users.order_by('role__name')
    elif sort == 'employee_asc':
        users = users.order_by('employee__last_name', 'employee__first_name')
    else:
        users = users.order_by('id')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            SystemUser.objects.create(
                login=request.POST.get('login'),
                password=request.POST.get('password'),
                role=get_object_or_404(Role, id=request.POST.get('role_id')),
                employee=get_object_or_404(Employee, id=request.POST.get('employee_id')),
                is_active=True if request.POST.get('is_active') == 'on' else False,
            )

        elif action == 'update':
            user = get_object_or_404(SystemUser, id=request.POST.get('user_id'))

            user.login = request.POST.get('login')
            user.password = request.POST.get('password')
            user.role = get_object_or_404(Role, id=request.POST.get('role_id'))
            user.employee = get_object_or_404(Employee, id=request.POST.get('employee_id'))
            user.is_active = True if request.POST.get('is_active') == 'on' else False
            user.save()

        elif action == 'delete':
            SystemUser.objects.filter(id=request.POST.get('user_id')).delete()

        return redirect('users_data')

    context = {
        'users': users,
        'roles': roles,
        'employees': employees,
        'search': search,
        'role_filter': role_filter,
        'active_filter': active_filter,
        'sort': sort,
    }

    context.update(user_context(request))

    return render(request, 'myapp/users_data.html', context)