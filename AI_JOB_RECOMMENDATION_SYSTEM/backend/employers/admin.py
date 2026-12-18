from django.contrib import admin

from .models import Company, EmployerProfile


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "industry", "company_size", "location", "is_verified")
    search_fields = ("name", "industry", "location")
    list_filter = ("company_size", "is_verified")


@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "company", "job_title", "is_primary_recruiter")
    search_fields = ("user__email", "company__name", "job_title")
    list_filter = ("is_primary_recruiter",)
