from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib.auth import models as djangoModels
from django.utils import timezone
from django.core.paginator import Paginator
import threading

from django.db.models import Q, Count
from datetime import date, timedelta
from . import models
from . import forms
from .decorators import unauthenticated_user, allowed_users
# Create your views here.
import time

admin_partial_templates = {'dashboard':'library/admin/partials/home_content_stats.html'}

@unauthenticated_user
def indexView(request):
    return render(request,'library/index.html')


@login_required(login_url="library:login")
def homeView(request):
    return render(request, 'library/home.html')

# @login_required(login_url="library:login")
def booksView(request):

    if request.method == 'POST':
        print('\nin if\n')
        q = request.POST.get('query')
        books_list = models.Books.objects.filter(book_name__contains = request.POST.get('query'))
        searchFlag = True
    else:
        books_list = models.Books.objects.all()
        searchFlag = False
    context = {"books_list":books_list,"searched":searchFlag}
    return render(request, 'library/booksList.html', context=context)

def bookDetailsView(request, bookId):
    book = models.Books.objects.get(bookId=bookId)
    is_in_wishlist = False
    
    if request.user.is_authenticated:
        try:
            member = models.Member.objects.get(user=request.user)
            is_in_wishlist = models.wishList.objects.filter(book=book, member=member).exists()
        except models.Member.DoesNotExist:
            pass
    
    context = {"book": book, "is_in_wishlist": is_in_wishlist}
    return render(request,'library/bookDetails.html', context=context)

@login_required(login_url='library:login')
def addToWishlist(request, bookId):
    try:
        member = models.Member.objects.get(user=request.user)
        book = get_object_or_404(models.Books, bookId=bookId)
        
        # Check if already in wishlist
        if models.wishList.objects.filter(book=book, member=member).exists():
            # Already in wishlist, don't add again and don't show message
            pass
        else:
            # Add to wishlist silently (no success message)
            wishList = models.wishList(book=book, member=member)
            wishList.save()
    except models.Member.DoesNotExist:
        messages.error(request, "Profile not found. Please complete your profile first.")
    except Exception as e:
        messages.error(request, "Failed to add book to wishlist. Please try again.")
    
    return redirect('library:bookDetails', bookId=bookId)

@allowed_users(allowed_roles=['member'])
@login_required(login_url='library:login')
def borrowed(request):
    member = models.Member.objects.get(user = request.user)
    issueOrders = models.IssueRecord.objects.filter(member = member, currentlyIssued = True)

    return render(request, 'library/myBorrowed.html',{'issued_list':issueOrders})

@unauthenticated_user
def registerView(request):
    if request.method == 'POST':
        form = forms.MemberRegistrationForm(request.POST)
        if form.is_valid():
            
            user = form.save()
            print(form)
            group = djangoModels.Group.objects.get(name='member')
            user.groups.add(group)
            
            
            next_url = request.POST.get('next') or '/library'
            return redirect(next_url)
            # return HttpResponse("Registration successful! User has been created.")
        else:
            print("invalid")
            errors = form.errors
            # print(type(errors))
    else:
        form = forms.MemberRegistrationForm()
        errors = None
    
    return render(request,'library/signUp.html',{'form':form,'errors':errors})

@unauthenticated_user        
def loginView(request):
    if request.method == 'POST':
        print("\n\n\n posting \n\n\n")
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.groups.exists():
                
                if 'member' in user.groups.all()[0].name:
                    next_url = request.GET.get('next') or '/library'
                    return redirect(next_url)
                elif 'admin' in user.groups.all()[0].name:
                    next_url = request.GET.get('next') or '/library/admin'
                    return redirect(next_url)
            
        else:
            messages.info(request,"Username or password is incorrect")
    
    context = {}
    return render(request,'library/login.html',context=context)

