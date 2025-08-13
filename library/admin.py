from django.contrib import admin
from .models import *

# Register your models here.

admin.site.register(Author)
admin.site.register(Books)
admin.site.register(Member)
admin.site.register(IssueRecord)
admin.site.register(wishList)
admin.site.register(BookIdSerialiser)
admin.site.register(FineRecords)
admin.site.register(FineRates)

