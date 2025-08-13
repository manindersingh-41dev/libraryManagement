from django.db import models
from datetime import date, timedelta
from django.utils import timezone
from django.contrib.auth.models import User
# Create your models here.


class Author(models.Model):
    authorId = models.CharField("Author Id",max_length=10,unique=True,editable=False)
    author_name = models.CharField("Author name", max_length=50)
    author_address = models.CharField("Address", max_length=100)

    def save(self, *args,**kwargs):
        if not self.authorId:
            super().save(*args, **kwargs)    
            self.authorId = f"A{self.id}"
            return super().save(update_fields=['authorId'])
        super().save(*args, **kwargs)

    def __str__(self):
        return self.author_name

class Books(models.Model):
    bookId = models.CharField('Book Id',max_length=10,unique=True,editable=False)
    book_name = models.CharField("Book Name",max_length=50)
    genre = models.CharField("Genre",max_length=20, default='General')
    synopsis = models.CharField("Synopsis", max_length=8000, default='No Synopsis available for moment')
    total_pages = models.IntegerField("Pages",default=00)
    pub_year = models.IntegerField("Published year",choices=[(r,r) for r in range(1800,date.today().year+1)])
    AuthorId = models.ForeignKey(Author,to_field='authorId',on_delete=models.SET_NULL, null=True)
    noOfCopies = models.IntegerField("Total Copies", null=False, default=0)
    copiesAvailable = models.IntegerField("Available Copies", null=False, default=0)

    def save(self,*args,**kwargs):
        if not self.bookId:
            super().save(*args, **kwargs)
            if " " in self.book_name:
                bookName = self.book_name.replace(" ","")
            else:
                bookName = self.book_name
            
            self.bookId = f"Book{bookName}{self.id}"
            return super().save(update_fields=['bookId'])

        super().save(*args,**kwargs)

    def __str__(self):
        return self.book_name
    
class BookIdSerialiser(models.Model):       # will be added value to these on form.
    serial_number = models.CharField('Serial number',max_length=10,unique=True,editable=True)
    book = models.ForeignKey(Books,on_delete=models.CASCADE, to_field='bookId')
    issued = models.BooleanField('is Issued', default=False)

    def __str__(self):
        return self.serial_number

class BookSerialSeq(models.Model):
    book = models.OneToOneField(Books,on_delete=models.CASCADE)
    seqNumber = models.IntegerField('last seq',null=False,default=0, editable=False)

class Member(models.Model):
    user = models.OneToOneField(User,on_delete=models.CASCADE, null=True, editable=True)
    memberId = models.CharField('Member Id',max_length=10,unique=True,editable=False)
    member_name = models.CharField("Member name",max_length=50, null=True)
    member_address = models.CharField("Address",max_length=100,null=True)
    member_contact = models.IntegerField("Contact", null=True)
    member_joinedOn = models.DateField("Join Date", null=True, default=date.today())
    member_renewedMembership = models.DateField('Renewed on', null=True)
    membershipValidity = models.DateField("Membership Validity", null=True, default=(date.today() + timedelta(days=365)))
    disabled = models.BooleanField('account disabled',default=False)

    def save(self, *args, **kwargs):
        if not self.memberId:
            super().save(*args, **kwargs)
            self.memberId = f"Mem{self.id}"
            return super().save(update_fields=['memberId'])

        super().save(*args, **kwargs)
    
    def __str__(self):
        return (self.member_name if self.member_name else self.user.username)

class IssueRecord(models.Model):
    IssueId = models.CharField('Issue Id',max_length=10,unique=True,editable=False)
    member = models.ForeignKey(Member,on_delete=models.CASCADE, to_field='memberId')
    serial = models.ForeignKey(BookIdSerialiser,on_delete=models.CASCADE, to_field='serial_number',null=True)
    issueDate = models.DateField("Issue date", default=timezone.now)
    returningDate = models.DateField("Returning date", default = (date.today() + timedelta(14)))
    returnedDate = models.DateField('Returned date', null=True, blank=True)
    currentlyIssued = models.BooleanField("Currently Issued", default=True, null=False)

    @property
    def status_label(self):
        if self.currentlyIssued and self.returningDate < date.today():
            return "Overdue"
        elif self.currentlyIssued and self.returningDate > date.today():
            return "Issued"
        elif not self.currentlyIssued:
            return "Returned"
        
    @property
    def status_label_class(self):
        if self.status_label == 'Overdue':
            return "badge badge-error text-error-text bg-error-text/10 border-error-text/50 p-3 font-semibold"
        elif self.status_label == 'Issued':
            return "badge badge-info text-blue-600 bg-blue-500/10 border-blue-500/50 p-3 font-semibold"
        else:
            return "badge badge-success text-success-text bg-success-text/10 border-success-text/50 p-3 font-semibold"

    def save(self, *args, **kwargs):
        if not self.IssueId:
            super().save(*args, **kwargs)
            self.IssueId = f"IR{self.id}"
            return super().save(update_fields=['IssueId'])
        super().save(*args, **kwargs)

class wishList(models.Model):
    member = models.ForeignKey(Member,on_delete=models.CASCADE, to_field='memberId')
    book  = models.ForeignKey(Books,on_delete=models.CASCADE, to_field='bookId')

class FineRates(models.Model):
    Amount = models.IntegerField('Fine Amount', editable=True, null=True)
    Type = models.CharField('Fine Type',choices=[(c,c) for c in ('Delayed','Damaged','Lost')])

class FineRecords(models.Model):
    member = models.ForeignKey(Member,on_delete=models.CASCADE,to_field='memberId')
    SerialedBook = models.ForeignKey(BookIdSerialiser,on_delete=models.DO_NOTHING, to_field='serial_number')
    Amount = models.IntegerField('Fine amount', null=True,)
    pending = models.BooleanField("Pending", default=True)
    
    @property
    def overdue_days(self):
        """Calculate overdue days for this fine record"""
        try:
            # Get the most recent issue record for this serialed book and member
            issue_record = IssueRecord.objects.filter(
                serial=self.SerialedBook,
                member=self.member
            ).latest('issueDate')
            
            if issue_record.currentlyIssued:
                # Book is still issued, calculate days overdue from return date
                if date.today() > issue_record.returningDate:
                    overdue = (date.today() - issue_record.returningDate).days
                    self.Amount = FineRates.objects.get(Type='Delayed').Amount * overdue
                    self.save(update_fields=['Amount'])
                    return overdue
                else:
                    return 0
            else:
                # Book was returned late, calculate overdue days
                # This would need the actual return date field if available
                if date.today() > issue_record.returningDate:
                    return (date.today() - issue_record.returningDate).days
                else:
                    return 0
        except IssueRecord.DoesNotExist:
            return 0
    
    def __str__(self):
        return f"Fine for {self.SerialedBook.book.book_name} - Rs {self.Amount}"