@login_required(login_url='library:login')
def completeProfileView(request):
    if request.method == 'POST':
        # user = djangoModels.User.objects.get(request.user)
        memberProfileInstance = models.Member.objects.get(user=request.user)
        print(f"\nid: {request.user.id}\ninstance: {memberProfileInstance}\tname: {memberProfileInstance.member_name}\tuser: {memberProfileInstance.user}")
        form  = forms.memberProfileForm(request.POST,instance=memberProfileInstance)
        if form.is_valid():
            form.save()
            print('form saved')
            if (request.GET.get('next')):
                return redirect(request.GET.get('next'))
            else:
                return redirect('library:home')
        else:
            print("invalid")
            errors = form.errors
            print(errors)
    else:
        memberProfileInstance = models.Member.objects.get(user=request.user)
        form = forms.memberProfileForm(instance=memberProfileInstance)
        errors = None

    # form = forms.memberProfileForm()
    context = {'form':form,'errors':errors}
    return render(request,'library/completeProfile.html',context=context)


@login_required(login_url='library:login')
def showWishListView(request):
    member = models.Member.objects.get(user = request.user)
    wishlist = models.wishList.objects.filter(member = member)

    return render(request,'library/wishList.html',{'wishlist':wishlist})

@login_required(login_url='library:login')
def removeWishlist(request, wishlistId):
    try:
        wishlist = models.wishList.objects.get(id=wishlistId)
        # Verify that the wishlist item belongs to the current user for security
        if wishlist.member.user == request.user:
            wishlist.delete()
            messages.success(request, "Book successfully removed from your wishlist.")
        else:
            messages.error(request, "You don't have permission to remove this item.")
            
    except models.wishList.DoesNotExist:
        messages.error(request, "The book was not found in your wishlist.")
    except Exception as e:
        messages.error(request, "Unable to remove book from wishlist. Please try again later.")

    return redirect('library:wishlist')

@allowed_users(allowed_roles=['member'])
@login_required(login_url='library:login')
def myAccountView(request):
    member = models.Member.objects.get(user = request.user)
    # issuedRecord = models.IssueRecord.objects.filter(member = member)
    issuedRecord = member.issuerecord_set.all()
    total_borrowed = issuedRecord.count()
    fineRecords = models.FineRecords.objects.filter(member=member)
    pending_fines = fineRecords.filter(pending=True)
    paid_fines = fineRecords.filter(pending=False)
    
    # Calculate total pending fines amount
    total_pending_fines = sum(fine.Amount for fine in pending_fines if fine.Amount)
    
    # Calculate total fines paid amount
    total_fines_paid = sum(fine.Amount for fine in paid_fines if fine.Amount)
    
    print(pending_fines)
    context = {
        'member':member,
        'issueRecord':issuedRecord,
        'total_borrowed':total_borrowed,
        'total_returned': issuedRecord.filter(currentlyIssued=False).count(),
        'currently_borrowed':issuedRecord.filter(currentlyIssued=True).count(),
        'overdue_count':issuedRecord.filter(returningDate__lte = timezone.now(), currentlyIssued=True).count(),
        'pending_fines': pending_fines,
        'total_pending_fines': total_pending_fines,
        'total_fines_paid': total_fines_paid
        }
    return render(request, 'library/account.html', context=context)

@allowed_users(allowed_roles=['member'])
@login_required(login_url='library:login')
def finesView(request):
    fineRecords = models.FineRecords.objects.filter(member=request.user.member)
    pending_fines = fineRecords.filter(pending=True)
    paid_fines = fineRecords.filter(pending=False)
    issuerecord = pending_fines[0].SerialedBook
    issueR = models.IssueRecord.objects.get(serial = issuerecord)
    print(f"\n{issuerecord}\t{issueR}\n")
    context = {
        'fineRecords':fineRecords,
        'pending_fines':sum(fine.Amount for fine in pending_fines if fine)
    }

    return render(request,'library/fines.html',context=context)

def supportAndFAQ(request):
    return render(request, 'library/support.html')

def contactView(request):
    return render(request, 'library/contactUs.html')

@login_required(login_url='library:login')
def logoutView(request):
    logout(request)
    return redirect('library:login')


################    Admin   ####################



