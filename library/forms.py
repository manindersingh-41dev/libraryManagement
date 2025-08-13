from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
from . import models
from django.db.models import Q
from datetime import date


class MemberRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ['username','email','password1','password2']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Apply custom widgets and attributes
        self.fields['username'].widget.attrs.update({
            'id': "username",
            'name': "username",
            'placeholder': "e.g., BookLover99",
            'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
        })
        
        self.fields['email'].widget.attrs.update({
            'id': "email",
            'name': "email",
            'placeholder': "you@example.com",
            'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
        })
        
        self.fields['password1'].widget.attrs.update({
            'id': "password",
            'name': "password",
            'placeholder': "••••••••",
            'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
        })
        
        self.fields['password2'].widget.attrs.update({
            'id': "password2",
            'name': "password2",
            'placeholder': "••••••••",
            'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
        })
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user

class memberProfileForm(forms.ModelForm):
    class Meta:
        model = models.Member
        fields = ['member_name','member_contact','member_address']
        # exclude = ['user', 'memberId']
        widgets={
            'member_name':forms.TextInput(attrs={
                'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none",
                'id':"full-name",
                'placeholder':"e.g., Kittu"
            }),
            'member_contact': forms.NumberInput(attrs={
                'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none",
                'id':"contact",
                'placeholder':"e.g., +910011011010"
            }),
            'member_address': forms.TextInput(attrs={
                'class': "w-full bg-base-bg rounded-full shadow-neumorphic-inset px-6 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none",
                'id':"address"
            })
        }    

class addBookForm(forms.ModelForm):
    AuthorId = forms.ModelChoiceField(
        queryset= models.Author.objects.all(),
        empty_label='Select Author',
        widget = forms.Select(attrs={ 
                'id': "AuthorId",
                'name': "AuthorId",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text focus:outline-none appearance-none"
            })
    )
    class Meta:
        model = models.Books
        fields = '__all__'
        exclude = ['bookId']


        widgets={
            'book_name': forms.TextInput(attrs={
                'id': "book_name",
                'name': "book_name",
                'placeholder': "e.g., Project Hail Mary",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),

            'genre': forms.TextInput(attrs={
                'id': "genre",
                'name': "genre",
                'placeholder': "e.g., Science Fiction",
                'class':"w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),

            'synopsis': forms.Textarea(attrs={
                'name': "synopsis",
                'rows': "4",
                'placeholder': "A short summary of the book...",
                'class':"w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),
            'total_pages': forms.NumberInput(attrs={
                
                'name': "total_pages",
                'placeholder': "e.g., 496",
                'class':"w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),
            'pub_year': forms.NumberInput(attrs={
                'id': "pub_year",
                'name': "pub_year",
                'placeholder': "e.g., 2021",
                'class':"w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),
            'noOfCopies': forms.NumberInput(attrs={
                'id': "noOfCopies",
                'name': "noOfCopies",
                'placeholder': "e.g., 10",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),
            'copiesAvailable': forms.NumberInput(attrs={
                'id': "copiesAvailable",
                'name': "copiesAvailable",
                'placeholder': "e.g., 10",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            })
        }

# class issueBookForm(forms.ModelForm):
#     Member = forms.ModelChoiceField(
#         queryset= models.Member.objects.filter(Q(disabled=False)| Q(membershipValidity__gte=date.today())),
#         empty_label="Select Member",
#         widget= forms.Select(attrs={
#                 'id': 'member',
#                 'name': 'member',
#                 'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text focus:outline-none appearance-none"
#             })
#     )
#     Book = forms.ModelChoiceField(
#         queryset=models.Books.objects.all().order_by('book_name'),
#         empty_label='Select book',
#         widget=forms.Select(attrs={
#             'id':'book',
#             'name':'book',
#             'class':'w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text focus:outline-none appearance-none'
#         })
#     )
#     serialNumber = forms.ModelChoiceField(
#         queryset=models.BookIdSerialiser.objects.none(),
#         empty_label='serial num',
#         widget=forms.Select(attrs={
#             'id':'selectSerial',
#             'name':'selectSerial',
#             'class':'w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none'
#         })
#     )

#     class Meta:
#         model = models.IssueRecord
#         fields = ['member','serial']

class issueBookForm(forms.ModelForm):

    class Meta:
        model = models.IssueRecord
        fields = ['member','serial']

    
    def __init__(self, *args, **kwargs):
        
        book = kwargs.pop('book',None)
        super().__init__(*args, **kwargs)

        # Initially empty serial list
        self.fields['serial'].queryset = models.BookIdSerialiser.objects.none()

        # If book_id provided, filter serial numbers
        if book:
            self.fields['serial'].queryset = models.BookIdSerialiser.objects.filter(
                Q(book=book) &
                Q(issued=False)
            )

        # Serial field styling
        self.fields['serial'].empty_label='Select Serial'
        self.fields['serial'].widget.attrs.update({
            'id': 'select-serial',
            'name':'serial Number',
            'class': 'w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none'
        })

        self.fields['member'].empty_label = 'Select Member'
        self.fields['member'].widget.attrs.update({
            'id': 'member',
            'name': 'member',
            'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text focus:outline-none appearance-none"
        })
        
        

        

class authorForm(forms.ModelForm):
    class Meta:
        model = models.Author
        fields = '__all__'
        exclude = ['authorId']

        widgets = {
            'author_name':forms.TextInput(attrs={
                'id': "author_name",
                'name': "author_name",
                'placeholder': "e.g., Frank Herbert",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            }),

            'author_address': forms.Textarea(attrs={
                'id': "author_address",
                'name': "author_address",
                'placeholder': "e.g., Last Avenue",
                'class': "w-full bg-base-bg rounded-lg shadow-neumorphic-inset px-4 py-3 text-primary-text placeholder-primary-text/50 focus:outline-none"
            })
        }
