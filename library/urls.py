from django.urls import path
from . import views

app_name = 'library'
urlpatterns = [
    path('',views.indexView,name='index'),
    path('home/',views.homeView, name='home'),
    path('books/', views.booksView,name='allBooks'),
    path('books/<str:bookId>/detail', views.bookDetailsView,name='bookDetails'),
    path('books/<str:bookId>/addToWishlist/', views.addToWishlist , name='addToWishlist'),
    path('completeProfile/', views.completeProfileView, name='completeProfile'),
    path('wishlist/',views.showWishListView, name='wishlist'),
    path('wishList/removeWishList/<int:wishlistId>/',views.removeWishlist, name='removeWishlist'),
    path('support/',views.supportAndFAQ, name='support'),
    path('borrowed/', views.borrowed, name='borrowed'),
    path('contactUs/', views.contactView, name='contact'),
    path('myAccount/', views.myAccountView, name="accountDetails"),
    path('fines/', views.finesView, name="fines"),

    path('signup/',views.registerView,name='signup'),
    path('login/',views.loginView,name='login'),
    path('logout/', views.logoutView, name='logout'),

    path('test/', views.testView,name='test'),


    path('admin/',views.adminHomeView, name='admin'),
    path('admin/books/', views.adminAllBooksView, name='adminAllBooks'),
    path('admin/search',views.adminSearchView, name='adminSearch'),
    path('admin/books/<str:bookId>/detail', views.adminBooksDetailView, name='adminBooksDetail'),
    path('admin/books/<str:bookId>/updateStock', views.adminUpdateBookStockView,name='adminUpdateBookStock'),
    path('admin/books/addNewBook/',views.admin_AddNewBookView,name='admin_AddNewBook'),
    path('admin/books/addNewBook/addAuthor',views.toggle_author_form, name='toggleAuthor'),
    path('admin/books/<str:bookId>/deleteBook/', views.admin_deleteBook, name='admin_deleteBook'),
    path('admin/manageUser/',views.admin_ManageUsersView,name='adminAllUsers'),
    path('admin/manageUser/changeUsers',views.admin_ChangeUserTypes,name='adminChangeUser'),
    path('admin/manageUser/id=<str:memberId>/deactivate/', views.admin_DeactivateMember, name="DeactivateMember"),
    path('admin/IssueRecord/', views.issueBookView,name='adminIssueBook'),
    path('admin/IssueRecord/fetchSerialNumber/', views.issueBook_updateSerial, name='updateBookSerial'),
    path('admin/IssueRecord/allRecords/', views.admin_IssueRecordsView,name='adminIssueRecords'),
]