def AdminHomeDetails(request):
    books = models.Books.objects.all()
    issuedRecords = models.IssueRecord.objects.all()
    members = models.Member.objects.all()

    currentlyIssued = issuedRecords.filter(currentlyIssued = True)
    overdueIssues = currentlyIssued.filter(returningDate__gte=date.today())
   

    context = {
        "totalBooks": books.count(),
        "totalMembers": members.count(),
        "currentlyIssued": currentlyIssued.count(),
        "overdueRecords": overdueIssues.count()
    }
    return context

def adminHomeView(request):
    context = AdminHomeDetails(request)

    
    return render(request,'library/admin/admin_home.html',context=context)

def admin_renderBooksTable():
    books = models.Books.objects.all()

    context = {
        'books':books
    }
    return context

def adminAllBooksView(request):
    
    books = models.Books.objects.all().order_by('book_name')

    booksList_pages = Paginator(books,2)
    pageNum = request.GET.get('page')
    search = request.GET.get('serachBoook')
    print(f"\npage:{pageNum}\t{search}\n")
    
    if request.headers.get('HX_Trigger') == 'pageNav':

        page_num = request.GET.get('page')
        books_page = booksList_pages.get_page(page_num)
        context = {
            'books_page':books_page
        }
        
        return render(request,'library/admin/partials/booklist_table.html', context=context)
    else:
        books_page = booksList_pages.get_page(1)
    # books_page = booksList_pages.get_page(pageNum)

        context = {
            'books_page':books_page
        }
        
        return render(request,'library/admin/admin_AllBooks.html', context=context)

def Paginate(object, numberOfItemsPerPage, fetchPage=1):
    obj_pages = Paginator(object, numberOfItemsPerPage)
    return obj_pages.get_page(fetchPage)

def adminSearchView(request):
    print(f"\nreq: {request.headers.get('HX-Trigger')}\n\n")
    if 'searchAnything' in str(request.GET.keys()):
        
        q = request.GET.get('searchAnything')
        
        if q == '':
            if request.headers.get('HX-Trigger') == "dashboard":
                context = AdminHomeDetails(request)
                return render(request,'library/admin/partials/home_content_stats.html',context=context)

        books = models.Books.objects.filter(
                                            Q(book_name__icontains=q) |
                                            Q(pub_year__icontains=q)
                                            )    
        authors = models.Author.objects.filter(author_name__icontains = q).annotate(numBooks=Count('books'))
        members = models.Member.objects.filter(
                                            Q(member_name__icontains=q) |
                                            Q(user__username__icontains=q)
                                            )
        context = {'query':q,
                    'books':books,
                'authors':authors,
                'members':members}
        
        return render(request, 'library/admin/admin_searchResult.html',context=context)
    
    elif 'searchBook' in request.GET.keys():
        q = request.GET.get('searchBook')
        if q=='':
            print("empty query")
            return redirect("library:adminAllBooks")
            # books=models.Books.objects.all().order_by('book_name')
        else:
            print("in else")
            books = models.Books.objects.filter(
                                                Q(book_name__icontains=q) |
                                                Q(pub_year__icontains=q)
                                                ).order_by('book_name')
        
        # booksList_pages = Paginator(books,2)
        pageNum = request.GET.get('page',1)

        # books_page = booksList_pages.get_page(pageNum)
        books_page = Paginate(books,2,pageNum)
        context = {'books_page':books_page}
        
        return render(request, 'library/admin/partials/booklist_table.html', context=context)

    elif 'searchMember' in request.GET.keys():
        q = request.GET.get('searchMember')

        if q=='':
            members = models.Member.objects.all().order_by('member_name')

        else:
            members = models.Member.objects.filter(Q(member_name__icontains=q)|
                                                    Q(memberId__icontains=q)|
                                                    Q(user__username__icontains=q)
                                                    )
        members_pages = Paginator(members,50)
        pageNum = request.GET.get('page',1)
        member_page = members_pages.get_page(pageNum)

        context= {'member_page':member_page,'currentUser':True}

        return render(request,'library/admin/partials/memberList_table.html',context=context)
            
            
            
    

def adminBooksDetailView(request, bookId):
    book = models.Books.objects.get(bookId=bookId)
    issueRecords = book.bookidserialiser_set.all()
    
    # print(f"\n{issueRecords}\n")
    context = {'book':book}
    return render(request,'library/admin/admin_bookDetails.html', context=context)

