from django.contrib import admin

from .models import Job, JobCategory, JobRequiredSkill


@admin.register(JobCategory)
class JobCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


class JobRequiredSkillInline(admin.TabularInline):
    model = JobRequiredSkill
    extra = 1


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "location",
        "work_type",
        "employment_type",
        "status",
        "created_at",
    )
    search_fields = ("title", "company__name", "location")
    list_filter = ("status", "work_type", "employment_type", "experience_level")
    inlines = [JobRequiredSkillInline]
