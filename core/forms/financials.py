from django import forms

from ..models import BankAccount


class BankAccountForm(forms.ModelForm):
    MESSAGE = 'This is to certify that the information entered here is correct. \
               eMagsasaka assumes no liability for falsified data.'
    is_verified = forms.BooleanField(initial=False, help_text=MESSAGE,
                                     label='Certified correct')

    class Meta:
        model = BankAccount
        fields = ['bank_name', 'account_name',
                  'account_num', 'account_type',
                  'is_verified']

    def clean(self):
        if 'is_verified' not in self.cleaned_data:
            raise forms.ValidationError('You must accept the terms of this form\
                                         to proceed.')
        return