def adminUpdateBookStockView(request, bookId):
    
    if request.method == 'POST':
        book = models.Books.objects.get(bookId=bookId)
        old_totalCopies = book.noOfCopies
        # print(f"\n{old_totalCopies}\n")
        if book:
            book.noOfCopies = int(request.POST.get('update_stock'))
            book.save()
            new_totalCopies = book.noOfCopies
            threading.Thread(target=serializeBooks, args=(book, old_totalCopies, new_totalCopies)).start()
        else:
            messages.error = "Unable to update"

        return redirect('library:adminBooksDetail', bookId=bookId)    

def serializeBooks(book, old_totalCopies, new_totalCopies):
    book_name = book.book_name
    if old_totalCopies < new_totalCopies:
        if old_totalCopies>0:
            seq = models.BookSerialSeq.objects.get(book=book)
        elif old_totalCopies==0:
            seq = models.BookSerialSeq.objects.create(book=book)
        if ' ' in book_name:
            book_name = book_name.replace(' ','-')
        seqNum = seq.seqNumber
        for i in range(seqNum+1, seqNum+(new_totalCopies-old_totalCopies)+1):
            sr_num = book_name+ "_" + str(i).zfill(3)
            
            serialised = models.BookIdSerialiser(book=book,serial_number=sr_num)
            serialised.save()
        seq.seqNumber = seqNum+(new_totalCopies-old_totalCopies)+1
        seq.save()
        
            
    
    elif old_totalCopies>new_totalCopies:
        messages.error="need to build new logic for removing books"

def admin_AddNewBookView(request):
    if request.method == 'POST':
        # print(f"\nin add POST \t {request.headers}\n")
        print(f"\nPost : {request.POST}\n")

        if request.headers.get('Hx-Trigger-Name') == 'add_author':
            author_form = forms.authorForm(request.POST)
            if author_form.is_valid():
                author_form.save()
                messages.info(request,"Author added successfully!!!")
                form = forms.addBookForm()
                context={'form':form}
                # return render(request,'library/admin/partials/message_box.html')
                return render(request,'library/admin/partials/author_section.html',context=context)
        
        elif request.POST.get('add_book'):
            form = forms.addBookForm(request.POST)
            if form.is_valid():
                book = form.save()
                # serialise the book copies
                serializeBooks(book,0,book.noOfCopies)

                messages.success(request,"Book added successfully!!!")

                return redirect('library:admin_AddNewBook')
        

    else:
        print("in else")
        form = forms.addBookForm()
        # author_form = forms.authorForm()
        context = {'form':form}
        return render(request,'library/admin/admin_addBook.html',context=context)

def admin_deleteBook(request, bookId):
    print(f"\ndelete: {request}\n")
    if request.method=='DELETE':
        book = models.Books.objects.get(bookId=bookId)
        book.delete()
        context = admin_renderBooksTable()
        return HttpResponse("")
        # return render(request, 'library/admin/partials/booklist_table.html',context=context)


def toggle_author_form(request):
    
    print(f"\nin toggle author\t {request.POST}\n")
    if request.headers.get('Hx-Trigger-Name') == 'addAuthorForm':
        print(f"\nchanging toggle\n")
        print(f"\nres: {request.POST.get('author_toggle')}\n")
        author_form = forms.authorForm()
        context = {'author_form':author_form}
        return render(request,'library/admin/partials/add_author.html', context=context)
        # return render(request,"library/admin/partials/author_toggle_hidden.html")
    
    if request.headers.get('Hx-Trigger-Name') == 'author_toggle':
        author_form = forms.authorForm()
        context = {'author_form':author_form}
        return render(request,'library/admin/partials/add_author.html', context=context)

def refresh_author_dropdown(request):
    """Return updated author dropdown HTML"""
    form = forms.addBookForm()
    return render(request, 'library/admin/partials/author_dropdown.html', {'form': form})

