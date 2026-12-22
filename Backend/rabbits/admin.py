from django.contrib import admin

from .models import (
  Rabbit,
  RabbitPhoto,
  RabbitWeight,
  RabbitStatusHistory,
)

class RabbitPhotoInline(admin.TabularInline):
  model = RabbitPhoto
  extra = 0

class RabbitWeightInline(admin.TabularInline):
  model = RabbitWeight
  extra = 0
  readonly_fields= ["measured_at"]

class RabbitStatusHistoryInline(admin.TabularInline): 
  model= RabbitStatusHistory
  extra = 0
  readonly_fields = [
    "previous_status",
    "new_status",
    "changed_at",
    "changed_by"
  ]
  can_delete= False
  max_num=0

@admin.register(Rabbit)
class RabbitAdmin(admin.ModelAdmin):

  list_display= [
    "rabbit_code",
    "name",
    "sex",
    "breed",
    "birth_date",
    "status",
    "is_archived",
  ]

  list_filter=[
    "sex",
    "breed",
    "status",
    "origin",
    "is_archived",
  ]

  search_fields=[
    "rabbit_code",
    "name",
    "breed",
    "color",
  ]
  readonly_fields=[
    "rabbit_code",
    "created_at",
    "updated_at",
    "archived_at",
  ]
  inlines = [
    RabbitPhotoInline,
    RabbitWeightInline,
    RabbitStatusHistoryInline
  ]

  list_per_page = 25


@admin.register(RabbitPhoto)
class RabbitPhotoAdmin(admin.ModelAdmin):
  list_display=[
    "rabbit",
    "caption",
    "is_primary",
    "uploaded_at"
  ]
@admin.register(RabbitWeight)
class RabbitWeightAdmin(admin.ModelAdmin):
  list_display=[
    "rabbit",
    "weight_grams",
    "measured_at",
    "recorded_by",
  ]

@admin.register(RabbitStatusHistory)
class RabbitStatusHistoryAdmin(admin.ModelAdmin):
  list_display= [
    "rabbit",
    "previous_status",
    "new_status",
    "changed_at",
    "changed_by",
  ]
  readonly_fields= [
    "rabbit",
    "previous_status",
    "new_status",
    "changed_at",
    "changed_by"
  ]

  def has_add_permission(self, request):
    return False
