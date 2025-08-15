from django.contrib import admin
from django.urls import path
from django.shortcuts import redirect, render
import csv

from core.models import ExportCsvMixin
from core.forms import CsvImportForm, BankAccountForm
from .models import Cooperative, PickupLocation, CoopBankAccount,\
                    CooperativeAssignee, CooperativeFarmer
from .forms import CoopAssigneeForm, CoopFarmerForm


class BankAccountInline(admin.StackedInline):
    model = CoopBankAccount
    form = BankAccountForm
    readonly_fields = ['bank_name', 'account_type',
                       'account_name', 'account_num']
    fieldsets = (
        (None, {
            'description': "Verify the account details before entering here.",
            'fields': ('bank_name', 'account_type',
                       'account_name', 'account_num',
                       'is_verified')
        }),
    )


class PickupLocationInline(admin.StackedInline):
    model = PickupLocation
    readonly_fields = ['hlbnumber', 'street', 'sitio', 'barangay',
                       'citymun', 'province', 'region', 'zipcode']
    fieldsets = (
       (None, {
            'description': "The cooperative has nominated"
                           "the following pickup address.",
            'fields': (
                'zone', ('hlbnumber', 'street',),
                ('sitio', 'barangay',),
                ('citymun', 'province', 'region', 'zipcode'),
            )
        }),
    )


class CoopAssigneeInline(admin.StackedInline):
    model = CooperativeAssignee
    form = CoopAssigneeForm
    fieldsets = (
       (None, {
            'description': "Add the cooperative's designated user here.",
            'fields': (
                ('first_name', 'last_name'),
                ('email', 'mobile'),
                ('password1', 'password2'),
            )
        }),
    )


@admin.register(Cooperative)
class CooperativeAdmin(ExportCsvMixin, admin.ModelAdmin):
    actions = ['export_as_csv']
    inlines = [CoopAssigneeInline, PickupLocationInline, BankAccountInline, ]
    list_display = ['id', 'is_verified', 'name', 'province',
                    'region', 'members', 'date_inc']
    readonly_fields = ('created', 'modified')
    list_filter = ['created', 'region', 'province', 'is_verified']
    ordering = ['name', ]
    search_fields = ['name', 'short_name']
    change_list_template = 'entities/cooperatives_changelist.html'
    fieldsets = (
        ('Basic Information', {
            'description': "Enter the cooperative's basic details as\
                                given in their registration.",
            'fields': (
                ('name', 'short_name'),
                ('members', 'date_inc'),
            )
        }),
        ('Contact Details', {
            'description': "Enter the cooperative's registered address below.",
            'fields': (
                ('hlbnumber', 'street', 'sitio'),
                ('barangay', 'citymun'),
                ('province', 'region', 'zipcode'),
                ('phone_number', 'fax_number'),
            )
        }),
    )

    def get_urls(self):
        urls = super().get_urls()
        my_urls = [
            path('import-csv/', self.import_csv),
        ]
        return my_urls + urls

    def import_csv(self, request):
        if request.method == "POST":
            csv_file = request.FILES["csv_file"]
            reader = csv.reader(csv_file)  # noqa:  F841
            # TODO: Revise to CSV Dict_Reader
            self.message_user(request, "Your csv file has been imported")
            return redirect("..")
        form = CsvImportForm()
        payload = {"form": form}
        return render(
            request, "admin/csv_form.html", payload
        )


@admin.register(CooperativeFarmer)
class CoopFarmerAdmin(admin.ModelAdmin):
    form = CoopFarmerForm
    list_display = ['id', 'last_name', 'first_name',
                    'username', 'cooperative', 'created']
    list_filter = ['created', 'last_name', 'cooperative', ]
    readonly_fields = ('username', 'created', 'modified',
                       'last_login', 'temp_pass')
    fieldsets = (
        ('Basic Details', {
            'description': "View the farmer's registration fields here.",
            'fields': (
                'cooperative',
                ('first_name', 'last_name'),
                'birth',
                ('mobile', 'email'),
            )
        }),
        ('Address', {
            'fields': (
                ('hlbnumber', 'street', 'sitio'),
                ('barangay', 'citymun'),
                ('province', 'region', 'zipcode'),
            )
        }),
        ('Login Details', {
            'fields': (
                ('username', 'temp_pass'),
                'portal_access',
                'created', 'modified',
                'last_login',
            )
        }),
    )


@admin.register(PickupLocation)
class PickupLocationAdmin(admin.ModelAdmin):
    list_display = ['cooperative', 'zone', 'province', 'region']
    list_filter = ['zone', 'province', 'region']
    fieldsets = (
        ('Zone and Coordinates', {
            'description': 'For coordinates, search this\
                                location from Google Maps and\
                                paste the results here.',
            'fields': (
                'zone',
                ('latitude', 'longitude'),
            )
        }),
        ('Pickup Address', {
            'fields': (
                ('hlbnumber', 'street', 'sitio'),
                ('barangay', 'citymun'),
                ('province', 'region', 'zipcode'),
            ),
            'classes': ('wide', )
        })
    )

    def cooperative(self, obj):
        # Reverse FK search
        # https://stackoverflow.com/questions/15791330/django-how-to-list-display-a-reverse-foreign-key-attribute
        return obj.cooperative_set.get().short_name