def admin_ManageUsersView(request):
    members = models.Member.objects.filter(Q(membershipValidity__gte=date.today())&
                                            Q(disabled=False)).order_by('member_name')
    members_pages = Paginator(members,50)
    page_num = request.GET.get('page',1)
    member_page = members_pages.get_page(page_num)
    context={
        'member_page':member_page,
        'current_user':True
    }
    return render(request,'library/admin/admin_manageUsers.html',context=context)

def admin_ChangeUserTypes(request):
    if request.headers.get('HX-Trigger') == 'current-Users':
        members = models.Member.objects.filter(Q(membershipValidity__gte=date.today())&
                                            Q(disabled=False)).order_by('member_name')
        current_user=True
    elif request.headers.get('HX-Trigger') == 'old-Users':
        members = models.Member.objects.filter(Q(membershipValidity__lte=date.today())|
                                            Q(disabled=True)).order_by('member_name')
        current_user=False
    members_pages = Paginator(members,50)
    page_num = request.GET.get('page',1)
    member_page = members_pages.get_page(page_num)
    context={
        'member_page':member_page,
        'current_user': current_user
    }
    return render(request,'library/admin/partials/memberList_table.html',context=context)

def admin_DeactivateMember(request, memberId):
    
    member = models.Member.objects.get(memberId=memberId)
    if member:
        member.disabled = True
        member.save()
    
    members = models.Member.objects.filter(Q(membershipValidity__gte=date.today())&
                                           Q(disabled=False)).order_by('member_name')
    members_pages = Paginator(members,50)
    page_num = request.GET.get('page',1)
    member_page = members_pages.get_page(page_num)
    context={
        'member_page':member_page
    }
    return render(request,'library/admin/partials/memberList_table.html',context=context)
    
def issueBookView(request):
    if request.method == 'POST':
        print(f"\nin issueing POST:{request.POST}\n")
        bookId = request.POST.get('book')
        serialNum = models.BookIdSerialiser.objects.get(serial_number=request.POST.get('serial'))
        book = models.Books.objects.get(bookId=bookId)
        issueForm = forms.issueBookForm(request.POST,book=book)
        if issueForm.is_valid():
            print(f"\n\n validated \n\n")
            issueForm.save()
            serialNum.issued = True
            serialNum.save()
            messages.success(request,"Book Issued Successfully!!!")
            return redirect('library:adminIssueBook')
        else:
            print(f"\n{issueForm}\n")
            context = {'issueForm':issueForm}
            return render(request,'library/admin/admin_issueRecord.html',context=context)

    books = models.Books.objects.all()
    issueForm = forms.issueBookForm()
    context = {'issueForm':issueForm,'books':books}
    return render(request,'library/admin/admin_issueRecord.html',context=context)
    
def issueBook_updateSerial(request):
    print(f"\nupdating serial\n")
    
    if request.headers.get('HX-Trigger') == 'book':
        bookId = request.POST.get('book')
        book = models.Books.objects.get(bookId=bookId) 
        
        issueForm = forms.issueBookForm(book=book)
        context = {'issueForm':issueForm,'book':book}
        return render(request,'library/admin/partials/issueRecordPartials.html',context=context)

def admin_IssueRecordsView(request):
    if request.method=='POST':
        if request.headers.get('HX-Trigger') == 'all-records':
            issueRecords = models.IssueRecord.objects.all()
            activate = 'all'
        elif request.headers.get('HX-Trigger') == 'current-records':
            issueRecords = models.IssueRecord.objects.filter(Q(currentlyIssued=True))
            activate='current'
        elif request.headers.get('HX-Trigger') == 'old-records':
            issueRecords = models.IssueRecord.objects.filter(Q(currentlyIssued=False))
            activate='old'
        
        context = {'issueRecordsPage':issueRecords,'activate':activate}
        return render(request,'library/admin/partials/AllIssueRecord_Partials.html', context=context)

    else:
        issueRecords = models.IssueRecord.objects.all()
        context = {'issueRecordsPage':issueRecords}
        return render(request, 'library/admin/admin_AllIssueRecordDetails.html',context=context)

def testView(request):
    # form = forms.UserCreationForm()
    return render(request,'library/admin/admin_login.html')
